"""
Unit tests for the "frozen fiscal year" warning and the category classification of documents.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import unittest
from unittest.mock import patch

from core.managers.session import SessionManager
from ui.dialogs.fiscal_year_wizard import require_fiscal_year


class DummyWindow:
    """Minimal stand-in for MainWindow exposing the attributes read by ``require_fiscal_year``."""

    def __init__(self, container_path="fiscal_year.asbel", fiscal_year_frozen=False):
        self.container_path = container_path
        self.fiscal_year_frozen = fiscal_year_frozen


class DummyWidget:
    """Minimal stand-in for a widget whose ``window()`` returns the main window."""

    def __init__(self, win):
        self._win = win

    def window(self):
        return self._win


class TestFrozenAndDocCategories(unittest.TestCase):
    def test_require_fiscal_year_frozen_warning(self):
        with patch("ui.dialogs.fiscal_year_wizard.show_message") as mock_msg:
            # 1. Unfrozen fiscal year -> True for a write action
            win_unfrozen = DummyWindow(container_path="ex.asbel", fiscal_year_frozen=False)
            w_unfrozen = DummyWidget(win_unfrozen)
            self.assertTrue(require_fiscal_year(w_unfrozen, "Action Test", allow_frozen=False))

            # 2. Frozen fiscal year -> False for a write action, with a warning message
            win_frozen = DummyWindow(container_path="ex.asbel", fiscal_year_frozen=True)
            w_frozen = DummyWidget(win_frozen)
            self.assertFalse(require_fiscal_year(w_frozen, "Action Test", allow_frozen=False))
            self.assertTrue(mock_msg.called)

            # 3. Frozen fiscal year -> True for a read-only action (allow_frozen=True)
            self.assertTrue(require_fiscal_year(w_frozen, "Action Lecture", allow_frozen=True))

    def test_document_categories_metadata(self):
        s_dir = SessionManager.get_session_dir()
        meta_p = s_dir / "documents_meta.json"

        sample_meta = {
            "categories": ["📎 Pièces Justificatives", "🏛️ Statuts et Moniteur", "📁 Documents Divers"],
            "files": {"facture_001.pdf": {"category": "📎 Pièces Justificatives", "date": "2026-03-01", "note": "Facture traiteur"}},
        }
        with open(meta_p, "w", encoding="utf-8") as f:
            json.dump(sample_meta, f, indent=2, ensure_ascii=False)

        self.assertTrue(meta_p.exists())
        with open(meta_p, encoding="utf-8") as f:
            read_back = json.load(f)

        self.assertEqual(len(read_back["categories"]), 3)
        self.assertEqual(read_back["files"]["facture_001.pdf"]["category"], "📎 Pièces Justificatives")


if __name__ == "__main__":
    unittest.main()
