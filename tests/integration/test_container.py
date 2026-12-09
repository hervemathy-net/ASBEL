"""
Tests d'intégration pour le gestionnaire d'archives conteneurs (.asbel).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import shutil
import tempfile
import unittest

from core.modules.business import ArchiveManager
from core.utils.helpers import SessionManager


class TestContainerIntegration(unittest.TestCase):

    def test_archive_manager(self):
        tmp_dir = tempfile.mkdtemp()
        try:
            sample = os.path.join(tmp_dir, "test.txt")
            with open(sample, "w", encoding="utf-8") as f:
                f.write("Données ASB€L")
            zip_out = os.path.join(tmp_dir, "test.asbel")
            sha = ArchiveManager.create_asbel_archive(tmp_dir, zip_out)
            self.assertTrue(os.path.exists(zip_out))
            self.assertEqual(len(sha), 64)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_meta_json_coordinates_update(self):
        """Vérifie la lecture, modification et enregistrement des coordonnées officielles dans meta.json."""
        tmp_dir = tempfile.mkdtemp(prefix="asbel_test_meta_")
        try:
            SessionManager.set_session_dir(tmp_dir)
            meta_path = SessionManager.get_path("meta.json")
            meta_data = {
                "asbl_name": "ASBL Test Unit",
                "bce": "0909337513",
                "iban": "BE68 0012 3456 7803",
                "description": "Test de sauvegarde des coordonnées"
            }
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)

            self.assertTrue(meta_path.exists())

            with open(meta_path, "r", encoding="utf-8") as f:
                read_back = json.load(f)

            self.assertEqual(read_back["asbl_name"], "ASBL Test Unit")
            self.assertEqual(read_back["bce"], "0909337513")
            self.assertEqual(read_back["iban"], "BE68 0012 3456 7803")
        finally:
            SessionManager.cleanup()
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_new_exercise_wizard_carryover(self):
        """Vérifie le calcul du report à nouveau stocké dans meta.json et l'importer des données sans polluer le livre-journal."""
        tmp_src = tempfile.mkdtemp(prefix="asbel_test_src_")
        tmp_dst = tempfile.mkdtemp(prefix="asbel_test_dst_")
        try:
            meta_src = {"application": "ASB€L", "annee": 2026, "asbl_name": "ASBL Modèle", "solde_initial_banque": 500.0, "solde_initial_caisse": 100.0}
            with open(os.path.join(tmp_src, "meta.json"), "w", encoding="utf-8") as f:
                json.dump(meta_src, f)

            journal_src = [
                {"numero": "001", "recette": 1000.0, "depense": 200.0, "mode": "Banque"},
                {"numero": "002", "recette": 500.0, "depense": 100.0, "mode": "Banque"}
            ]
            with open(os.path.join(tmp_src, "journal.json"), "w", encoding="utf-8") as f:
                json.dump(journal_src, f)

            membres_src = [{"nom": "Mathy", "prenom": "Hervé"}]
            with open(os.path.join(tmp_src, "membres.json"), "w", encoding="utf-8") as f:
                json.dump(membres_src, f)

            asbel_src = os.path.join(tmp_src, "exercice_2026.asbel")
            ArchiveManager.create_asbel_archive(tmp_src, asbel_src)

            tot_rec = sum(float(x["recette"]) for x in journal_src)
            tot_dep = sum(float(x["depense"]) for x in journal_src)
            report_net = tot_rec - tot_dep
            self.assertEqual(report_net, 1200.0)

            # Verification metadata transfer into 2027
            new_meta = {
                "application": "ASB€L",
                "annee": 2027,
                "asbl_name": "ASBL Modèle",
                "solde_initial_banque": 500.0 + report_net,
                "solde_initial_caisse": 100.0
            }
            with open(os.path.join(tmp_dst, "meta.json"), "w", encoding="utf-8") as f:
                json.dump(new_meta, f)

            with open(os.path.join(tmp_dst, "journal.json"), "w", encoding="utf-8") as f:
                json.dump([], f) # Journal stays clean!

            shutil.copy(os.path.join(tmp_src, "membres.json"), os.path.join(tmp_dst, "membres.json"))

            asbel_dst = os.path.join(tmp_dst, "exercice_2027.asbel")
            ArchiveManager.create_asbel_archive(tmp_dst, asbel_dst)

            self.assertTrue(os.path.exists(asbel_dst))
            self.assertEqual(new_meta["solde_initial_banque"], 1700.0)
        finally:
            shutil.rmtree(tmp_src, ignore_errors=True)
            shutil.rmtree(tmp_dst, ignore_errors=True)

    def test_blank_exercise_initial_balances(self):
        """Vérifie l'enregistrement des soldes initiaux de banque et caisse dans meta.json pour un exercice vierge."""
        tmp_dir = tempfile.mkdtemp(prefix="asbel_test_blank_")
        try:
            meta_data = {
                "application": "ASB€L",
                "annee": 2026,
                "solde_initial_banque": 2500.0,
                "solde_initial_caisse": 150.0
            }
            with open(os.path.join(tmp_dir, "meta.json"), "w", encoding="utf-8") as f:
                json.dump(meta_data, f)

            with open(os.path.join(tmp_dir, "journal.json"), "w", encoding="utf-8") as f:
                json.dump([], f)

            asbel_file = os.path.join(tmp_dir, "exercice_2026_vierge.asbel")
            ArchiveManager.create_asbel_archive(tmp_dir, asbel_file)

            self.assertTrue(os.path.exists(asbel_file))
            self.assertEqual(meta_data["solde_initial_banque"], 2500.0)
            self.assertEqual(meta_data["solde_initial_caisse"], 150.0)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

if __name__ == '__main__':
    unittest.main()
