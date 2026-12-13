import unittest

from ui.dialogs import budget_dialogs


class TestBudgetDialogs(unittest.TestCase):
    def test_edit_budget_function_exists(self):
        self.assertTrue(callable(budget_dialogs.edit_budget))

    def test_format_euro(self):
        from decimal import Decimal

        self.assertEqual(budget_dialogs._format_euro(Decimal("1234.5")), "1 234,50 €")


if __name__ == "__main__":
    unittest.main()
