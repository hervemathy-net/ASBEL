"""
BudgetManager — Forecast budget of the fiscal year (one amount per PCMN income or expense account)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal

from core.managers.pcmn import PCMNManager
from core.utils.filenames import BUDGET_FILE
from core.utils.money import to_money
from core.utils.session_files import read_session_json, write_session_json


class BudgetManager:
    """Reads and writes the forecast budget stored in the session (``budget.json``)."""

    @classmethod
    def get_accounts(cls) -> list[dict[str, str]]:
        """
        List the PCMN accounts a budget can be set on: income (class 7) and expense (class 6).

        Returns:
            Dictionaries with ``code``, ``label`` and ``kind`` ("income" or "expense"), sorted by code.
        """
        accounts = PCMNManager.load_accounts()
        return [
            {"code": code, "label": str(accounts[code].get("label", "")), "kind": "income" if code.startswith("7") else "expense"}
            for code in sorted(accounts)
            if code[:1] in ("6", "7")
        ]

    @classmethod
    def load_amounts(cls) -> dict[str, Decimal]:
        """Return the budgeted amount of each account (accounts without amount are left out)."""
        data = read_session_json(BUDGET_FILE, {})
        raw = data.get("amounts", {}) if isinstance(data, dict) else {}
        amounts = {str(code): to_money(value) for code, value in raw.items()}
        return {code: value for code, value in amounts.items() if value > Decimal("0.00")}

    @classmethod
    def save_amounts(cls, amounts: dict[str, Decimal]) -> None:
        """
        Write the budget into the session.

        Args:
            amounts: Budgeted amount by account code. Zero or negative amounts are not stored.
        """
        cleaned = {code: str(to_money(value)) for code, value in sorted(amounts.items()) if to_money(value) > Decimal("0.00")}
        write_session_json(BUDGET_FILE, {"amounts": cleaned})
