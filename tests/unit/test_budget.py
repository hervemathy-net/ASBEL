import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from core.managers.budget import BudgetManager
from core.managers.pdf_report import PdfReportManager
from core.managers.session import SessionManager

ORG = {"name": "Test ASBL", "cbe_number": "0123.456.789", "iban": "BE68 5390 0754 7034", "year": 2026}


class TestBudget(unittest.TestCase):
    def setUp(self):
        original_dir = SessionManager.get_session_dir()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(lambda: SessionManager.set_session_dir(str(original_dir)))
        SessionManager.set_session_dir(tmp.name)
        self.tmp = Path(tmp.name)

    def test_amounts_round_trip(self):
        BudgetManager.save_amounts({"700000": Decimal("1500"), "600000": Decimal("200.5"), "650000": Decimal("0")})
        self.assertEqual(BudgetManager.load_amounts(), {"700000": Decimal("1500.00"), "600000": Decimal("200.50")})

    def test_empty_budget(self):
        self.assertEqual(BudgetManager.load_amounts(), {})

    def test_accounts_are_income_or_expense(self):
        accounts = BudgetManager.get_accounts()
        self.assertTrue(accounts)
        for account in accounts:
            self.assertIn(account["code"][0], "67")
            self.assertEqual(account["kind"], "income" if account["code"].startswith("7") else "expense")

    def test_budget_pdf_is_generated(self):
        target = self.tmp / "budget.pdf"
        PdfReportManager.generate_budget_pdf(ORG, target, {"700000": Decimal("1500.00"), "600000": Decimal("400.00")})
        self.assertTrue(target.read_bytes().startswith(b"%PDF"))

    def test_empty_budget_pdf_is_generated(self):
        target = self.tmp / "empty_budget.pdf"
        PdfReportManager.generate_budget_pdf(ORG, target)
        self.assertTrue(target.read_bytes().startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
