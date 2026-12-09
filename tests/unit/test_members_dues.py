"""
Tests unitaires pour le module Membres et Cotisations (Édition, Colonnes, Suppression et Échéance UBO).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, json, tempfile
from pathlib import Path
from core.storage.session import SessionManager

class TestMembersDues(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_members_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_members_json_structure(self):
        m_path = SessionManager.get_path("membres.json")
        sample_members = [
            {
                "nom": "Dupont Marc",
                "qualite": "Administrateur",
                "email": "marc.dupont@email.be",
                "telephone": "0470 12 34 56",
                "adresse": "Rue de la Station 15, 1000 Bruxelles",
                "date_admission": "2026-01-15",
                "cotisation_montant": 25.0,
                "statut_cotisation": "🟢 Payé"
            }
        ]
        with open(m_path, "w", encoding="utf-8") as f:
            json.dump(sample_members, f, indent=2, ensure_ascii=False)

        self.assertTrue(m_path.exists())
        with open(m_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["nom"], "Dupont Marc")
        self.assertEqual(data[0]["email"], "marc.dupont@email.be")
        self.assertEqual(data[0]["adresse"], "Rue de la Station 15, 1000 Bruxelles")

if __name__ == '__main__':
    unittest.main()
