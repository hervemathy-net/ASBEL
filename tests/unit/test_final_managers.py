"""
Unit tests for CounterManager, MemberManager and SearchFilterManager
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from decimal import Decimal

from core.managers.counter import CounterManager
from core.managers.member import MemberManager
from core.managers.session import SessionManager
from core.models.counter import CounterSession
from core.models.fixed_asset import FixedAsset
from core.models.journal_entry import JournalEntry
from core.models.member import Member
from ui.managers.filter import SearchFilterManager


class TestFinalManagers(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_final_mgrs_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_property_setters_no_error(self):
        """Check that no object raises an AttributeError ('object has no setter') when a property is assigned."""
        entry = JournalEntry()
        entry.is_income = False  # derived value: ignored
        entry.net_amount = Decimal("100.00")
        self.assertEqual(entry.income, Decimal("100.00"))
        self.assertEqual(entry.expense, Decimal("0.00"))
        self.assertTrue(entry.is_income)

        entry.net_amount = Decimal("-40.00")
        self.assertEqual(entry.income, Decimal("0.00"))
        self.assertEqual(entry.expense, Decimal("40.00"))

        session = CounterSession(initial_float=Decimal("100.00"), cash_receipts=Decimal("150.00"), qr_receipts=Decimal("50.00"))
        session.total_receipts = Decimal("999.00")  # derived values: ignored
        session.expected_cash = Decimal("999.00")
        session.cash_variance = Decimal("999.00")
        self.assertEqual(session.total_receipts, Decimal("200.00"))
        self.assertEqual(session.expected_cash, Decimal("250.00"))
        self.assertEqual(session.cash_variance, Decimal("-250.00"))

        asset = FixedAsset("Projecteur", acquisition_value=Decimal("500.00"), depreciation_years=5)
        asset.annual_depreciation = Decimal("999.00")  # derived value: ignored
        self.assertEqual(asset.annual_depreciation, Decimal("100.00"))

    def test_counter_manager_session_and_tickets(self):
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

    def test_member_manager_crud_and_pdf(self):
        # Add members
        m1 = Member(name="Dubois Jean", member_type="Membre Effectif", email="jean@example.com", dues_amount=Decimal("30.00"), dues_status="Payé")
        m2 = Member(name="Laurent Sophie", member_type="Administrateur", email="sophie@example.com", dues_amount=Decimal("50.00"), dues_status="En attente")

        MemberManager.add_member(m1)
        MemberManager.add_member(m2)

        loaded = MemberManager.load_members()
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].name, "Dubois Jean")

        # Calculate stats
        stats = MemberManager.calculate_stats()
        self.assertEqual(stats["total_membres"], 2)
        self.assertEqual(stats["total_cotisations_encaissees"], Decimal("30.00"))
        self.assertEqual(stats["total_cotisations_en_attente"], Decimal("50.00"))

        # Generate Register PDF
        reg_pdf = SessionManager.get_path("registre_membres.pdf")
        res_p1 = MemberManager.generate_official_register_pdf(str(reg_pdf))
        self.assertTrue(os.path.exists(res_p1))

        # Generate Dues Call PDF
        dues_pdf = SessionManager.get_path("appel_cotisation.pdf")
        res_p2 = MemberManager.generate_dues_call_pdf(m1, str(dues_pdf))
        self.assertTrue(os.path.exists(res_p2))

    def test_search_filter_manager(self):
        dataset = [
            {"date": "2026-01-15", "tiers": "Proximus", "motif": "Abonnement internet", "compte": "Banque", "recette": 0.0, "depense": 45.00},
            {"date": "2026-02-10", "tiers": "Delhaize", "motif": "Achats fournitures", "compte": "Caisse", "recette": 0.0, "depense": 12.50},
            {"date": "2026-03-01", "tiers": "Dupont Marc", "motif": "Cotisation membre", "compte": "Banque", "recette": 30.00, "depense": 0.0},
        ]

        # Keyword filter
        res1 = SearchFilterManager.filter_dataset(dataset, keyword="delhaize")
        self.assertEqual(len(res1), 1)
        self.assertEqual(res1[0]["tiers"], "Delhaize")

        # Account filter
        res2 = SearchFilterManager.filter_dataset(dataset, filters={"compte": "Caisse"})
        self.assertEqual(len(res2), 1)
        self.assertEqual(res2[0]["compte"], "Caisse")

        # Date range filter
        res3 = SearchFilterManager.filter_dataset(dataset, filters={"date_min": "2026-02-01", "date_max": "2026-03-31"})
        self.assertEqual(len(res3), 2)


if __name__ == "__main__":
    unittest.main()
