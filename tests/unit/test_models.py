"""
Tests unitaires pour les modèles typés (core/models/) et PCMNManager
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal

from core.managers.pcmn import PCMNManager
from core.models import JournalEntry, LegalDeadline, Member
from core.models.deadline import DEADLINE_TODO


class TestModels(unittest.TestCase):
    def test_journal_entry_decimal(self):
        entry = JournalEntry(counterparty="Proximus", reason="Abonnement internet", expense=Decimal("54.30"))
        self.assertIsInstance(entry.expense, Decimal)
        self.assertEqual(entry.expense, Decimal("54.30"))
        self.assertFalse(entry.is_income)
        self.assertEqual(entry.net_amount, Decimal("-54.30"))

        d = entry.to_dict()
        self.assertEqual(d["expense"], 54.30)

        entry2 = JournalEntry.from_dict(d)
        self.assertIsInstance(entry2.expense, Decimal)
        self.assertEqual(entry2.expense, Decimal("54.30"))

    def test_journal_entry_net_amount_setter(self):
        entry = JournalEntry()
        entry.net_amount = Decimal("100.00")
        self.assertTrue(entry.is_income)
        self.assertEqual(entry.income, Decimal("100.00"))
        self.assertEqual(entry.expense, Decimal("0.00"))

        entry.net_amount = Decimal("-25.50")
        self.assertFalse(entry.is_income)
        self.assertEqual(entry.income, Decimal("0.00"))
        self.assertEqual(entry.expense, Decimal("25.50"))

    def test_member_decimal(self):
        m = Member(name="Dupont Marc", dues_amount=Decimal("30.00"))
        self.assertIsInstance(m.dues_amount, Decimal)
        self.assertEqual(m.dues_amount, Decimal("30.00"))

    def test_member_default_role(self):
        self.assertEqual(Member(name="Dupont Marc").member_type, "effective")
        self.assertEqual(Member.from_dict({"name": "Dupont Marc"}).member_type, "effective")

    def test_member_default_dues_status(self):
        self.assertEqual(Member(name="Dupont Marc").dues_status, "paid")
        self.assertEqual(Member.from_dict({"name": "Dupont Marc"}).dues_status, "paid")

    def test_member_round_trip(self):
        m = Member(name="Dupont Marc", dues_amount=Decimal("30.00"), dues_status="pending")
        d = m.to_dict()
        self.assertEqual(d["dues_amount"], 30.0)

        m2 = Member.from_dict(d)
        self.assertEqual(m2.name, "Dupont Marc")
        self.assertEqual(m2.dues_amount, Decimal("30.00"))
        self.assertEqual(m2.dues_status, "pending")

    def test_legal_deadline_round_trip(self):
        deadline = LegalDeadline(due_date="03-31", title="Dépôt des comptes", recipient="BNB")
        self.assertEqual(deadline.status, DEADLINE_TODO)

        deadline2 = LegalDeadline.from_dict(deadline.to_dict())
        self.assertEqual(deadline2.due_date, "03-31")
        self.assertEqual(deadline2.status, DEADLINE_TODO)
        self.assertEqual(deadline2.title, "Dépôt des comptes")
        self.assertEqual(deadline2.recipient, "BNB")

    def test_pcmn_manager_detection(self):
        c1 = PCMNManager.detect_pcmn_code("Cotisation membre effectif", is_income=True)
        self.assertEqual(c1, "700000")

        c2 = PCMNManager.detect_pcmn_code("Frais de compte bancaire", is_income=False)
        self.assertEqual(c2, "650000")


if __name__ == "__main__":
    unittest.main()
"""
Unit tests for the data models: derived properties and safe setters
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal

from core.models.counter import CounterSession
from core.models.fixed_asset import FixedAsset
from core.models.journal_entry import JournalEntry


class TestModelSetters(unittest.TestCase):
    def test_journal_entry_net_amount(self):
        """Check that no AttributeError ('object has no setter') is raised when a property is assigned."""
        entry = JournalEntry()
        entry.is_income = False  # derived value: ignored
        entry.net_amount = Decimal("100.00")
        self.assertEqual(entry.income, Decimal("100.00"))
        self.assertEqual(entry.expense, Decimal("0.00"))
        self.assertTrue(entry.is_income)

        entry.net_amount = Decimal("-40.00")
        self.assertEqual(entry.income, Decimal("0.00"))
        self.assertEqual(entry.expense, Decimal("40.00"))

    def test_counter_session_derived_values(self):
        session = CounterSession(initial_float=Decimal("100.00"), cash_receipts=Decimal("150.00"), qr_receipts=Decimal("50.00"))
        session.total_receipts = Decimal("999.00")  # derived values: ignored
        session.expected_cash = Decimal("999.00")
        session.cash_variance = Decimal("999.00")
        self.assertEqual(session.total_receipts, Decimal("200.00"))
        self.assertEqual(session.expected_cash, Decimal("250.00"))
        self.assertEqual(session.cash_variance, Decimal("-250.00"))

    def test_fixed_asset_annual_depreciation(self):
        asset = FixedAsset("Projecteur", acquisition_value=Decimal("500.00"), depreciation_years=5)
        asset.annual_depreciation = Decimal("999.00")  # derived value: ignored
        self.assertEqual(asset.annual_depreciation, Decimal("100.00"))


if __name__ == "__main__":
    unittest.main()
