"""
Unit tests for CampaignManager (statistics of the orders)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal

from core.managers.campaign import CampaignManager


class TestCampaignManager(unittest.TestCase):
    def setUp(self):
        self.orders = [
            {"structured_reference": "+++202/6001/00014+++", "amount": 25.0, "status": "pending"},
            {"structured_reference": "+++202/6001/00025+++", "amount": 50.0, "status": "paid"},
        ]

    def test_campaign_stats(self):
        stats = CampaignManager.calculate_campaign_stats(self.orders)
        self.assertEqual(stats["order_count"], 2)
        self.assertEqual(stats["total_amount"], Decimal("75.00"))
        self.assertEqual(stats["paid_amount"], Decimal("50.00"))
        self.assertEqual(stats["pending_amount"], Decimal("25.00"))
        self.assertEqual(stats["paid_count"], 1)
        self.assertEqual(stats["pending_count"], 1)


    def test_all_paid_codes_count_as_paid(self):
        orders = [
            {"amount": 10.0, "status": "paid"},
            {"amount": 20.0, "status": "delivered_paid"},
            {"amount": 30.0, "status": "paid_transfer"},
            {"amount": 40.0, "status": "delivered"},
        ]
        stats = CampaignManager.calculate_campaign_stats(orders)
        self.assertEqual(stats["paid_count"], 3)
        self.assertEqual(stats["paid_amount"], Decimal("60.00"))
        self.assertEqual(stats["pending_amount"], Decimal("40.00"))


if __name__ == "__main__":
    unittest.main()
