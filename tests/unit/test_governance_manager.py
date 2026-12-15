"""
Unit tests for GovernanceManager (quorum, minutes PDF, Official Gazette publication and UBO)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest

from core.managers.governance import GovernanceManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.governance import (
    MAJORITY_SIMPLE,
    MAJORITY_TWO_THIRDS,
    MAJORITY_UNANIMITY,
    REGISTRY_FILED,
    REGISTRY_NOT_REQUIRED,
    REGISTRY_TO_FILE,
    RESOLUTION_APPROVED,
    RESOLUTION_POSTPONED,
    RESOLUTION_REJECTED,
    AssemblyResolution,
    GeneralAssembly,
)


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
        self.assertIn(I18nManager.tr("gov_form_directors"), pub1["form"])

        pub2 = GovernanceManager.check_publication_requirements("AGE", [])
        self.assertTrue(pub2["gazette_required"])
        self.assertIn("JustAct", pub2["form"])

    def test_publication_keywords_directors_in_other_languages(self):
        # Only the flags are checked, so the test does not depend on the active language.
        cases = {
            "nl": ("Benoeming", "Verkiezing van een nieuwe bestuurder."),
            "de": ("Ernennung", "Wahl eines neuen Verwalters."),
            "en": ("Appointment", "Election of a new director."),
        }
        for lang, (title, description) in cases.items():
            with self.subTest(lang=lang):
                resolution = AssemblyResolution(title=title, description=description)
                result = GovernanceManager.check_publication_requirements("AGO", [resolution])
                self.assertTrue(result["gazette_required"])
                self.assertTrue(result["ubo_required"])

    def test_publication_keywords_registered_office_in_other_languages(self):
        cases = {
            "nl": ("Wijziging", "Verplaatsing van de zetel naar een nieuw adres."),
            "de": ("Änderung", "Verlegung des Sitzes an eine neue Adresse."),
            "en": ("Change", "Transfer of the registered office to a new address."),
        }
        for lang, (title, description) in cases.items():
            with self.subTest(lang=lang):
                resolution = AssemblyResolution(title=title, description=description)
                result = GovernanceManager.check_publication_requirements("AGO", [resolution])
                self.assertTrue(result["gazette_required"])
                self.assertFalse(result["ubo_required"])

    def test_publication_keywords_ignore_partial_words(self):
        # "Besitz" contains "sitz" and "dashboard" contains "board": neither is a keyword on its own.
        cases = {
            "Besitz": ("Besitz", "Verwaltung des Besitz der Vereinigung."),
            "dashboard": ("Dashboard", "Neues dashboard für die Mitglieder."),
        }
        for label, (title, description) in cases.items():
            with self.subTest(word=label):
                resolution = AssemblyResolution(title=title, description=description)
                result = GovernanceManager.check_publication_requirements("AGO", [resolution])
                self.assertFalse(result["gazette_required"])
                self.assertFalse(result["ubo_required"])

    def test_generate_pv_pdf(self):
        assembly = GeneralAssembly(assembly_type="AGO", meeting_date="2026-06-15", members_present=5, members_represented=2)
        resolutions = [AssemblyResolution(title="Approbation des comptes", description="Les comptes 2025 sont approuvés à l'unanimité.")]
        org_info = {"name": "Test ASBL", "cbe_number": "0123.456.789"}

        pdf_path = GovernanceManager.generate_pv_pdf(assembly, resolutions, org_info)
        self.assertTrue(os.path.exists(pdf_path))
        self.assertTrue(os.path.getsize(pdf_path) > 0)

    def test_status_codes_defaults_and_round_trip(self):
        self.assertEqual(GeneralAssembly().registry_status, REGISTRY_TO_FILE)
        self.assertEqual(GeneralAssembly.from_dict({}).registry_status, REGISTRY_TO_FILE)
        self.assertEqual(AssemblyResolution(title="x").status, RESOLUTION_APPROVED)
        self.assertEqual(AssemblyResolution.from_dict({}).status, RESOLUTION_APPROVED)

        assembly = GeneralAssembly(registry_status=REGISTRY_FILED)
        self.assertEqual(GeneralAssembly.from_dict(assembly.to_dict()).registry_status, "filed")
        resolution = AssemblyResolution(title="x", status=RESOLUTION_REJECTED)
        self.assertEqual(AssemblyResolution.from_dict(resolution.to_dict()).status, "rejected")

    def test_generate_pv_pdf_with_every_status_code(self):
        org_info = {"name": "Test ASBL", "cbe_number": "0123.456.789"}
        resolutions = [
            AssemblyResolution(title="A", description="Texte", status=status)
            for status in (RESOLUTION_APPROVED, RESOLUTION_REJECTED, RESOLUTION_POSTPONED)
        ]
        for index, registry_status in enumerate((REGISTRY_TO_FILE, REGISTRY_FILED, REGISTRY_NOT_REQUIRED)):
            assembly = GeneralAssembly(meeting_date="2026-06-15", registry_status=registry_status)
            path = os.path.join(self.tmp_dir, f"pv_{index}.pdf")
            pdf_path = GovernanceManager.generate_pv_pdf(assembly, resolutions, org_info, output_path=path)
            self.assertTrue(os.path.getsize(pdf_path) > 0)

    def test_majority_code_default_and_round_trip(self):
        self.assertEqual(AssemblyResolution(title="x").majority, MAJORITY_UNANIMITY)
        self.assertEqual(AssemblyResolution.from_dict({}).majority, MAJORITY_UNANIMITY)

        resolution = AssemblyResolution(title="x", majority=MAJORITY_TWO_THIRDS)
        self.assertEqual(resolution.to_dict()["majority"], "two_thirds")
        self.assertEqual(AssemblyResolution.from_dict(resolution.to_dict()).majority, "two_thirds")

    def test_generate_pv_pdf_with_every_majority_code(self):
        org_info = {"name": "Test ASBL", "cbe_number": "0123.456.789"}
        resolutions = [
            AssemblyResolution(title="A", description="Texte", majority=majority)
            for majority in (MAJORITY_UNANIMITY, MAJORITY_SIMPLE, MAJORITY_TWO_THIRDS, "inconnue")
        ]
        assembly = GeneralAssembly(meeting_date="2026-06-15")
        path = os.path.join(self.tmp_dir, "pv_majority.pdf")
        pdf_path = GovernanceManager.generate_pv_pdf(assembly, resolutions, org_info, output_path=path)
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
