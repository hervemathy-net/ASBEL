"""
Tests unitaires pour PdfReportManager (ReportLab PDF Generation)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from core.managers.pdf_report import PdfReportManager
from core.models.ecriture import EcritureComptable


class TestPdfReportManager(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_pdf_")
        self.asbl_meta = {
            "asbl_name": "Nano ASBL Test",
            "bce": "0123.456.789",
            "iban": "BE68 0012 3456 7890",
            "annee": 2026
        }
        self.journal_items = [
            EcritureComptable(id_op=1, date="2026-01-15", tiers="Membre Dupont", motif="Cotisation", pcmn_code="700000", recette=Decimal("50.00")),
            EcritureComptable(id_op=2, date="2026-02-10", tiers="Proximus", motif="Abonnement Internet", pcmn_code="614000", depense=Decimal("35.00"))
        ]

    def tearDown(self):
        import shutil
        if os.path.exists(self.tmp_dir):
            shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_generate_journal_pdf(self):
        out_p = Path(self.tmp_dir) / "test_journal.pdf"
        res = PdfReportManager.generate_journal_pdf(self.journal_items, self.asbl_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)

    def test_generate_annexe_8_pdf(self):
        out_p = Path(self.tmp_dir) / "test_annexe8.pdf"
        res = PdfReportManager.generate_annexe_8_pdf(self.journal_items, self.asbl_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)

    def test_generate_annexe_7_pdf(self):
        out_p = Path(self.tmp_dir) / "test_annexe7.pdf"
        res = PdfReportManager.generate_annexe_7_pdf(self.asbl_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)

    def test_generate_budget_pdf(self):
        out_p = Path(self.tmp_dir) / "test_budget.pdf"
        res = PdfReportManager.generate_budget_pdf(self.asbl_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)


if __name__ == '__main__':
    unittest.main()
