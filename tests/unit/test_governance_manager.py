"""
Unit tests for GovernanceManager (quorum, minutes PDF, Official Gazette publication and UBO)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest

from core.managers.governance import GovernanceManager
from core.managers.session import SessionManager
from core.models.governance import AssemblyResolution, GeneralAssembly


class TestGovernanceManager(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_gov_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_member_stats_calculation(self):
        members = [
            {"name": "Alice", "member_type": "effective"},
            {"name": "Bob", "member_type": "director"},
            {"name": "Charlie", "member_type": "associate"},
        ]
        stats = GovernanceManager.calculate_member_stats(members)
        self.assertEqual(stats["total"], 3)
        self.assertEqual(stats["effective"], 2)
        self.assertEqual(stats["associates"], 1)
        self.assertEqual(stats["directors"], 1)

    def test_quorum_verification(self):
        # Ordinary general assembly (50% required)
        res_ago = GovernanceManager.verify_quorum("AGO", total_effective=10, present=4, represented=2)
        self.assertTrue(res_ago["valid"])
        self.assertEqual(res_ago["percentage"], 60.0)

        res_ago_fail = GovernanceManager.verify_quorum("AGO", total_effective=10, present=3, represented=1)
        self.assertFalse(res_ago_fail["valid"])

        # Extraordinary general assembly (66.67% required)
        res_age = GovernanceManager.verify_quorum("AGE", total_effective=10, present=5, represented=2)
        self.assertTrue(res_age["valid"])

        res_age_fail = GovernanceManager.verify_quorum("AGE", total_effective=10, present=4, represented=1)
        self.assertFalse(res_age_fail["valid"])

    def test_publication_requirements_detection(self):
        res1 = AssemblyResolution(title="Nomination administrateur", description="Election de Jean Dupont comme trésorier.")
        pub1 = GovernanceManager.check_publication_requirements("AGO", [res1])
        self.assertTrue(pub1["gazette_required"])
        self.assertTrue(pub1["ubo_required"])
        self.assertIn("Formulaire II", pub1["form"])

        pub2 = GovernanceManager.check_publication_requirements("AGE", [])
        self.assertTrue(pub2["gazette_required"])
        self.assertIn("Formulaire I", pub2["form"])

    def test_generate_pv_pdf(self):
        assembly = GeneralAssembly(assembly_type="AGO", meeting_date="2026-06-15", members_present=5, members_represented=2)
        resolutions = [AssemblyResolution(title="Approbation des comptes", description="Les comptes 2025 sont approuvés à l'unanimité.")]
        org_info = {"name": "Test ASBL", "cbe_number": "0123.456.789"}

        pdf_path = GovernanceManager.generate_pv_pdf(assembly, resolutions, org_info)
        self.assertTrue(os.path.exists(pdf_path))
        self.assertTrue(os.path.getsize(pdf_path) > 0)

    def test_load_and_save_governance_acts(self):
        acts = [{"kind": "ago", "date": "2026-06-15", "status": "signed"}]
        saved = GovernanceManager.save_governance_acts(acts)
        self.assertTrue(saved)

        loaded = GovernanceManager.load_governance_acts()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["kind"], "ago")
        self.assertEqual(loaded[0]["status"], "signed")


if __name__ == "__main__":
    unittest.main()
