"""
Unit tests of the bank CSV import preset editor: default presets, auto-detection and duplicate filtering.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core.managers.bank_parser import BankParserManager
from core.managers.session import SessionManager
from core.utils.formatters import filter_import_duplicates
from ui.dialogs.import_preset_dialogs import edit_import_preset


class TestImportPresets(unittest.TestCase):
    def test_default_import_presets_exist(self):
        presets = BankParserManager.load_import_presets()
        self.assertIn("beobank", presets)
        self.assertIn("belfius", presets)
        self.assertIn("ing_belgium", presets)
        self.assertIn("bnp_paribas_fortis", presets)
        self.assertIn("kbc_cbc", presets)
        self.assertIn("argenta", presets)
        self.assertEqual(presets["beobank"]["delimiter"], ";")

    def test_beobank_csv_structure_and_detection(self):
        presets = BankParserManager.load_import_presets()
        beobank_cfg = presets["beobank"]
        self.assertEqual(beobank_cfg["delimiter"], ";")
        self.assertEqual(beobank_cfg["amount_mode"], "double")
        self.assertEqual(beobank_cfg["col_date"], 1)
        self.assertEqual(beobank_cfg["col_debit"], 3)
        self.assertEqual(beobank_cfg["col_credit"], 4)
        self.assertEqual(beobank_cfg["col_counterparty"], 5)
        self.assertEqual(beobank_cfg["col_balance"], 6)
        self.assertEqual(beobank_cfg["col_reason"], 7)

        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="iso-8859-1") as f:
            f.write("Date;Date de valeur;Débit;Crédit;Libellé;Solde;Motif;RUM;END;ICS\n")
            f.write("05/02/2026;05/02/2026;12,50;;Supermarché Delhaize;1245,80;Achat fournitures;;;\n")
            f_path = f.name

        try:
            cfg = BankParserManager.auto_detect_config(f_path)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["col_date"], 1)
            self.assertEqual(cfg["col_debit"], 3)
            self.assertEqual(cfg["col_credit"], 4)
            self.assertEqual(cfg["col_counterparty"], 5)
            self.assertEqual(cfg["col_balance"], 6)
            self.assertEqual(cfg["col_reason"], 7)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_auto_detect_config(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("Date;Montant;Tiers;Communication\n")
            f.write("2026-03-01;12.50;Proximus;Abonnement\n")
            f_path = f.name

        try:
            cfg = BankParserManager.auto_detect_config(f_path)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["delimiter"], ";")
            self.assertEqual(cfg["col_date"], 1)
            self.assertEqual(cfg["col_amount"], 2)
            self.assertEqual(cfg["col_counterparty"], 3)
            self.assertEqual(cfg["col_reason"], 4)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_deduplication_logic(self):
        existing = [
            {"date": "2026-02-05", "counterparty": "Supermarché Delhaize", "reason": "Achat fournitures", "income": 0.0, "expense": 12.50},
            {"date": "2026-02-10", "counterparty": "Famille Martin", "reason": "Cotisation 2026", "income": 150.0, "expense": 0.0},
        ]
        new_candidates = [
            {"date": "2026-02-05", "counterparty": "Supermarché Delhaize", "reason": "Achat fournitures", "income": 0.0, "expense": 12.50},  # Duplicate!
            {"date": "2026-02-15", "counterparty": "Proximus", "reason": "Abonnement internet", "income": 0.0, "expense": 45.00},  # New!
        ]

        non_duplicates, duplicates = filter_import_duplicates(existing, new_candidates)
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(len(non_duplicates), 1)
        self.assertEqual(non_duplicates[0]["counterparty"], "Proximus")

    def test_identical_operations_of_the_same_day(self):
        def operation():
            return {"date": "2026-02-05", "counterparty": "Café Central", "reason": "Boissons", "income": 0.0, "expense": 12.50}

        # Each entry already in the journal matches only one identical line of the file
        for existing_count, expected_new in ((0, 2), (1, 1), (2, 0)):
            with self.subTest(existing=existing_count):
                existing = [operation() for _ in range(existing_count)]
                non_duplicates, duplicates = filter_import_duplicates(existing, [operation(), operation()])
                self.assertEqual(len(non_duplicates), expected_new)
                self.assertEqual(len(duplicates), 2 - expected_new)

    @staticmethod
    def _user_preset() -> dict:
        return {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "dmy_slash",
            "encoding": "UTF-8",
            "amount_mode": "single",
            "col_date": 1,
            "col_counterparty": 2,
            "col_reason": 3,
            "col_amount": 4,
            "col_debit": 0,
            "col_credit": 0,
            "col_balance": 0,
            "header": ["jour", "qui", "pourquoi", "somme"],
        }

    def _write_csv(self, content: str) -> str:
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(content)
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_preset_name_validation(self):
        presets = {"beobank": {}, "Mon relevé": {}}
        validate = BankParserManager.validate_preset_name
        self.assertEqual(validate("", presets), "ip_name_empty")
        self.assertEqual(validate("   ", presets), "ip_name_empty")
        self.assertEqual(validate("Beobank", presets), "ip_name_reserved")
        self.assertEqual(validate("Beobank CSV", presets), "ip_name_reserved")
        self.assertEqual(validate("mon relevé", presets), "ip_name_exists")
        self.assertIsNone(validate("Caisse locale", presets))

    def test_invalid_saved_presets_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "import_presets.json"
            saved = {"Beobank CSV": {"date_format": "JJ/MM/AAAA", "amount_mode": "double"}, "Mon relevé": self._user_preset()}
            path.write_text(json.dumps(saved), encoding="utf-8")
            with patch.object(SessionManager, "get_path", return_value=path):
                presets = BankParserManager.load_import_presets()
        self.assertNotIn("Beobank CSV", presets)
        self.assertIn("Mon relevé", presets)
        self.assertIn("beobank", presets)

    def test_user_preset_is_detected_by_header(self):
        path = self._write_csv("Jour;Qui;Pourquoi;Somme\n05/02/2026;Café Central;Boissons;-12,50\n")
        with patch.object(BankParserManager, "load_import_presets", return_value={"Caisse locale": self._user_preset()}):
            match = BankParserManager.find_user_preset(path)
            known = BankParserManager.parse_known_file(path)

        self.assertIsNotNone(match)
        self.assertEqual(match[0], "Caisse locale")
        self.assertIsNotNone(known)
        preset_name, entries = known
        self.assertEqual(preset_name, "Caisse locale")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].date, "2026-02-05")
        self.assertEqual(float(entries[0].expense), 12.5)

    def test_user_preset_ignores_other_headers(self):
        path = self._write_csv("Date;Montant\n05/02/2026;-12,50\n")
        with patch.object(BankParserManager, "load_import_presets", return_value={"Caisse locale": self._user_preset()}):
            self.assertIsNone(BankParserManager.find_user_preset(path))

    def test_edit_import_preset_function_exists(self):
        self.assertTrue(callable(edit_import_preset))


if __name__ == "__main__":
    unittest.main()
