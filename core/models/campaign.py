"""
CampaignOrder — Typed model of an order placed during a sales campaign
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

# Stored codes of the order status (translated only when displayed)
ORDER_PENDING = "pending"
ORDER_DELIVERED = "delivered"
ORDER_PAID = "paid"
ORDER_DELIVERED_PAID = "delivered_paid"
ORDER_CANCELLED = "cancelled"
ORDER_PAID_TRANSFER = "paid_transfer"
# A payment was received but its amount differs from the amount of the order
ORDER_AMOUNT_CHECK = "amount_check"

# Status of an order form handed back by the customer (pending is ORDER_PENDING)
FORM_DONE = "done"

# Statuses of an order whose payment has been received
PAID_STATUSES = (ORDER_PAID, ORDER_DELIVERED_PAID, ORDER_PAID_TRANSFER)


@dataclass
class CampaignOrder:
    """
    One order of a sales / pre-order campaign.

    Attributes:
        ref: Order reference (typically the structured communication, VCS).
        name: Name of the customer.
        amount: Amount of the order (``Decimal``, 2 decimals).
        status: Order status code (e.g. "pending", "paid").
    """

    ref: str
    name: str
    amount: Decimal = Decimal("0.00")
    status: str = ORDER_PENDING

    def __post_init__(self):
        """Coerce the amount to ``Decimal`` quantized to 2 decimals."""
        if not isinstance(self.amount, Decimal):
            self.amount = Decimal(str(self.amount or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the order to a JSON-compatible dictionary (amount as float)."""
        return {"ref": self.ref, "name": self.name, "amount": float(self.amount), "status": self.status}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CampaignOrder":
        """Build an order from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            ref=str(data.get("ref", "")),
            name=str(data.get("name", "")),
            amount=Decimal(str(data.get("amount", 0.0) or 0.0)).quantize(Decimal("0.01")),
            status=str(data.get("status", ORDER_PENDING)),
        )
