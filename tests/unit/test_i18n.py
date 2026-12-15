"""
Tests unitaires pour I18nManager (FR / NL / DE / EN)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re
import unittest

from core.managers.i18n import TRANSLATIONS, I18nManager


class TestI18nManager(unittest.TestCase):
    def test_supported_languages(self):
        langs = I18nManager.get_supported_languages()
        self.assertIn("fr", langs)
        self.assertIn("nl", langs)
        self.assertIn("de", langs)
        self.assertIn("en", langs)

    def test_entity_acronyms(self):
        self.assertEqual(I18nManager.get_entity_acronym("fr"), "ASBL")
        self.assertEqual(I18nManager.get_entity_acronym("nl"), "VZW")
        self.assertEqual(I18nManager.get_entity_acronym("de"), "WBO")
        self.assertEqual(I18nManager.get_entity_acronym("en"), "NPO")

    def test_entity_full_names(self):
        self.assertIn("Association", I18nManager.get_entity_full_name("fr"))
        self.assertIn("Vereniging", I18nManager.get_entity_full_name("nl"))
        self.assertIn("Vereinigung", I18nManager.get_entity_full_name("de"))
        self.assertIn("Non-profit", I18nManager.get_entity_full_name("en"))

    def test_translations(self):
        self.assertEqual(I18nManager.tr("save", "fr"), "Enregistrer")
        self.assertEqual(I18nManager.tr("save", "nl"), "Opslaan")
        self.assertEqual(I18nManager.tr("save", "de"), "Speichern")
        self.assertEqual(I18nManager.tr("save", "en"), "Save")

        self.assertEqual(I18nManager.tr("income", "fr"), "Recette")
        self.assertEqual(I18nManager.tr("income", "nl"), "Ontvangst")

    def test_every_key_has_the_four_languages(self):
        for key, texts in TRANSLATIONS.items():
            for lang in ("fr", "nl", "de", "en"):
                self.assertTrue(texts.get(lang, "").strip(), f"The key '{key}' has no text in '{lang}'")

    def test_placeholders_are_the_same_in_every_language(self):
        pattern = re.compile(r"\{(\w+)\}")
        for key, texts in TRANSLATIONS.items():
            expected = set(pattern.findall(texts["fr"]))
            for lang, text in texts.items():
                self.assertEqual(set(pattern.findall(text)), expected, f"Placeholders of '{key}' differ in '{lang}'")

    def test_save_and_export_texts_are_distinct(self):
        for key in ("sc_desc_save_exercise", "mw_export_title", "mw_file_button", "mw_export_tooltip", "mw_saved_status"):
            self.assertIn(key, TRANSLATIONS, f"The key '{key}' is not declared")
        for lang in ("fr", "nl", "de", "en"):
            save_text = I18nManager.tr("sc_desc_save_exercise", lang)
            export_text = I18nManager.tr("mw_export_title", lang)
            self.assertNotEqual(save_text, export_text, f"Save and export texts are identical in '{lang}'")

    def test_settings_message_with_placeholder(self):
        for lang in ("fr", "nl", "de", "en"):
            self.assertIn("Sombre", I18nManager.tr("theme_applied", "fr").format(theme="Sombre"))
            self.assertIn("X1", I18nManager.tr("theme_applied", lang).format(theme="X1"))

    def test_set_and_get_language(self):
        orig_lang = I18nManager.get_current_language()
        try:
            I18nManager.set_language("nl")
            self.assertEqual(I18nManager.get_current_language(), "nl")
            self.assertEqual(I18nManager.tr("dashboard"), "Algemeen Dashboard")

            I18nManager.set_language("de")
            self.assertEqual(I18nManager.get_current_language(), "de")
            self.assertEqual(I18nManager.tr("dashboard"), "Gesamtdashboard")
        finally:
            I18nManager.set_language(orig_lang)


if __name__ == "__main__":
    unittest.main()
