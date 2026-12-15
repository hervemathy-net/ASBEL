"""
LegalCalendarManager — Legal, fiscal and administrative deadlines of Belgian non-profit associations
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import calendar
import datetime
import re
from typing import Any

from core.managers.i18n import I18nManager
from core.models.deadline import DEADLINE_DONE, DEADLINE_EXEMPT, DEADLINE_TODO, DEADLINE_TODO_PRIORITY, LegalDeadline
from core.utils.filenames import DEADLINES_FILE
from core.utils.session_files import read_session_json, write_session_json

# A stored due date is "MM-DD" (the year comes from the fiscal year); the user types "DD/MM".
_STORED_DATE = re.compile(r"^(\d{2})-(\d{2})$")
_TYPED_DATE = re.compile(r"^\s*(\d{1,2})\s*[/.\-]\s*(\d{1,2})\s*$")

# Recipient code used when the user does not give one.
DEFAULT_RECIPIENT = "administration"

# Titles and recipients are codes translated by ``ld_title_<code>`` and ``ld_recipient_<code>``.
DEFAULT_LEGAL_DEADLINES = [
    {"due_date": "03-31", "title": "ipm_return", "recipient": "fps_finance", "status": DEADLINE_TODO},
    {"due_date": "03-31", "title": "vat_listing", "recipient": "fps_finance_vat", "status": DEADLINE_TODO},
    {"due_date": "06-30", "title": "general_assembly", "recipient": "members_assembly", "status": DEADLINE_TODO_PRIORITY},
    {"due_date": "07-31", "title": "annual_accounts_filing", "recipient": "enterprise_court_registry", "status": DEADLINE_TODO},
    {"due_date": "12-31", "title": "ubo_confirmation", "recipient": "ubo_register", "status": DEADLINE_TODO},
]

# Titles of the standard deadlines: any other title was typed by the user.
STANDARD_TITLES = frozenset(d["title"] for d in DEFAULT_LEGAL_DEADLINES)

# Statuses of a deadline that needs no further action (fulfilled or exempted).
SETTLED_STATUSES = (DEADLINE_DONE, DEADLINE_EXEMPT)

# Status reached when a deadline is toggled: to do -> done -> exempt -> to do.
NEXT_STATUS = {
    DEADLINE_TODO: DEADLINE_DONE,
    DEADLINE_TODO_PRIORITY: DEADLINE_DONE,
    DEADLINE_DONE: DEADLINE_EXEMPT,
    DEADLINE_EXEMPT: DEADLINE_TODO,
}


class LegalCalendarManager:
    """
    Tracks the legal obligations of a Belgian nano non-profit association (general assembly,
    registry filing, heritage tax, UBO register, VAT) and feeds the dashboard.

    Deadlines are persisted in ``deadlines.json`` of the active container.
    """

    @classmethod
    def get_default_deadlines(cls, year: int = 2026) -> list[LegalDeadline]:
        """Return the standard deadlines of a fiscal year, as typed objects."""
        return [LegalDeadline.from_dict(d) for d in DEFAULT_LEGAL_DEADLINES]

    @classmethod
    def load_deadlines(cls, year: int = 2026) -> list[LegalDeadline]:
        """
        Load the deadlines of the active container.

        When the file does not exist or is empty, the default deadlines are written and returned.
        """
        data = read_session_json(DEADLINES_FILE)
        if isinstance(data, list):
            deadlines = [LegalDeadline.from_dict(item) for item in data if isinstance(item, dict)]
            if deadlines:
                return deadlines

        defaults = cls.get_default_deadlines(year)
        cls.save_deadlines(defaults)
        return defaults

    @classmethod
    def save_deadlines(cls, deadlines: list[LegalDeadline]) -> bool:
        """Write the deadlines to the active container. Return False on failure."""
        return write_session_json(DEADLINES_FILE, [deadline.to_dict() for deadline in deadlines])

    @classmethod
    def add_deadline(cls, title: str, due_date: str, recipient: str = DEFAULT_RECIPIENT, year: int = 2026) -> list[LegalDeadline]:
        """
        Add a custom deadline (status "to do") and return the updated list.

        Args:
            title: Obligation to fulfil, as typed by the user.
            due_date: Day and month as ``MM-DD`` (see ``parse_due_date``).
            recipient: Organization the obligation is addressed to ("internal" when blank).
            year: Fiscal year.
        """
        deadlines = cls.load_deadlines(year)
        deadlines.append(LegalDeadline(due_date=due_date.strip(), title=title.strip(), recipient=recipient.strip() or "internal", status=DEADLINE_TODO))
        cls.save_deadlines(deadlines)
        return deadlines

    @classmethod
    def toggle_deadline_status(cls, index: int, year: int = 2026) -> list[LegalDeadline]:
        """Move a deadline to its next status ("to do", "done", "exempt", then "to do" again) and return the updated list."""
        deadlines = cls.load_deadlines(year)
        if 0 <= index < len(deadlines):
            item = deadlines[index]
            item.status = NEXT_STATUS.get(item.status, DEADLINE_DONE)
            cls.save_deadlines(deadlines)
        return deadlines

    @classmethod
    def is_custom(cls, deadline: LegalDeadline) -> bool:
        """Tell whether a deadline was added by the user, and is not one of the standard obligations."""
        return deadline.title not in STANDARD_TITLES

    @classmethod
    def delete_deadline(cls, index: int, year: int = 2026) -> list[LegalDeadline]:
        """Delete a custom deadline and return the updated list. A standard deadline is never deleted."""
        deadlines = cls.load_deadlines(year)
        if 0 <= index < len(deadlines) and cls.is_custom(deadlines[index]):
            del deadlines[index]
            cls.save_deadlines(deadlines)
        return deadlines

    @classmethod
    def is_overdue(cls, deadline: LegalDeadline, active_year: int = 2026) -> bool:
        """
        Tell whether a deadline is past and not yet fulfilled.

        The real due date (see ``get_due_date``) is compared with today's date.
        A deadline whose date is unreadable is never overdue.
        """
        if deadline.status in SETTLED_STATUSES:
            return False

        due = cls.get_due_date(deadline, active_year)
        return due is not None and datetime.date.today() > due

    @classmethod
    def get_overdue_deadlines(cls, active_year: int = 2026) -> list[LegalDeadline]:
        """Return the deadlines that are past and not fulfilled."""
        return [d for d in cls.load_deadlines(active_year) if cls.is_overdue(d, active_year)]

    @classmethod
    def get_next_upcoming_deadline(cls, active_year: int = 2026) -> LegalDeadline | None:
        """
        Return the next deadline to fulfil.

        The unfulfilled deadlines are sorted by date. The first one that is not overdue is returned;
        when all of them are overdue (past fiscal year), the earliest one is returned instead.
        Returns None when every deadline is done.
        """
        pending = [d for d in cls.load_deadlines(active_year) if d.status not in SETTLED_STATUSES]
        if not pending:
            return None

        # Sort is stable: deadlines with an unreadable date go last, in their stored order.
        pending.sort(key=lambda d: cls.get_due_date(d, active_year) or datetime.date.max)
        upcoming = [d for d in pending if not cls.is_overdue(d, active_year)]
        return upcoming[0] if upcoming else pending[0]

    @classmethod
    def get_summary(cls, active_year: int = 2026) -> dict[str, Any]:
        """
        Return a summary for the dashboard.

        Returns:
            A dictionary with ``total_count``, ``completed_count``, ``overdue_count``, ``next_title``,
            ``next_date`` and ``has_overdue``.
        """
        deadlines = cls.load_deadlines(active_year)
        overdue = cls.get_overdue_deadlines(active_year)
        completed = [d for d in deadlines if d.status in SETTLED_STATUSES]
        next_deadline = cls.get_next_upcoming_deadline(active_year)

        return {
            "total_count": len(deadlines),
            "completed_count": len(completed),
            "overdue_count": len(overdue),
            "next_title": cls.get_title_label(next_deadline) if next_deadline else I18nManager.tr("ld_all_done"),
            "next_date": cls.format_due_date(next_deadline) if next_deadline else "—",
            "has_overdue": len(overdue) > 0,
        }

    @staticmethod
    def _translate(prefix: str, value: str) -> str:
        """Translate a standard code; any other text (typed by the user) is returned as is."""
        key = f"{prefix}{value}"
        text = I18nManager.tr(key)
        return value if text == key else text

    @classmethod
    def get_title_label(cls, deadline: LegalDeadline) -> str:
        """Return the title of a deadline in the active language."""
        return cls._translate("ld_title_", deadline.title)

    @classmethod
    def get_recipient_label(cls, deadline: LegalDeadline) -> str:
        """Return the recipient of a deadline in the active language."""
        return cls._translate("ld_recipient_", deadline.recipient)

    @classmethod
    def get_status_label(cls, deadline: LegalDeadline) -> str:
        """Return the status of a deadline in the active language."""
        return cls._translate("ld_status_", deadline.status)

    @classmethod
    def parse_due_date(cls, text: str) -> str | None:
        """
        Convert a date typed as "DD/MM" into the stored ``MM-DD`` form.

        Returns:
            The stored form, or None when the text is not a real day of the year.
        """
        match = _TYPED_DATE.match(str(text or ""))
        if not match:
            return None
        day, month = int(match.group(1)), int(match.group(2))
        try:
            datetime.date(2024, month, day)  # 2024 is a leap year: 29/02 is accepted
        except ValueError:
            return None
        return f"{month:02d}-{day:02d}"

    @classmethod
    def get_due_date(cls, deadline: LegalDeadline, year: int) -> datetime.date | None:
        """
        Return the due date of a deadline in the given year, or None when it is not a ``MM-DD`` date.

        Each container carries its own deadlines, so the year is always the one of its fiscal year.
        """
        match = _STORED_DATE.match(str(deadline.due_date or ""))
        if not match:
            return None
        month, day = int(match.group(1)), int(match.group(2))
        if not 1 <= month <= 12 or day < 1:
            return None
        return datetime.date(year, month, min(day, calendar.monthrange(year, month)[1]))

    @classmethod
    def format_due_date(cls, deadline: LegalDeadline) -> str:
        """Return the due date as "DD/MM" for display, or the stored text when it is not a ``MM-DD`` date."""
        due = cls.get_due_date(deadline, 2024)
        return due.strftime("%d/%m") if due else str(deadline.due_date or "")
