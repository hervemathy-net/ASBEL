"""
Tests unitaires pour BankParserManager (core/managers/bank_parser.py)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from decimal import Decimal

from core.managers.bank_parser import BankParserManager
from core.models.ecriture import EcritureComptable


class TestBankParserManager(unittest.TestCase):
    def test_default_presets(self):
        presets = BankParserManager.load_import_presets()
        self.assertIn("Beobank CSV", presets)
        self.assertIn("Belfius CSV", presets)
        self.assertIn("ING Belgique CSV", presets)
        self.assertIn("BNP Paribas Fortis CSV", presets)
        self.assertIn("KBC / CBC CSV", presets)

    def test_date_normalization(self):
        d1 = BankParserManager.normaliser_date("15/04/2026")
        self.assertEqual(d1, "2026-04-15")

        d2 = BankParserManager.normaliser_date("2026-04-15")
        self.assertEqual(d2, "2026-04-15")

    def test_auto_detect_config(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="iso-8859-1") as f:
            f.write("Date;Date de valeur;Débit;Crédit;Libellé;Solde;Motif\n")
            f.write("05/02/2026;05/02/2026;12,50;;Supermarché Delhaize;1245,80;Achat fournitures\n")
            f_path = f.name

        try:
            cfg = BankParserManager.auto_detect_config(f_path)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["col_date"], 1)
            self.assertEqual(cfg["col_debit"], 3)
            self.assertEqual(cfg["col_credit"], 4)
            self.assertEqual(cfg["col_tiers"], 5)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_parse_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("Date;Montant;Tiers;Motif\n")
            f.write("10/03/2026;150,00;Famille Martin;Cotisation membre 2026\n")
            f.write("12/03/2026;-45,50;Proximus;Abonnement internet\n")
            f_path = f.name

        try:
            ops = BankParserManager.parse_file(f_path)
            self.assertEqual(len(ops), 2)

            op1 = ops[0]
            self.assertIsInstance(op1, EcritureComptable)
            self.assertEqual(op1.date, "2026-03-10")
            self.assertEqual(op1.tiers, "Famille Martin")
            self.assertTrue(op1.est_recette)
            self.assertEqual(op1.recette, Decimal("150.00"))
            self.assertEqual(op1.pcmn_code, "700000")

            op2 = ops[1]
            self.assertIsInstance(op2, EcritureComptable)
            self.assertEqual(op2.date, "2026-03-12")
            self.assertEqual(op2.tiers, "Proximus")
            self.assertFalse(op2.est_recette)
            self.assertEqual(op2.depense, Decimal("45.50"))
            self.assertEqual(op2.pcmn_code, "614000")
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)


if __name__ == "__main__":
    unittest.main()
