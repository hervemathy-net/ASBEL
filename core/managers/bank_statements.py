"""
BankStatementManager — Follow-up of the monthly bank statements of a fiscal year
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

Bank statements are mandatory in the accounts of a non-profit association, but a bank does not
always issue one every month. The user therefore confirms that the statements are in order up to
the previous month; the reminder only concerns the months that are not confirmed yet.
"""

import datetime
import re
from typing import Any

from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR, DOCUMENTS_META_FILE, META_FILE
from core.utils.session_files import read_session_json, write_session_json

# Category code of the bank statements in the documents archive.
STATEMENTS_CATEGORY = "bank_statements"

# Key of ``documents_meta.json`` holding the last month confirmed by the user, as "YYYY-MM".
CONFIRMED_KEY = "statements_confirmed_until"

_CONFIRMED_MONTH = re.compile(r"^(\d{4})-(\d{2})$")


class BankStatementManager:
    """
    Tells which months of the fiscal year still need their bank statement to be confirmed.

    The confirmation is persisted in ``documents_meta.json`` of the active container.
    """

    @classmethod
    def get_last_due_month(cls, year: int, today: datetime.date | None = None) -> int:
        """
        Return the last month (0 to 12) whose bank statement is expected: the month before today.

        Args:
            year: Fiscal year.
            today: Date used as "today" (the real date by default).
        """
        today = today or datetime.date.today()
        if year < today.year:
            return 12
        if year > today.year:
            return 0
        return today.month - 1

    @classmethod
    def get_confirmed_month(cls, year: int) -> int:
        """Return the last month (0 to 12) confirmed by the user for the given year, 0 when none."""
        data = read_session_json(DOCUMENTS_META_FILE, {})
        value = data.get(CONFIRMED_KEY) if isinstance(data, dict) else None
        match = _CONFIRMED_MONTH.match(str(value or ""))
        if not match or int(match.group(1)) != year:
            return 0
        return min(int(match.group(2)), 12)

    @classmethod
    def count_archived(cls) -> int:
        """Return the number of bank statements archived in the container."""
        data = read_session_json(DOCUMENTS_META_FILE, {})
        files = data.get("files") if isinstance(data, dict) else None
        if not isinstance(files, dict):
            return 0
        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        return sum(
            1
            for name, info in files.items()
            if isinstance(info, dict) and info.get("category") == STATEMENTS_CATEGORY and (docs_dir / name).exists()
        )

    @classmethod
    def get_status(cls, today: datetime.date | None = None) -> dict[str, Any] | None:
        """
        Return the follow-up of the bank statements of the active fiscal year.

        Returns:
            None when no fiscal year is open. Otherwise a dictionary with ``year``, ``first_month``
            and ``last_month`` (period still to confirm), ``missing_count``, ``archived_count``
            and ``is_complete``.
        """
        meta = read_session_json(META_FILE, {})
        try:
            year = int(meta.get("year"))
        except (AttributeError, TypeError, ValueError):
            return None

        last_month = cls.get_last_due_month(year, today)
        confirmed = cls.get_confirmed_month(year)
        missing = max(last_month - confirmed, 0)
        return {
            "year": year,
            "first_month": confirmed + 1,
            "last_month": last_month,
            "missing_count": missing,
            "archived_count": cls.count_archived(),
            "is_complete": missing == 0,
        }

    @classmethod
    def confirm_due_months(cls, today: datetime.date | None = None) -> bool:
        """
        Record that the statements are in order up to the previous month.

        Returns:
            False when no fiscal year is open or when the file cannot be written.
        """
        status = cls.get_status(today)
        if status is None:
            return False
        if status["is_complete"]:
            return True

        data = read_session_json(DOCUMENTS_META_FILE, {})
        if not isinstance(data, dict):
            data = {}
        data[CONFIRMED_KEY] = f"{status['year']}-{status['last_month']:02d}"
        return write_session_json(DOCUMENTS_META_FILE, data)

    @staticmethod
    def format_period(status: dict[str, Any]) -> str:
        """Return the period still to confirm as "MM/YYYY", or "MM/YYYY – MM/YYYY" for several months."""
        first = f"{status['first_month']:02d}/{status['year']}"
        if status["first_month"] == status["last_month"]:
            return first
        return f"{first} – {status['last_month']:02d}/{status['year']}"
