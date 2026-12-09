"""
LegalDeadline — Typed model of a Belgian legal or fiscal deadline
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from typing import Any


@dataclass
class LegalDeadline:
    """
    One deadline of the legal calendar (general assembly, registry filing, tax return, UBO...).

    Attributes:
        due_date: Day and month as free text, in French (e.g. "31 Mars"). The year comes from the fiscal year.
        title: Obligation to fulfil.
        recipient: Organization the obligation is addressed to.
        status: Progress status (e.g. "À réaliser", "Effectuée / Conforme").
    """

    due_date: str
    title: str
    recipient: str
    status: str = "À réaliser"

    def to_dict(self) -> dict[str, Any]:
        """Serialize the deadline to a JSON-compatible dictionary."""
        return {"due_date": self.due_date, "title": self.title, "recipient": self.recipient, "status": self.status}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LegalDeadline":
        """Build a deadline from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            due_date=str(data.get("due_date", "")),
            title=str(data.get("title", "")),
            recipient=str(data.get("recipient", "")),
            status=str(data.get("status", "À réaliser")),
        )
