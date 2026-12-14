"""
Unit tests for PdfReportManager (ReportLab PDF generation)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.pdf_report import PdfReportManager, _account_label
from core.models.journal_entry import JournalEntry


class TestPdfReportManager(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="test_pdf_")
        self.org_meta = {"name": "Nano ASBL Test", "cbe_number": "0123.456.789", "iban": "BE68 0012 3456 7890", "year": 2026}
        self.journal_items = [
            JournalEntry(entry_id=1, date="2026-01-15", counterparty="Membre Dupont", reason="Cotisation", pcmn_code="700000", income=Decimal("50.00")),
            JournalEntry(entry_id=2, date="2026-02-10", counterparty="Proximus", reason="Abonnement Internet", pcmn_code="614000", expense=Decimal("35.00")),
        ]

    def tearDown(self):
        import shutil

        if os.path.exists(self.tmp_dir):
            shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_generate_journal_pdf(self):
        out_p = Path(self.tmp_dir) / "test_journal.pdf"
        res = PdfReportManager.generate_journal_pdf(self.journal_items, self.org_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)

    def test_generate_journal_pdf_with_bank_and_cash_accounts(self):
        items = [
            JournalEntry(entry_id=1, date="2026-01-15", counterparty="Membre Dupont", reason="Cotisation", income=Decimal("50.00"), account="bank"),
            JournalEntry(entry_id=2, date="2026-02-10", counterparty="Buvette", reason="Boissons", expense=Decimal("12.00"), account="cash"),
        ]
        out_p = Path(self.tmp_dir) / "test_journal_accounts.pdf"
        res = PdfReportManager.generate_journal_pdf(items, self.org_meta, out_p)
        self.assertGreater(os.path.getsize(res), 1000)

    def test_account_label_is_translated(self):
        for account in ("bank", "cash"):
            label = _account_label(account)
            self.assertEqual(label, I18nManager.tr(account))
            self.assertNotEqual(label, account)

    def test_account_label_keeps_unknown_value(self):
        self.assertEqual(_account_label("other"), "other")

    def test_generate_annex_8_pdf(self):
        out_p = Path(self.tmp_dir) / "test_annex8.pdf"
        res = PdfReportManager.generate_annex_8_pdf(self.journal_items, self.org_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)

    def test_generate_annex_7_pdf(self):
        out_p = Path(self.tmp_dir) / "test_annex7.pdf"
        res = PdfReportManager.generate_annex_7_pdf(self.org_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)

    def test_generate_budget_pdf(self):
        out_p = Path(self.tmp_dir) / "test_budget.pdf"
        res = PdfReportManager.generate_budget_pdf(self.org_meta, out_p)
        self.assertTrue(os.path.exists(res))
        self.assertGreater(os.path.getsize(res), 1000)


if __name__ == "__main__":
    unittest.main()
