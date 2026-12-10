"""
Unit tests for CampaignManager (statistics and reconciliation of the VCS payments)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal

from core.managers.campaign import CampaignManager


class TestCampaignManager(unittest.TestCase):
    def setUp(self):
        self.orders = [
            {"ref": "CMD-014", "structured_reference": "+++202/6001/00014+++", "amount": 25.0, "status": "En attente"},
            {"ref": "CMD-025", "structured_reference": "+++202/6001/00025+++", "amount": 50.0, "status": "Payé"},
        ]

    def test_campaign_stats(self):
        stats = CampaignManager.calculate_campaign_stats(self.orders)
        self.assertEqual(stats["order_count"], 2)
        self.assertEqual(stats["total_amount"], Decimal("75.00"))
        self.assertEqual(stats["paid_amount"], Decimal("50.00"))
        self.assertEqual(stats["pending_amount"], Decimal("25.00"))
        self.assertEqual(stats["paid_count"], 1)
        self.assertEqual(stats["pending_count"], 1)

    def test_reconcile_vcs_payments(self):
        journal = [{"date": "2026-03-01", "income": 25.0, "expense": 0.0, "reason": "Paiement +++202/6001/00014+++"}]
        reconciled, count = CampaignManager.reconcile_vcs_payments(self.orders, journal)
        self.assertEqual(count, 1)
        self.assertEqual(reconciled[0]["status"], "Payé")
        # The input orders are not modified
        self.assertEqual(self.orders[0]["status"], "En attente")


if __name__ == "__main__":
    unittest.main()
