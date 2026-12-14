"""
Counter models — Typed model of the cash counter session
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


@dataclass
class CounterSession:
    """
    One counter session (an event during which sales are registered).

    Attributes:
        event_name: Name of the event.
        opened_at: Opening date, ISO format (YYYY-MM-DD).
        initial_float: Cash float placed in the till at opening.
        counted_final_float: Cash actually counted at closing.
        cash_receipts: Total of the cash sales.
        qr_receipts: Total of the QR (SEPA transfer) sales.
        status: "open" or "closed".
    """

    event_name: str = "Comptoir"
    opened_at: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    initial_float: Decimal = Decimal("0.00")
    counted_final_float: Decimal = Decimal("0.00")
    cash_receipts: Decimal = Decimal("0.00")
    qr_receipts: Decimal = Decimal("0.00")
    status: str = "open"

    def __post_init__(self):
        """Coerce every amount to ``Decimal`` quantized to 2 decimals (0.00 when invalid)."""
        for name in ("initial_float", "counted_final_float", "cash_receipts", "qr_receipts"):
            value = getattr(self, name)
            if not isinstance(value, Decimal):
                try:
                    setattr(self, name, Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                except Exception:
                    setattr(self, name, Decimal("0.00"))

    @property
    def total_receipts(self) -> Decimal:
        """Total of all the sales (cash + QR)."""
        return self.cash_receipts + self.qr_receipts

    @total_receipts.setter
    def total_receipts(self, value: Any):
        """Derived value: assignment is ignored."""

    @property
    def expected_cash(self) -> Decimal:
        """Cash expected in the till: initial float + cash sales."""
        return self.initial_float + self.cash_receipts

    @expected_cash.setter
    def expected_cash(self, value: Any):
        """Derived value: assignment is ignored."""

    @property
    def cash_variance(self) -> Decimal:
        """Difference between the counted cash and the expected cash (negative = missing cash)."""
        return self.counted_final_float - self.expected_cash

    @cash_variance.setter
    def cash_variance(self, value: Any):
        """Derived value: assignment is ignored."""

    def to_dict(self) -> dict[str, Any]:
        """Serialize the session to a JSON-compatible dictionary (amounts as floats)."""
        return {
            "event_name": self.event_name,
            "opened_at": self.opened_at,
            "initial_float": float(self.initial_float),
            "counted_final_float": float(self.counted_final_float),
            "cash_receipts": float(self.cash_receipts),
            "qr_receipts": float(self.qr_receipts),
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CounterSession":
        """Build a session from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            event_name=str(data.get("event_name", "Comptoir")),
            opened_at=str(data.get("opened_at", datetime.date.today().strftime("%Y-%m-%d"))),
            initial_float=Decimal(str(data.get("initial_float", 0.0) or 0.0)).quantize(Decimal("0.01")),
            counted_final_float=Decimal(str(data.get("counted_final_float", 0.0) or 0.0)).quantize(Decimal("0.01")),
            cash_receipts=Decimal(str(data.get("cash_receipts", 0.0) or 0.0)).quantize(Decimal("0.01")),
            qr_receipts=Decimal(str(data.get("qr_receipts", 0.0) or 0.0)).quantize(Decimal("0.01")),
            status=str(data.get("status", "open")),
        )
