"""
Unit tests for LegalCalendarManager (Belgian legal deadlines and formalities)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import tempfile
import unittest

from core.managers.legal_calendar import LegalCalendarManager
from core.managers.session import SessionManager


class TestLegalCalendarManager(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_legal_cal_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_default_deadlines_loading(self):
        deadlines = LegalCalendarManager.load_deadlines(2026)
        self.assertGreaterEqual(len(deadlines), 5)
        titles = [d.title for d in deadlines]
        self.assertIn("AG Ordinaire d'Approbation des Comptes", titles)
        self.assertIn("Confirmation Annuelle Registre UBO", titles)

    def test_add_and_toggle_deadline(self):
        deadlines = LegalCalendarManager.add_deadline("Frais de publication Moniteur", "15 Mai", "Moniteur Belge", 2026)
        titles = [d.title for d in deadlines]
        self.assertIn("Frais de publication Moniteur", titles)

        # Toggle status of newly added item
        idx = len(deadlines) - 1
        updated = LegalCalendarManager.toggle_deadline_status(idx, 2026)
        self.assertIn("Effectuée", updated[idx].status)

    def test_overdue_and_summary(self):
        summary = LegalCalendarManager.get_summary(2026)
        self.assertIn("total_count", summary)
        self.assertIn("next_title", summary)
        self.assertGreater(summary["total_count"], 0)


if __name__ == "__main__":
    unittest.main()
