"""
CampaignManager — Sales campaigns and pre-orders: statistics and payment reconciliation
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import logging
import re
import unicodedata
from decimal import Decimal
from typing import Any

from core.models.campaign import ORDER_AMOUNT_CHECK, ORDER_CANCELLED, ORDER_PAID, ORDER_PAID_TRANSFER, PAID_STATUSES
from core.utils.money import quantize_money, to_money
from core.utils.structured_reference import normalize_reference

logger = logging.getLogger("ASBEL.CampaignManager")

# Structured communication (VCS): +++123/4567/89012+++
_VCS_PATTERN = re.compile(r"\+{3}\s*\d{3}/\d{4}/\d{5}\s*\+{3}")


def _plain(text: Any) -> str:
    """Return a text lowercased and without accents."""
    decomposed = unicodedata.normalize("NFKD", str(text or "").casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _words(text: Any) -> set[str]:
    """Return the words of a text, lowercased and without accents."""
    return set(re.findall(r"[a-z0-9]+", _plain(text)))


def _contains_label(text: Any, label: Any) -> bool:
    """
    Tell whether a label (such as ``BC-2026-001``) appears as a whole in a text.

    Case, accents and separators are ignored, but ``BC-2026-0010`` is not ``BC-2026-001``.
    """
    tokens = re.findall(r"[a-z0-9]+", _plain(label))
    if not tokens:
        return False
    pattern = r"(?<![a-z0-9])" + r"[^a-z0-9]*".join(re.escape(token) for token in tokens) + r"(?![a-z0-9])"
    return re.search(pattern, _plain(text)) is not None


class CampaignManager:
    """
    Business logic of the sales campaigns: financial summary of the orders and automatic
    reconciliation with the bank payments through the structured communication (VCS).

    An order is a dictionary with the keys ``amount`` (or ``total``), ``status``, ``product``
    and ``structured_reference`` (the VCS used to match the bank payments).
    """

    @staticmethod
    def compute_total(catalog: dict[str, Any], items: dict[str, Any]) -> Decimal:
        """
        Compute the amount of an order from its quantities and the prices of its catalog.

        Args:
            catalog: Product name -> unit price.
            items: Product name -> ordered quantity. A product missing from the catalog counts for 0.

        Returns:
            The total amount, as a ``Decimal`` with 2 decimals.
        """
        total = Decimal("0.00")
        for name, quantity in items.items():
            total += to_money(catalog.get(name, 0)) * int(quantity or 0)
        return quantize_money(total)

    @staticmethod
    def settle_amount_check(order: dict[str, Any]) -> None:
        """
        Mark an order as paid when the amount received now equals the amount of the order.

        Only an order with the status "amount to check" is concerned.

        Args:
            order: The order, modified in place.
        """
        if order.get("status") == ORDER_AMOUNT_CHECK and to_money(order.get("received_amount")) == to_money(order.get("amount")):
            order["status"] = ORDER_PAID_TRANSFER
            order.pop("received_amount", None)

    @classmethod
    def match_payments(cls, orders_list: list[dict[str, Any]], journal_data: list[dict[str, Any]]) -> tuple[int, int]:
        """
        Match the unpaid orders with the income entries of the journal.

        An order is matched on its structured reference, on the reference of its order form
        (``BC-2026-001``), or else on the customer name together with the exact amount.
        When a reference is found with the right amount the order is marked
        "paid_transfer". When the amount differs, the order gets the status "amount_check" and the
        amount received is kept in ``received_amount``.

        Args:
            orders_list: Orders of the fiscal year, modified in place.
            journal_data: Journal entries (dictionaries with ``income``, ``reason``, ``note``, ``counterparty``, ``date``).

        Returns:
            A tuple ``(paid_count, check_count)`` of the orders newly marked paid, and newly flagged to check.
        """
        paid_count = 0
        check_count = 0
        income_entries = [(entry, to_money(entry.get("income"))) for entry in journal_data if to_money(entry.get("income")) > Decimal("0.00")]

        for order in orders_list:
            if str(order.get("status", "")) in PAID_STATUSES:
                continue

            expected = to_money(order.get("amount"))
            reference = normalize_reference(order.get("structured_reference", ""))
            order_ref = str(order.get("ref", ""))
            customer_words = _words(order.get("name", ""))

            for entry, income in income_entries:
                fields = (entry.get("reason", ""), entry.get("note", ""), entry.get("counterparty", ""))
                # The reference is compared digit by digit in each field, whatever the separators typed
                by_reference = bool(reference) and any(reference in normalize_reference(field) for field in fields)
                # The reference of the order form, when the customer typed it as communication
                by_order_ref = bool(order_ref) and any(_contains_label(field, order_ref) for field in fields)
                # The name matches when all its words are found, in any order, without accents or case
                by_name = bool(customer_words) and customer_words <= _words(" ".join(str(field) for field in fields)) and expected > Decimal("0.00") and income == expected
                if not (by_reference or by_order_ref or by_name):
                    continue

                status = ORDER_PAID_TRANSFER if income == expected else ORDER_AMOUNT_CHECK
                if status == ORDER_PAID_TRANSFER:
                    order.pop("received_amount", None)
                    paid_count += 1
                else:
                    if order.get("status") != ORDER_AMOUNT_CHECK or order.get("received_amount") != float(income):
                        check_count += 1
                    order["received_amount"] = float(income)
                order["status"] = status
                order["payment_date"] = entry.get("date", "")
                if entry.get("entry_id") is not None:
                    order["journal_entry_id"] = entry["entry_id"]
                break
            else:
                logger.debug(
                    f"No payment found for order {order.get('ref')} "
                    f"(amount {expected}, reference {reference or '-'}, {len(income_entries)} income entries examined)"
                )

        return paid_count, check_count

    @staticmethod
    def summarize_closing(orders_list: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Summarize the orders of a campaign for its closing report.

        Cancelled orders are ignored. The paid orders give the amount collected, the orders whose payment
        has to be checked give the amount received, and the others give the amount still to collect.

        Args:
            orders_list: Orders of the campaign.

        Returns:
            A dictionary with ``order_count``, ``paid_count``, ``paid_total``, ``check_count``, ``check_total``,
            ``pending_count`` and ``pending_total`` (totals are ``Decimal``).
        """
        summary = {
            "order_count": 0,
            "paid_count": 0,
            "paid_total": Decimal("0.00"),
            "check_count": 0,
            "check_total": Decimal("0.00"),
            "pending_count": 0,
            "pending_total": Decimal("0.00"),
        }
        for order in orders_list:
            status = str(order.get("status", ""))
            if status == ORDER_CANCELLED:
                continue
            summary["order_count"] += 1
            if status in PAID_STATUSES:
                group, amount = "paid", to_money(order.get("amount"))
            elif status == ORDER_AMOUNT_CHECK:
                group, amount = "check", to_money(order.get("received_amount"))
            else:
                group, amount = "pending", to_money(order.get("amount"))
            summary[f"{group}_count"] += 1
            summary[f"{group}_total"] += amount
        return summary

    @staticmethod
    def find_campaign_entries(campaign_name: str, orders_list: list[dict[str, Any]], journal_data: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Find the journal entries belonging to a campaign.

        An entry belongs to the campaign when an order was matched with it (``journal_entry_id``),
        or when its reason is the name of the campaign (entries typed by hand).

        Args:
            campaign_name: Name of the campaign.
            orders_list: Orders of this campaign.
            journal_data: Journal entries.

        Returns:
            The matching entries (the same dictionaries as in ``journal_data``).
        """
        linked_ids = {str(order["journal_entry_id"]) for order in orders_list if order.get("journal_entry_id") is not None}
        name = str(campaign_name).lower()
        return [
            entry
            for entry in journal_data
            if (entry.get("entry_id") is not None and str(entry["entry_id"]) in linked_ids) or str(entry.get("reason", "")).lower() == name
        ]

    @staticmethod
    def next_order_number(orders_list: list[dict[str, Any]], year: int) -> int:
        """
        Return the number following the highest order form number of the fiscal year.

        Order forms are referenced ``BC-<year>-<number>`` and the numbering is shared by all the
        campaigns of the fiscal year.

        Args:
            orders_list: Orders of the fiscal year (all campaigns).
            year: Year of the fiscal year.

        Returns:
            The next free number (1 when no order form exists yet).
        """
        prefix = f"BC-{int(year)}-"
        numbers = []
        for order in orders_list:
            ref = str(order.get("ref", ""))
            suffix = ref[len(prefix):]
            if ref.startswith(prefix) and suffix.isdigit():
                numbers.append(int(suffix))
        return max(numbers, default=0) + 1

    @staticmethod
    def _order_key(order: dict[str, Any]) -> tuple:
        """Return the identity of an order: its structured reference, else its reference, campaign and name."""
        digits = normalize_reference(order.get("structured_reference", ""))
        if digits:
            return ("vcs", digits)
        return ("ref", str(order.get("ref", "")), str(order.get("campaign", "")), str(order.get("name", "")))

    @classmethod
    def merge_orders(cls, existing: list[dict[str, Any]], imported: list[dict[str, Any]]) -> tuple[int, int]:
        """
        Merge imported orders (nomad export) into the orders of the fiscal year, without duplicates.

        An imported order that already exists replaces the existing one when it differs: the nomad
        device is where the orders were encoded. An unknown order is appended.

        Args:
            existing: Orders of the fiscal year, modified in place.
            imported: Orders read from the nomad export.

        Returns:
            A tuple ``(added_count, updated_count)``.
        """
        index = {cls._order_key(order): position for position, order in enumerate(existing)}
        added_count = 0
        updated_count = 0
        for order in imported:
            if not isinstance(order, dict):
                continue
            key = cls._order_key(order)
            if key in index:
                position = index[key]
                if existing[position] != order:
                    existing[position] = order
                    updated_count += 1
            else:
                existing.append(order)
                index[key] = len(existing) - 1
                added_count += 1
        return added_count, updated_count

    @classmethod
    def calculate_campaign_stats(cls, orders_list: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Summarize the orders of a campaign and the progress of their payment.

        An order counts as paid when its status is "paid", "delivered_paid" or "paid_transfer".

        Returns:
            A dictionary with ``order_count``, ``total_amount``, ``paid_amount``, ``pending_amount``,
            ``paid_count``, ``pending_count`` and ``sales_by_product`` (product -> amount). Amounts are ``Decimal``.
        """
        total_amount = Decimal("0.00")
        paid_amount = Decimal("0.00")
        pending_amount = Decimal("0.00")
        paid_count = 0
        pending_count = 0
        sales_by_product: dict[str, Decimal] = {}

        for order in orders_list:
            amount = to_money(order.get("amount", order.get("total", 0.0)))
            total_amount += amount

            status = str(order.get("status", ""))
            if status in PAID_STATUSES:
                paid_amount += amount
                paid_count += 1
            else:
                pending_amount += amount
                pending_count += 1

            product = str(order.get("product", "Produits divers"))
            sales_by_product[product] = sales_by_product.get(product, Decimal("0.00")) + amount

        return {
            "order_count": len(orders_list),
            "total_amount": total_amount,
            "paid_amount": paid_amount,
            "pending_amount": pending_amount,
            "paid_count": paid_count,
            "pending_count": pending_count,
            "sales_by_product": sales_by_product,
        }

    @classmethod
    def reconcile_vcs_payments(cls, orders_list: list[dict[str, Any]], journal_data: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
        """
        Mark the orders as paid when a matching income exists in the journal.

        An income matches an order when its reason, note or counterparty contains the structured
        communication of the order and its amount covers the order amount.

        Args:
            orders_list: Orders of the campaign (not modified).
            journal_data: Journal entries (dictionaries with ``income``, ``reason``, ``note``, ``counterparty``).

        Returns:
            A tuple ``(updated_orders, matched_count)`` where the orders are copies and ``matched_count``
            is the number of orders newly marked "paid".
        """
        matched_count = 0
        paid_by_vcs: dict[str, Decimal] = {}

        for entry in journal_data:
            income = to_money(entry.get("income"))
            if income <= Decimal("0.00"):
                continue

            text = f"{entry.get('reason', '')} {entry.get('note', '')} {entry.get('counterparty', '')}"
            match = _VCS_PATTERN.search(text)
            if match:
                paid_by_vcs[match.group(0).replace(" ", "")] = income

        updated_orders = []
        for order in orders_list:
            order_copy = dict(order)
            vcs_ref = str(order_copy.get("structured_reference", "")).replace(" ", "")

            if vcs_ref in paid_by_vcs:
                paid_amount = paid_by_vcs[vcs_ref]
                order_amount = to_money(order_copy.get("amount"))

                if paid_amount >= order_amount and str(order_copy.get("status", "")) not in PAID_STATUSES:
                    order_copy["status"] = ORDER_PAID
                    matched_count += 1
                    logger.info(f"Order {vcs_ref} reconciled ({paid_amount} €).")

            updated_orders.append(order_copy)

        return updated_orders, matched_count
