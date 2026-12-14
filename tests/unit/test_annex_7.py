import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from core.managers.pdf_report import PdfReportManager
from core.models.journal_entry import ACCOUNT_BANK, ACCOUNT_CASH

ORG = {"name": "Test ASBL", "cbe_number": "0123.456.789", "iban": "BE68 5390 0754 7034", "year": 2026}


class TestAnnex7(unittest.TestCase):
    def test_pdf_with_journal_and_opening_balances(self):
        journal = [
            {"date": "2026-02-01", "income": 100.0, "expense": 0.0, "account": ACCOUNT_BANK},
            {"date": "2026-02-02", "income": 0.0, "expense": 30.0, "account": ACCOUNT_CASH},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "annex_7.pdf"
            PdfReportManager.generate_annex_7_pdf(ORG, target, journal, Decimal("500.00"), Decimal("50.00"))
            self.assertTrue(target.read_bytes().startswith(b"%PDF"))

    def test_pdf_without_journal(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "annex_7.pdf"
            PdfReportManager.generate_annex_7_pdf(ORG, target)
            self.assertTrue(target.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
