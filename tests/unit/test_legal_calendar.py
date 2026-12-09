"""
Tests unitaires pour LegalCalendarManager (Gestion des échéances et formalités légales belges)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, tempfile, os
from pathlib import Path
from core.managers.legal_calendar import LegalCalendarManager
from core.models.echeance import EcheanceLegale
from core.storage.session import SessionManager


class TestLegalCalendarManager(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_legal_cal_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_default_deadlines_loading(self):
        deadlines = LegalCalendarManager.load_echeances(2026)
        self.assertGreaterEqual(len(deadlines), 5)
        titles = [d.titre for d in deadlines]
        self.assertIn("AG Ordinaire d'Approbation des Comptes", titles)
        self.assertIn("Confirmation Annuelle Registre UBO", titles)

    def test_add_and_toggle_echeance(self):
        echeances = LegalCalendarManager.add_echeance("Frais de publication Moniteur", "15 Mai", "Moniteur Belge", 2026)
        titles = [e.titre for e in echeances]
        self.assertIn("Frais de publication Moniteur", titles)

        # Toggle status of newly added item
        idx = len(echeances) - 1
        updated = LegalCalendarManager.toggle_echeance_status(idx, 2026)
        self.assertIn("Effectuée", updated[idx].statut)

    def test_overdue_and_summary(self):
        summary = LegalCalendarManager.get_summary(2026)
        self.assertIn("total_count", summary)
        self.assertIn("next_title", summary)
        self.assertGreater(summary["total_count"], 0)


if __name__ == '__main__':
    unittest.main()
