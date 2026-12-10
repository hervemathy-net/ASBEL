"""
Unit tests for CounterManager (counter session, tickets and closing)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import tempfile
import unittest
from decimal import Decimal

from core.managers.counter import CounterManager
from core.managers.session import SessionManager


class TestCounterManager(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_counter_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_session_and_tickets(self):
        # Open session
        cfg = CounterManager.open_session("Fête Annuelle", formula="tickets", initial_float=Decimal("150.00"))
        self.assertEqual(cfg["event_name"], "Fête Annuelle")
        self.assertEqual(cfg["status"], "open")

        # Add tickets
        t1 = CounterManager.add_ticket("Buvette 2 bières", Decimal("6.00"), payment_mode="Cash", ticket_count=2)
        t2 = CounterManager.add_ticket("Repas traiteur", Decimal("25.00"), payment_mode="QR Code SEPA", ticket_count=1)

        self.assertEqual(t1.total, Decimal("6.00"))
        self.assertEqual(t2.total, Decimal("25.00"))

        # Calculate totals
        totals = CounterManager.calculate_totals()
        self.assertEqual(totals["cash_total"], Decimal("6.00"))
        self.assertEqual(totals["qr_total"], Decimal("25.00"))
        self.assertEqual(totals["grand_total"], Decimal("31.00"))
        self.assertEqual(totals["theoretical_cash_balance"], Decimal("156.00"))

        # Close session
        close_res = CounterManager.close_session(counted_cash=Decimal("156.00"))
        self.assertEqual(close_res["variance"], Decimal("0.00"))
        self.assertEqual(close_res["journal_entry"].income, Decimal("6.00"))
        self.assertEqual(close_res["journal_entry"].account, "Caisse")


if __name__ == "__main__":
    unittest.main()
