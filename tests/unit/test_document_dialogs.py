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
    count_documents,
    delete_category,
    get_category_label,
    is_default_category,
    rename_category,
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


class TestCategoryManagement(unittest.TestCase):
    def setUp(self):
        self.categories = list(DEFAULT_CATEGORIES) + ["Subsides"]
        self.meta = {
            "categories": self.categories,
            "files": {
                "a.pdf": {"category": "Subsides"},
                "b.pdf": {"category": "supporting_docs"},
                "c.pdf": {},
            },
        }

    def test_count_documents(self):
        self.assertEqual(count_documents(self.meta, "Subsides"), 1)
        self.assertEqual(count_documents(self.meta, "bank_statements"), 0)

    def test_document_without_category_counts_in_fallback(self):
        self.assertEqual(count_documents(self.meta, FALLBACK_CATEGORY), 1)

    def test_default_categories_are_detected(self):
        self.assertTrue(is_default_category("supporting_docs"))
        self.assertFalse(is_default_category("Subsides"))

    def test_rename_moves_the_documents(self):
        self.assertIsNone(rename_category(self.meta, self.categories, "Subsides", "  Aides  "))
        self.assertIn("Aides", self.categories)
        self.assertNotIn("Subsides", self.categories)
        self.assertEqual(self.meta["files"]["a.pdf"]["category"], "Aides")

    def test_rename_refuses_empty_default_and_duplicate(self):
        self.assertEqual(rename_category(self.meta, self.categories, "Subsides", "  "), "dd_name_empty")
        self.assertEqual(rename_category(self.meta, self.categories, "supporting_docs", "Autre"), "dd_default_protected")
        self.assertEqual(rename_category(self.meta, self.categories, "Subsides", "miscellaneous"), "dd_name_exists")
        self.assertEqual(
            rename_category(self.meta, self.categories, "Subsides", get_category_label("bank_statements")),
            "dd_name_exists",
        )
        self.assertIn("Subsides", self.categories)

    def test_delete_refuses_a_category_in_use(self):
        self.assertEqual(delete_category(self.meta, self.categories, "Subsides"), "dd_in_use")
        self.assertIn("Subsides", self.categories)

    def test_delete_empty_category(self):
        self.categories.append("Vide")
        self.assertIsNone(delete_category(self.meta, self.categories, "Vide"))
        self.assertNotIn("Vide", self.categories)

    def test_delete_refuses_default_category(self):
        self.assertEqual(delete_category(self.meta, self.categories, "bank_statements"), "dd_default_protected")
        self.assertIn("bank_statements", self.categories)


if __name__ == "__main__":
    unittest.main()
