"""
FiscalYearManager — Life cycle of a fiscal year: totals, carry-over, freezing and summary
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import logging
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from core.utils.filenames import JOURNAL_FILE, META_FILE

logger = logging.getLogger("ASBEL.FiscalYearManager")

_CASH_ACCOUNT_MARKERS = ("Espèces", "Caisse", "Cash")


def _to_money(value: Any) -> Decimal:
    """Convert a value to ``Decimal`` quantized to 2 decimals (0.00 when empty)."""
    return Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class FiscalYearManager:
    """
    Computes the figures of a fiscal year (income, expenses, treasury carried over to the next
    year) and freezes or unfreezes it. A frozen year is read-only.
    """

    @classmethod
    def calculate_totals_and_carryover(
        cls, journal_data: list[dict[str, Any]], initial_bank: Decimal = Decimal("0.00"), initial_cash: Decimal = Decimal("0.00")
    ) -> dict[str, Decimal]:
        """
        Compute the totals of a journal and the closing balances to carry over to year N+1.

        An entry belongs to the cash account when its ``account`` contains "Espèces", "Caisse"
        or "Cash"; every other entry is counted on the bank account.

        Args:
            journal_data: Journal entries (dictionaries with ``income``, ``expense`` and ``account``).
            initial_bank: Bank balance on 1 January.
            initial_cash: Cash balance on 1 January.

        Returns:
            A dictionary of ``Decimal`` values: ``total_income``, ``total_expense``, ``net_result``,
            ``initial_bank``, ``initial_cash``, ``final_bank``, ``final_cash`` and ``total_treasury``.
        """
        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")
        bank_ops = Decimal("0.00")
        cash_ops = Decimal("0.00")

        for item in journal_data:
            income = _to_money(item.get("income"))
            expense = _to_money(item.get("expense"))
            total_income += income
            total_expense += expense

            account = str(item.get("account", ""))
            if any(marker in account for marker in _CASH_ACCOUNT_MARKERS):
                cash_ops += income - expense
            else:
                bank_ops += income - expense

        final_bank = initial_bank + bank_ops
        final_cash = initial_cash + cash_ops

        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_result": total_income - total_expense,
            "initial_bank": initial_bank,
            "initial_cash": initial_cash,
            "final_bank": final_bank,
            "final_cash": final_cash,
            "total_treasury": final_bank + final_cash,
        }

    @classmethod
    def get_fiscal_year_info(cls, session_dir: str | Path) -> dict[str, Any]:
        """
        Return a summary of the fiscal year stored in a session directory.

        Returns:
            A dictionary with ``year``, ``org_name``, ``cbe_number``, ``iban``, ``frozen``,
            ``entry_count`` and ``totals`` (the values of ``calculate_totals_and_carryover`` as floats).
        """
        root = Path(session_dir).resolve()
        meta_path = root / META_FILE
        journal_path = root / JOURNAL_FILE

        meta_data = {}
        journal_data = []

        if meta_path.exists():
            try:
                with open(meta_path, encoding="utf-8") as f:
                    meta_data = json.load(f)
            except Exception as err:
                logger.warning(f"Cannot read {META_FILE}: {err}")

        if journal_path.exists():
            try:
                with open(journal_path, encoding="utf-8") as f:
                    journal_data = json.load(f)
            except Exception as err:
                logger.warning(f"Cannot read {JOURNAL_FILE}: {err}")

        initial_bank = _to_money(meta_data.get("initial_bank_balance"))
        initial_cash = _to_money(meta_data.get("initial_cash_balance"))
        totals = cls.calculate_totals_and_carryover(journal_data, initial_bank, initial_cash)

        return {
            "year": int(meta_data.get("year", 2026)),
            "org_name": str(meta_data.get("org_name", "Votre ASBL")),
            "cbe_number": str(meta_data.get("cbe_number", "")),
            "iban": str(meta_data.get("iban", "")),
            "frozen": bool(meta_data.get("frozen", False)),
            "entry_count": len(journal_data),
            "totals": {key: float(value) for key, value in totals.items()},
        }

    @classmethod
    def _set_frozen(cls, session_dir: str | Path, frozen: bool) -> bool:
        """Write the ``frozen`` flag into ``meta.json``; return False when the file is missing or unwritable."""
        meta_path = Path(session_dir).resolve() / META_FILE
        if not meta_path.exists():
            return False

        try:
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
            meta["frozen"] = frozen
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
            logger.info(f"Fiscal year {meta.get('year', '')} {'frozen' if frozen else 'unfrozen'}.")
            return True
        except Exception as err:
            logger.error(f"Cannot {'freeze' if frozen else 'unfreeze'} the fiscal year: {err}")
            return False

    @classmethod
    def freeze_fiscal_year(cls, session_dir: str | Path) -> bool:
        """Freeze (close) the fiscal year by setting ``frozen`` in ``meta.json``. Return True on success."""
        return cls._set_frozen(session_dir, True)

    @classmethod
    def unfreeze_fiscal_year(cls, session_dir: str | Path) -> bool:
        """Reopen a frozen fiscal year for exceptional corrections. Return True on success."""
        return cls._set_frozen(session_dir, False)
