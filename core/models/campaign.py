"""
CampaignOrder — Typed model of an order placed during a sales campaign
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


@dataclass
class CampaignOrder:
    """
    One order of a sales / pre-order campaign.

    Attributes:
        ref: Order reference (typically the structured communication, VCS).
        name: Name of the customer.
        amount: Amount of the order (``Decimal``, 2 decimals).
        status: Order status (e.g. "En cours", "Payé").
    """

    ref: str
    name: str
    amount: Decimal = Decimal("0.00")
    status: str = "En cours"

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
            status=str(data.get("status", "En cours")),
        )
