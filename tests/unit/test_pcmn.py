"""
Unit tests for PCMNManager (translated labels of the accounts)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from core.managers.i18n import SUPPORTED_LANGUAGES, TRANSLATIONS, I18nManager
from core.managers.pcmn import PCMNManager


def in_language(lang: str):
    """Make ``I18nManager`` use the given language, without touching the configuration file."""
    return patch.object(I18nManager, "get_current_language", return_value=lang)


def read_account_codes() -> list[str]:
    """Return the account codes of the regulatory JSON file."""
    with open(PCMNManager.get_pcmn_file_path(), encoding="utf-8") as f:
        return list(json.load(f))


class TestPcmnTranslation(unittest.TestCase):
    def test_fourteen_accounts(self):
        self.assertEqual(len(read_account_codes()), 14)

    def test_every_account_is_translated_in_four_languages(self):
        for code in read_account_codes():
            self.assertIn(f"pcmn_{code}", TRANSLATIONS)
            for lang in SUPPORTED_LANGUAGES:
                with self.subTest(code=code, lang=lang):
                    text = TRANSLATIONS[f"pcmn_{code}"].get(lang, "")
                    self.assertTrue(text.strip())
                    self.assertNotIn("&", text)

    def test_no_orphan_translation(self):
        keys = {key for key in TRANSLATIONS if key.startswith("pcmn_")}
        self.assertEqual(keys, {f"pcmn_{code}" for code in read_account_codes()})

    def test_json_has_no_label_nor_type(self):
        with open(PCMNManager.get_pcmn_file_path(), encoding="utf-8") as f:
            data = json.load(f)
        for code, account in data.items():
            with self.subTest(code=code):
                self.assertEqual(set(account), {"account_class"})

    def test_builtin_chart_matches_json(self):
        with (
            patch.object(PCMNManager, "_cached_pcmn", None),
            patch.object(PCMNManager, "get_pcmn_file_path", return_value=Path("missing_pcmn.json")),
        ):
            accounts = PCMNManager.load_accounts()
        self.assertEqual(list(accounts), read_account_codes())
        for account in accounts.values():
            self.assertEqual(set(account), {"account_class"})

    def test_account_name_follows_language(self):
        for lang in SUPPORTED_LANGUAGES:
            with self.subTest(lang=lang), in_language(lang):
                self.assertEqual(PCMNManager.get_account_name("700000"), TRANSLATIONS["pcmn_700000"][lang])
        with in_language("fr"):
            french = PCMNManager.get_account_name("700000")
        with in_language("nl"):
            dutch = PCMNManager.get_account_name("700000")
        self.assertNotEqual(french, dutch)

    def test_account_label_has_code_and_name(self):
        with in_language("en"):
            self.assertEqual(PCMNManager.get_account_label("740000"), "740000 — Donations, Bequests and Patronage")

    def test_unknown_account(self):
        self.assertEqual(PCMNManager.get_account_name("999999"), "")
        self.assertEqual(PCMNManager.get_account_label("999999"), "999999")


if __name__ == "__main__":
    unittest.main()
