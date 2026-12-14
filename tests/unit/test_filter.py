"""
Unit tests for SearchFilterManager (keyword, targeted and date range filters)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.models.journal_entry import ACCOUNT_BANK, ACCOUNT_CASH
from ui.managers.filter import SearchFilterManager


class TestSearchFilterManager(unittest.TestCase):
    def setUp(self):
        self.dataset = [
            {"date": "2026-01-15", "counterparty": "Proximus", "reason": "Abonnement internet", "account": ACCOUNT_BANK, "income": 0.0, "expense": 45.00},
            {"date": "2026-02-10", "counterparty": "Delhaize", "reason": "Achats fournitures", "account": ACCOUNT_CASH, "income": 0.0, "expense": 12.50},
            {"date": "2026-03-01", "counterparty": "Dupont Marc", "reason": "Cotisation membre", "account": ACCOUNT_BANK, "income": 30.00, "expense": 0.0},
        ]

    def test_keyword_filter(self):
        result = SearchFilterManager.filter_dataset(self.dataset, keyword="delhaize")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["counterparty"], "Delhaize")

    def test_account_filter(self):
        result = SearchFilterManager.filter_dataset(self.dataset, filters={"account": ACCOUNT_CASH})
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["account"], ACCOUNT_CASH)

    def test_date_range_filter(self):
        result = SearchFilterManager.filter_dataset(self.dataset, filters={"date_min": "2026-02-01", "date_max": "2026-03-31"})
        self.assertEqual(len(result), 2)

    def test_amount_filter(self):
        result = SearchFilterManager.filter_dataset(self.dataset, filters={"min_amount": 40})
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["counterparty"], "Proximus")


if __name__ == "__main__":
    unittest.main()
