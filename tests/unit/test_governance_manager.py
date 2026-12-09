"""
Tests unitaires pour GovernanceManager (Quorum, PV PDF, Publication Moniteur et UBO)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, tempfile, os
from pathlib import Path
from core.managers.governance import GovernanceManager
from core.models.gouvernance import AssembleeGenerale, ResolutionAG
from core.managers.session import SessionManager

class TestGovernanceManager(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_gov_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_member_stats_calculation(self):
        members = [
            {"nom": "Alice", "qualite": "Membre Effectif"},
            {"nom": "Bob", "qualite": "Administrateur et Membre Effectif"},
            {"nom": "Charlie", "qualite": "Membre Adhérent"}
        ]
        stats = GovernanceManager.calculate_member_stats(members)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["effectifs"], 2)
        self.assertEqual(stats["adherents"], 1)

    def test_quorum_verification(self):
        # Test AGO (50% requis)
        res_ago = GovernanceManager.verify_quorum("AGO", total_effectifs=10, presents=4, representes=2)
        self.assertTrue(res_ago["valid"])
        self.assertEqual(res_ago["percentage"], 60.0)

        res_ago_fail = GovernanceManager.verify_quorum("AGO", total_effectifs=10, presents=3, representes=1)
        self.assertFalse(res_ago_fail["valid"])

        # Test AGE (66.67% requis)
        res_age = GovernanceManager.verify_quorum("AGE", total_effectifs=10, presents=5, representes=2)
        self.assertTrue(res_age["valid"])

        res_age_fail = GovernanceManager.verify_quorum("AGE", total_effectifs=10, presents=4, representes=1)
        self.assertFalse(res_age_fail["valid"])

    def test_publication_requirements_detection(self):
        res1 = ResolutionAG(titre="Nomination administrateur", description="Election de Jean Dupont comme trésorier.")
        pub1 = GovernanceManager.check_publication_requirements("AGO", [res1])
        self.assertTrue(pub1["moniteur_required"])
        self.assertTrue(pub1["ubo_required"])
        self.assertIn("Formulaire II", pub1["formulaire"])

        pub2 = GovernanceManager.check_publication_requirements("AGE", [])
        self.assertTrue(pub2["moniteur_required"])
        self.assertIn("Formulaire I", pub2["formulaire"])

    def test_generate_pv_pdf(self):
        ag = AssembleeGenerale(type_ag="AGO", date_reunion="2026-06-15", membres_presents=5, membres_representes=2)
        resolutions = [
            ResolutionAG(titre="Approbation des comptes", description="Les comptes 2025 sont approuvés à l'unanimité.")
        ]
        asbl_info = {"nom": "Test ASBL", "bce": "0123.456.789"}

        pdf_path = GovernanceManager.generate_pv_pdf(ag, resolutions, asbl_info)
        self.assertTrue(os.path.exists(pdf_path))
        self.assertTrue(os.path.getsize(pdf_path) > 0)

    def test_load_and_save_governance_acts(self):
        acts = [{"nature": "AG Ordinaire", "date": "2026-06-15", "statut": "Signé"}]
        saved = GovernanceManager.save_governance_acts(acts)
        self.assertTrue(saved)

        loaded = GovernanceManager.load_governance_acts()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["nature"], "AG Ordinaire")

if __name__ == '__main__':
    unittest.main()
