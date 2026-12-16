"""
DuesReconciliationManager — Automatic matching of member dues with the structured references of the journal
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal
from typing import Any

from core.models.journal_entry import JournalEntry
from core.models.member import DUES_DUE, DUES_PAID, DUES_PENDING
from core.utils.money import to_money
from core.utils.structured_reference import normalize_reference


class DuesReconciliationManager:
    """
    Marks the dues of the members as paid when the journal holds an income carrying their
    structured communication (VCS) for at least the dues amount.
    """

    @classmethod
    def match_payments(cls, members: list[dict[str, Any]], journal: list[Any]) -> int:
        """
        Update in place the dues status of the members whose payment is found in the journal.

        Args:
            members: Member dictionaries (see ``Member.to_dict``); modified in place.
            journal: Journal entries (dictionaries or ``JournalEntry``).

        Returns:
            The number of members whose dues were marked as paid.
        """
        payments: list[tuple[Decimal, list[str]]] = []
        for item in journal:
            entry = item if isinstance(item, JournalEntry) else JournalEntry.from_dict(item)
            if entry.income > Decimal("0.00"):
                texts = [normalize_reference(text) for text in (entry.reason, entry.note, entry.counterparty)]
                payments.append((entry.income, texts))

        count = 0
        for member in members:
            reference = normalize_reference(member.get("structured_reference", ""))
            if not reference or member.get("dues_status") not in (DUES_PENDING, DUES_DUE):
                continue
            amount = to_money(member.get("dues_amount"))
            if any(income >= amount and reference in digits for income, texts in payments for digits in texts):
                member["dues_status"] = DUES_PAID
                count += 1
        return count
