"""
Tests unitaires pour l'avertissement 'Exercice Gelé' et le classement par catégories des documents.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import unittest
from unittest.mock import patch

from core.storage.session import SessionManager
from ui.dialogs.exercise_wizard import check_exercise_or_prompt


class DummyWindow:
    def __init__(self, active_asbel="exercice.asbel", exercice_gele=False):
        self.active_asbel_file = active_asbel
        self.exercice_gele = exercice_gele

class DummyWidget:
    def __init__(self, win):
        self._win = win
    def window(self):
        return self._win

class TestFrozenAndDocCategories(unittest.TestCase):

    def test_check_exercise_frozen_warning(self):
        with patch('ui.dialogs.exercise_wizard.afficher_message_asbel') as mock_msg:
            # 1. Unfrozen exercise -> True for write action
            win_unfrozen = DummyWindow(active_asbel="ex.asbel", exercice_gele=False)
            w_unfrozen = DummyWidget(win_unfrozen)
            self.assertTrue(check_exercise_or_prompt(w_unfrozen, "Action Test", allow_frozen=False))

            # 2. Frozen exercise -> False for write action
            win_frozen = DummyWindow(active_asbel="ex.asbel", exercice_gele=True)
            w_frozen = DummyWidget(win_frozen)
            self.assertFalse(check_exercise_or_prompt(w_frozen, "Action Test", allow_frozen=False))
            self.assertTrue(mock_msg.called)

            # 3. Frozen exercise -> True for read-only action (allow_frozen=True)
            self.assertTrue(check_exercise_or_prompt(w_frozen, "Action Lecture", allow_frozen=True))

    def test_document_categories_metadata(self):
        s_dir = SessionManager.get_session_dir()
        meta_p = s_dir / "documents_meta.json"
        
        sample_meta = {
            "categories": ["📎 Pièces Justificatives", "🏛️ Statuts et Moniteur", "📁 Documents Divers"],
            "files": {
                "facture_001.pdf": {
                    "category": "📎 Pièces Justificatives",
                    "date": "2026-03-01",
                    "note": "Facture traiteur"
                }
            }
        }
        with open(meta_p, "w", encoding="utf-8") as f:
            json.dump(sample_meta, f, indent=2, ensure_ascii=False)

        self.assertTrue(meta_p.exists())
        with open(meta_p, "r", encoding="utf-8") as f:
            read_back = json.load(f)

        self.assertEqual(len(read_back["categories"]), 3)
        self.assertEqual(read_back["files"]["facture_001.pdf"]["category"], "📎 Pièces Justificatives")

if __name__ == '__main__':
    unittest.main()
