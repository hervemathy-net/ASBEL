"""
Counter models — Typed models of the cash counter (products, tickets and sessions)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


@dataclass
class CatalogProduct:
    """
    Product of the counter catalog.

    Attributes:
        name: Product label.
        price: Unit price (``Decimal``, 2 decimals).
        category: Catalog category (e.g. "Boissons").
    """

    name: str
    price: Decimal = Decimal("0.00")
    category: str = "Général"

    def __post_init__(self):
        """Coerce the price to ``Decimal`` quantized to 2 decimals (0.00 when invalid)."""
        if not isinstance(self.price, Decimal):
            try:
                self.price = Decimal(str(self.price or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.price = Decimal("0.00")

    def to_dict(self) -> dict[str, Any]:
        """Serialize the product to a JSON-compatible dictionary (price as float)."""
        return {"name": self.name, "price": float(self.price), "category": self.category}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CatalogProduct":
        """Build a product from a dictionary produced by ``to_dict``."""
        return cls(
            name=str(data.get("name", "Article")),
            price=Decimal(str(data.get("price", 0.0) or 0.0)).quantize(Decimal("0.01")),
            category=str(data.get("category", "Général")),
        )


@dataclass
class SaleTicket:
    """
    One sale registered at the counter.

    Attributes:
        ticket_id: Ticket number (e.g. "TK-0001").
        timestamp: Sale date and time, format "YYYY-MM-DD HH:MM:SS".
        mode: Payment mode ("Cash" or "QR SEPA").
        total: Amount of the sale (``Decimal``, 2 decimals).
        detail: Description of what was sold.
        ticket_count: Number of tickets (or items) sold in this sale.
    """

    ticket_id: str = ""
    timestamp: str = field(default_factory=lambda: datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    mode: str = "Cash"
    total: Decimal = Decimal("0.00")
    detail: str = ""
    ticket_count: int = 1

    def __post_init__(self):
        """Coerce the total to ``Decimal`` quantized to 2 decimals (0.00 when invalid)."""
        if not isinstance(self.total, Decimal):
            try:
                self.total = Decimal(str(self.total or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            except Exception:
                self.total = Decimal("0.00")

    def to_dict(self) -> dict[str, Any]:
        """Serialize the ticket to a JSON-compatible dictionary (total as float)."""
        return {
            "ticket_id": self.ticket_id,
            "timestamp": self.timestamp,
            "mode": self.mode,
            "total": float(self.total),
            "detail": self.detail,
            "ticket_count": self.ticket_count,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SaleTicket":
        """Build a ticket from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            ticket_id=str(data.get("ticket_id", "")),
            timestamp=str(data.get("timestamp", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
            mode=str(data.get("mode", "Cash")),
            total=Decimal(str(data.get("total", 0.0) or 0.0)).quantize(Decimal("0.01")),
            detail=str(data.get("detail", "")),
            ticket_count=int(data.get("ticket_count", 1)),
        )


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
