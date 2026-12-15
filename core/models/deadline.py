"""
LegalDeadline — Typed model of a Belgian legal or fiscal deadline
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from dataclasses import dataclass
from typing import Any

# Stored progress statuses of a deadline (translated at display time)
DEADLINE_TODO = "todo"
DEADLINE_TODO_PRIORITY = "todo_priority"
DEADLINE_DONE = "done"
DEADLINE_EXEMPT = "exempt"


@dataclass
class LegalDeadline:
    """
    One deadline of the legal calendar (general assembly, registry filing, tax return, UBO...).

    Attributes:
        due_date: Day and month as ``MM-DD`` (e.g. "03-31"). The year comes from the fiscal year.
        title: Code of a standard obligation (e.g. "ipm_return"), or the text typed for a custom one.
        recipient: Code of a standard organization (e.g. "fps_finance"), or the text typed for a custom one.
        status: One of ``DEADLINE_TODO``, ``DEADLINE_TODO_PRIORITY``, ``DEADLINE_DONE`` and ``DEADLINE_EXEMPT``.
    """

    due_date: str
    title: str
    recipient: str
    status: str = DEADLINE_TODO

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
            status=str(data.get("status", DEADLINE_TODO)),
        )
