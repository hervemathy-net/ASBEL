"""
Unit tests for the counter dialogs (translation of the stored payment mode codes)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.managers.i18n import I18nManager
from ui.dialogs.counter_dialogs import (
    PAYMENT_CARD,
    PAYMENT_CASH,
    PAYMENT_MODE_KEYS,
    PAYMENT_QR,
    get_payment_mode_label,
)


class TestPaymentModeLabel(unittest.TestCase):
    def test_codes_are_stable(self):
        self.assertEqual((PAYMENT_CASH, PAYMENT_QR, PAYMENT_CARD), ("cash", "qr", "card"))

    def test_every_mode_is_translated(self):
        for mode, key in PAYMENT_MODE_KEYS.items():
            self.assertEqual(get_payment_mode_label(mode), I18nManager.tr(key))
            self.assertNotEqual(get_payment_mode_label(mode), key)

    def test_unknown_mode_is_left_as_stored(self):
        self.assertEqual(get_payment_mode_label("Virement"), "Virement")


if __name__ == "__main__":
    unittest.main()
