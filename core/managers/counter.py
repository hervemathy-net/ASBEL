"""
CounterManager — Reconciliation of a closed counter session with the income entries of the journal
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import logging
from decimal import Decimal
from typing import Any

from core.utils.money import to_money
from core.utils.structured_reference import normalize_reference
from core.utils.supporting_docs import has_supporting_doc

logger = logging.getLogger("ASBEL.CounterManager")

# Parts of the closing reconciled as a whole: (amount key, key of the matched entry id, key of the result)
_GROUPS = (("net_cash", "cash_entry_id", "cash"), ("card_total", "card_entry_id", "card"))


class CounterManager:
    """
    Reconciles a closed counter session with the journal, once the bank operations have been imported.

    The session holds a ``closing`` dictionary (``closed_on``, ``net_cash``, ``card_total``, ``document``,
    ``cash_entry_id``, ``card_entry_id``). A ticket paid by QR code carries a ``structured_reference`` and gets a
    ``journal_entry_id`` once its payment is found. The cash deposit and the card total are matched as a whole,
    on their exact amount.
    """

    @classmethod
    def has_pending(cls, session: dict[str, Any], tickets: list[dict[str, Any]]) -> bool:
        """
        Tell whether a closed session still has elements to reconcile with the journal.

        Args:
            session: Configuration of the counter session.
            tickets: Tickets of the session.

        Returns:
            True when the session is closed and at least one QR payment, the cash deposit or the card total
            is not matched yet.
        """
        closing = session.get("closing")
        if not isinstance(closing, dict):
            return False
        if any(ticket.get("structured_reference") and ticket.get("journal_entry_id") is None for ticket in tickets):
            return True
        return any(to_money(closing.get(amount_key)) > Decimal("0.00") and closing.get(entry_key) is None for amount_key, entry_key, _result in _GROUPS)

    @classmethod
    def get_foreign_ids(cls, journal: list[dict[str, Any]], orders: list[dict[str, Any]], members: list[dict[str, Any]]) -> set[str]:
        """
        Find the journal entries that belong to a campaign order or to the dues of a member.

        Such an entry is not a deposit of the counter, even when its amount is the same. It is foreign to the counter
        when an order was matched with it (``journal_entry_id``), or when it carries the structured reference of an
        order or of a member.

        Args:
            journal: Journal entries (dictionaries).
            orders: Orders of the campaigns.
            members: Members of the association.

        Returns:
            The ids (as text) of the entries to leave out of the counter reconciliation.
        """
        foreign = {str(order["journal_entry_id"]) for order in orders if order.get("journal_entry_id") is not None}
        references = {normalize_reference(item.get("structured_reference", "")) for item in (*orders, *members)}
        references.discard("")
        if not references:
            return foreign
        for entry in journal:
            if entry.get("entry_id") is None:
                continue
            texts = [normalize_reference(entry.get(key, "")) for key in ("reason", "note", "counterparty")]
            if any(reference in text for reference in references for text in texts):
                foreign.add(str(entry["entry_id"]))
        return foreign

    @classmethod
    def match_payments(
        cls,
        session: dict[str, Any],
        tickets: list[dict[str, Any]],
        journal: list[dict[str, Any]],
        excluded_ids: set[str] | None = None,
    ) -> dict[str, int]:
        """
        Match the elements of a closed session with the income entries of the journal.

        Tickets and the closing are modified in place. The cash sheet of the closing is attached to the matched
        entries that have no supporting document yet. Entries need an ``entry_id``.

        Args:
            session: Configuration of the counter session (with its ``closing``).
            tickets: Tickets of the session.
            journal: Journal entries (dictionaries).
            excluded_ids: Ids (as text) of the entries that cannot be the cash deposit nor the card total
                (see ``get_foreign_ids``).

        Returns:
            The numbers of newly matched elements: ``qr``, ``cash`` and ``card``, plus ``check`` (QR payments found
            with another amount) and ``ambiguous`` (groups with several entries of the same amount, left unmatched).
        """
        result = {"qr": 0, "cash": 0, "card": 0, "check": 0, "ambiguous": 0}
        closing = session.get("closing")
        if not isinstance(closing, dict):
            return result

        claimed = {str(entry_id) for entry_id in (excluded_ids or ())}
        claimed.update(str(ticket["journal_entry_id"]) for ticket in tickets if ticket.get("journal_entry_id") is not None)
        claimed.update(str(closing[entry_key]) for _amount, entry_key, _result in _GROUPS if closing.get(entry_key) is not None)
        incomes = [(entry, to_money(entry.get("income"))) for entry in journal if entry.get("entry_id") is not None]
        incomes = [(entry, income) for entry, income in incomes if income > Decimal("0.00")]
        matched: list[dict[str, Any]] = []

        for ticket in tickets:
            reference = normalize_reference(ticket.get("structured_reference", ""))
            if not reference or ticket.get("journal_entry_id") is not None:
                continue
            for entry, income in incomes:
                fields = (entry.get("reason", ""), entry.get("note", ""), entry.get("counterparty", ""))
                if not any(reference in normalize_reference(field) for field in fields):
                    continue
                ticket["journal_entry_id"] = entry["entry_id"]
                ticket["payment_date"] = entry.get("date", "")
                if income != to_money(ticket.get("total")):
                    ticket["received_amount"] = float(income)
                    result["check"] += 1
                claimed.add(str(entry["entry_id"]))
                matched.append(entry)
                result["qr"] += 1
                break

        closed_on = str(closing.get("closed_on", ""))
        for amount_key, entry_key, result_key in _GROUPS:
            amount = to_money(closing.get(amount_key))
            if amount <= Decimal("0.00") or closing.get(entry_key) is not None:
                continue
            candidates = [
                entry for entry, income in incomes if income == amount and str(entry.get("date", "")) >= closed_on and str(entry["entry_id"]) not in claimed
            ]
            if len(candidates) > 1:
                result["ambiguous"] += 1
            elif candidates:
                closing[entry_key] = candidates[0]["entry_id"]
                claimed.add(str(candidates[0]["entry_id"]))
                matched.append(candidates[0])
                result[result_key] += 1

        document = closing.get("document")
        if document:
            for entry in matched:
                if not has_supporting_doc(entry):
                    entry["supporting_doc"] = document

        logger.debug(f"Counter reconciliation: {result}")
        return result
