"""
Tests unitaires pour I18nManager (FR / NL / DE / EN)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from core.managers.i18n import I18nManager, SUPPORTED_LANGUAGES, ENTITY_ACRONYMS
from core.storage.config import ConfigManager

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
