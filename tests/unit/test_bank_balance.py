"""
Unit tests for the bank balance computed from the journal and the balance gap mark
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal

from core.managers.fiscal_year import FiscalYearManager
from core.utils.formatters import has_balance_gap

JOURNAL = [
    {"date": "2026-01-05", "income": 100.0, "expense": 0.0, "account": "bank"},
    {"date": "2026-01-10", "income": 0.0, "expense": 30.0, "account": "bank"},
    {"date": "2026-01-10", "income": 50.0, "expense": 0.0, "account": "cash"},
    {"date": "2026-02-01", "income": 20.0, "expense": 0.0, "account": "bank"},
]


def test_bank_balance_ignores_cash_and_later_entries():
    assert FiscalYearManager.get_bank_balance(JOURNAL, Decimal("1000.00"), "2026-01-10") == Decimal("1070.00")


def test_bank_balance_before_first_entry_is_the_opening_balance():
    assert FiscalYearManager.get_bank_balance(JOURNAL, Decimal("1000.00"), "2026-01-01") == Decimal("1000.00")


def test_bank_balance_includes_every_entry_of_the_last_day():
    assert FiscalYearManager.get_bank_balance(JOURNAL, Decimal("0.00"), "2026-02-01") == Decimal("90.00")


def test_has_balance_gap():
    assert has_balance_gap({"balance_gap": -50.0})
    assert not has_balance_gap({"balance_gap": 0.0})
    assert not has_balance_gap({})
