"""
CampaignManager — Sales campaigns and pre-orders: statistics and payment reconciliation
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import logging
import re
from decimal import Decimal
from typing import Any

from core.models.campaign import ORDER_PAID, PAID_STATUSES
from core.utils.money import to_money

logger = logging.getLogger("ASBEL.CampaignManager")

# Structured communication (VCS): +++123/4567/89012+++
_VCS_PATTERN = re.compile(r"\+{3}\s*\d{3}/\d{4}/\d{5}\s*\+{3}")


class CampaignManager:
    """
    Business logic of the sales campaigns: financial summary of the orders and automatic
    reconciliation with the bank payments through the structured communication (VCS).

    An order is a dictionary with the keys ``amount`` (or ``total``), ``status``, ``product``
    and ``structured_reference`` (the VCS used to match the bank payments).
    """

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
