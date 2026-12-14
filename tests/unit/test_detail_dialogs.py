"""
Unit tests for the detail dialogs (translation of the stored status codes)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.managers.i18n import I18nManager
from ui.dialogs.detail_dialogs import get_status_label


class TestDetailStatusLabel(unittest.TestCase):
    def test_order_status_is_translated(self):
        self.assertEqual(get_status_label("paid"), I18nManager.tr("mb_status_paid"))
        self.assertEqual(get_status_label("paid_transfer"), I18nManager.tr("cp_status_paid_transfer"))

    def test_ticket_status_is_translated(self):
        self.assertEqual(get_status_label("collected"), I18nManager.tr("ct_status_collected"))
        self.assertEqual(get_status_label("initial_float"), I18nManager.tr("ct_status_initial_float"))

    def test_other_status_is_left_as_stored(self):
        self.assertEqual(get_status_label("Signé et Approuvé"), "Signé et Approuvé")


if __name__ == "__main__":
    unittest.main()
