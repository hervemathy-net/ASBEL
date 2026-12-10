"""
Tests unitaires pour l'éditeur de modèles d'importation CSV bancaires, l'auto-détection et le filtrage des doublons.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest

from core.utils.formatters import filtrer_doublons_importation
from ui.dialogs.import_model_dialog import (
    auto_detect_csv_config,
    charger_modeles_importation,
    editer_configuration_avancee_dialog,
)


class TestImportModels(unittest.TestCase):
    def test_default_import_models_exist(self):
        models = charger_modeles_importation()
        self.assertIn("Beobank CSV", models)
        self.assertIn("Belfius CSV", models)
        self.assertIn("ING Belgique CSV", models)
        self.assertIn("BNP Paribas Fortis CSV", models)
        self.assertIn("KBC / CBC CSV", models)
        self.assertIn("Argenta CSV", models)
        self.assertEqual(models["Beobank CSV"]["delimiter"], ";")

    def test_beobank_csv_structure_and_detection(self):
        models = charger_modeles_importation()
        beobank_cfg = models["Beobank CSV"]
        self.assertEqual(beobank_cfg["delimiter"], ";")
        self.assertEqual(beobank_cfg["amount_mode"], "double")
        self.assertEqual(beobank_cfg["col_date"], 1)
        self.assertEqual(beobank_cfg["col_debit"], 3)
        self.assertEqual(beobank_cfg["col_credit"], 4)
        self.assertEqual(beobank_cfg["col_tiers"], 5)
        self.assertEqual(beobank_cfg["col_solde"], 6)
        self.assertEqual(beobank_cfg["col_motif"], 7)

        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="iso-8859-1") as f:
            f.write("Date;Date de valeur;Débit;Crédit;Libellé;Solde;Motif;RUM;END;ICS\n")
            f.write("05/02/2026;05/02/2026;12,50;;Supermarché Delhaize;1245,80;Achat fournitures;;;\n")
            f_path = f.name

        try:
            cfg = auto_detect_csv_config(f_path)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["col_date"], 1)
            self.assertEqual(cfg["col_debit"], 3)
            self.assertEqual(cfg["col_credit"], 4)
            self.assertEqual(cfg["col_tiers"], 5)
            self.assertEqual(cfg["col_solde"], 6)
            self.assertEqual(cfg["col_motif"], 7)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_auto_detect_csv_config(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("Date;Montant;Tiers;Communication\n")
            f.write("2026-03-01;12.50;Proximus;Abonnement\n")
            f_path = f.name

        try:
            cfg = auto_detect_csv_config(f_path)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["delimiter"], ";")
            self.assertEqual(cfg["col_date"], 1)
            self.assertEqual(cfg["col_amount"], 2)
            self.assertEqual(cfg["col_tiers"], 3)
            self.assertEqual(cfg["col_motif"], 4)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_deduplication_logic(self):
        existing = [
            {"date": "2026-02-05", "tiers": "Supermarché Delhaize", "motif": "Achat fournitures", "recette": 0.0, "depense": 12.50},
            {"date": "2026-02-10", "tiers": "Famille Martin", "motif": "Cotisation 2026", "recette": 150.0, "depense": 0.0},
        ]
        new_candidates = [
            {"date": "2026-02-05", "tiers": "Supermarché Delhaize", "motif": "Achat fournitures", "recette": 0.0, "depense": 12.50},  # Duplicate!
            {"date": "2026-02-15", "tiers": "Proximus", "motif": "Abonnement internet", "recette": 0.0, "depense": 45.00},  # New!
        ]

        non_doublons, doublons = filtrer_doublons_importation(existing, new_candidates)
        self.assertEqual(len(doublons), 1)
        self.assertEqual(len(non_doublons), 1)
        self.assertEqual(non_doublons[0]["tiers"], "Proximus")

    def test_advanced_config_dialog_function_exists(self):
        self.assertTrue(callable(editer_configuration_avancee_dialog))


if __name__ == "__main__":
    unittest.main()
