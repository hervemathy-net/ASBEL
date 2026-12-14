"""
Unit tests for the helpers of the journal search dialog
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.managers.i18n import I18nManager
from core.models.journal_entry import ACCOUNT_BANK, ACCOUNT_CASH
from ui.dialogs.search_dialogs import get_account_label


class TestAccountLabel(unittest.TestCase):
    def test_codes_are_language_independent(self):
        self.assertEqual(ACCOUNT_BANK, "bank")
        self.assertEqual(ACCOUNT_CASH, "cash")

    def test_codes_are_translated(self):
        self.assertEqual(get_account_label(ACCOUNT_BANK), I18nManager.tr("bank"))
        self.assertEqual(get_account_label(ACCOUNT_CASH), I18nManager.tr("cash"))

    def test_unknown_value_is_left_as_stored(self):
        self.assertEqual(get_account_label("—"), "—")


if __name__ == "__main__":
    unittest.main()
