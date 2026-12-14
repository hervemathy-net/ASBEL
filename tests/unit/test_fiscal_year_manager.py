"""
Unit tests for FiscalYearManager
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal

from core.managers.fiscal_year import FiscalYearManager
from core.models.journal_entry import ACCOUNT_BANK, ACCOUNT_CASH


class TestFiscalYearManager(unittest.TestCase):
    def test_totals_and_carryover(self):
        journal_data = [
            {"date": "2026-01-15", "income": 100.0, "expense": 0.0, "account": ACCOUNT_BANK},
            {"date": "2026-02-10", "income": 0.0, "expense": 30.0, "account": ACCOUNT_CASH},
        ]
        res = FiscalYearManager.calculate_totals_and_carryover(journal_data, initial_bank=Decimal("1000.00"), initial_cash=Decimal("50.00"))
        self.assertEqual(res["total_income"], Decimal("100.00"))
        self.assertEqual(res["total_expense"], Decimal("30.00"))
        self.assertEqual(res["net_result"], Decimal("70.00"))
        self.assertEqual(res["final_bank"], Decimal("1100.00"))
        self.assertEqual(res["final_cash"], Decimal("20.00"))
        self.assertEqual(res["total_treasury"], Decimal("1120.00"))


if __name__ == "__main__":
    unittest.main()
