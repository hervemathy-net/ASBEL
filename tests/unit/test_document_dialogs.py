"""
Unit tests for the document dialogs (stable codes of the filing categories)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.managers.i18n import I18nManager
from ui.dialogs.document_dialogs import (
    DEFAULT_CATEGORIES,
    DEFAULT_CATEGORY_KEYS,
    FALLBACK_CATEGORY,
    get_category_label,
)


class TestCategoryLabel(unittest.TestCase):
    def test_default_category_is_translated(self):
        self.assertEqual(get_category_label("supporting_docs"), I18nManager.tr("da_cat_supporting_docs"))
        self.assertEqual(get_category_label("miscellaneous"), I18nManager.tr("da_cat_miscellaneous"))

    def test_user_category_is_left_as_typed(self):
        self.assertEqual(get_category_label("Subsides"), "Subsides")

    def test_every_default_category_has_a_translation(self):
        for key in DEFAULT_CATEGORY_KEYS.values():
            self.assertNotEqual(I18nManager.tr(key), key)

    def test_fallback_is_a_default_category(self):
        self.assertIn(FALLBACK_CATEGORY, DEFAULT_CATEGORIES)

    def test_codes_are_language_independent(self):
        for code in DEFAULT_CATEGORIES:
            self.assertTrue(code.isascii() and code.islower())


if __name__ == "__main__":
    unittest.main()
