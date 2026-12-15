"""
Unit tests for the default reasons and the reason presets (translated in the active language)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core.managers.config import ConfigManager
from core.managers.i18n import SUPPORTED_LANGUAGES, I18nManager
from core.managers.pcmn import PCMNManager
from ui.dialogs.reasons_dialog import (
    delete_user_preset,
    get_default_reasons,
    get_reason_presets,
    load_reasons_categories,
    load_user_presets,
    save_user_preset,
)

OTHER_LANGUAGES = [lang for lang in SUPPORTED_LANGUAGES if lang != "fr"]


def in_language(lang: str):
    """Make ``I18nManager`` use the given language, without touching the configuration file."""
    return patch.object(I18nManager, "get_current_language", return_value=lang)


def flatten(reasons: dict) -> list[tuple[str, str]]:
    """Return the ``(reason, category)`` pairs of a dictionary of reasons, in order."""
    return [(reason, category) for reason, categories in reasons.items() for category in categories]


def all_pairs(lang: str) -> list[tuple[str, str]]:
    """Return every ``(reason, category)`` pair of the default reasons and of the presets in a language."""
    with in_language(lang):
        pairs = flatten(get_default_reasons())
        for reasons in get_reason_presets().values():
            pairs.extend(flatten(reasons))
    return pairs


class TestReasonsTranslation(unittest.TestCase):
    def test_default_reasons_follow_language(self):
        with in_language("fr"):
            french = get_default_reasons()
        with in_language("nl"):
            dutch = get_default_reasons()
        self.assertIn("Cotisations", french)
        self.assertIn("Bijdragen", dutch)
        self.assertNotEqual(list(french), list(dutch))

    def test_no_missing_translation(self):
        for lang in SUPPORTED_LANGUAGES:
            with self.subTest(lang=lang):
                with in_language(lang):
                    names = list(get_reason_presets())
                texts = [text for pair in all_pairs(lang) for text in pair] + names
                for text in texts:
                    self.assertTrue(text.strip())
                    self.assertFalse(text.startswith("rr_"), text)

    def test_same_structure_in_every_language(self):
        def shape(lang):
            with in_language(lang):
                presets = get_reason_presets()
            return [(len(reasons), [len(categories) for categories in reasons.values()]) for reasons in presets.values()]

        french = shape("fr")
        for lang in OTHER_LANGUAGES:
            with self.subTest(lang=lang):
                self.assertEqual(shape(lang), french)

    def test_no_duplicate_within_a_language(self):
        for lang in SUPPORTED_LANGUAGES:
            with self.subTest(lang=lang):
                with in_language(lang):
                    presets = get_reason_presets()
                self.assertEqual(len(presets), 3)
                for reasons in presets.values():
                    for categories in reasons.values():
                        self.assertEqual(len(categories), len(set(categories)))

    def test_pcmn_code_is_valid(self):
        accounts = PCMNManager.load_accounts()
        for lang in SUPPORTED_LANGUAGES:
            for reason, category in all_pairs(lang):
                for is_income in (True, False):
                    with self.subTest(lang=lang, reason=reason, category=category, is_income=is_income):
                        code = PCMNManager.detect_pcmn_code(reason, category, is_income=is_income)
                        self.assertIn(code, accounts)
                        self.assertTrue(code.startswith("7" if is_income else "6"))

    def test_first_preset_is_default_reasons(self):
        for lang in SUPPORTED_LANGUAGES:
            with self.subTest(lang=lang), in_language(lang):
                self.assertEqual(next(iter(get_reason_presets().values())), get_default_reasons())

    def test_load_without_file_uses_active_language(self):
        with in_language("de"), patch("ui.dialogs.reasons_dialog.read_session_json", return_value=None):
            self.assertEqual(load_reasons_categories(), get_default_reasons())
            self.assertIn("Mitgliedsbeiträge", load_reasons_categories())


class TestUserPresets(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._previous = (ConfigManager._config_path, ConfigManager._cached_config)
        ConfigManager.set_config_path(str(Path(self._tmp.name) / "config.json"))

    def tearDown(self):
        ConfigManager._config_path, ConfigManager._cached_config = self._previous
        self._tmp.cleanup()

    def test_no_preset_by_default(self):
        self.assertEqual(load_user_presets(), {})

    def test_round_trip_survives_a_reload(self):
        save_user_preset("Jeunesse", {"Camps": ["Transport", "Repas"]})
        ConfigManager._cached_config = None
        self.assertEqual(load_user_presets(), {"Jeunesse": {"Camps": ["Transport", "Repas"]}})

    def test_save_replaces_same_name(self):
        save_user_preset("Jeunesse", {"Camps": ["Transport"]})
        save_user_preset("Jeunesse", {"Fêtes": []})
        self.assertEqual(load_user_presets(), {"Jeunesse": {"Fêtes": []}})

    def test_saved_preset_is_a_copy(self):
        reasons = {"Camps": ["Transport"]}
        save_user_preset("Jeunesse", reasons)
        reasons["Camps"].append("Repas")
        self.assertEqual(load_user_presets()["Jeunesse"], {"Camps": ["Transport"]})

    def test_delete_preset(self):
        save_user_preset("Jeunesse", {"Camps": []})
        save_user_preset("Sport", {"Matchs": []})
        delete_user_preset("Jeunesse")
        delete_user_preset("Inconnu")
        self.assertEqual(list(load_user_presets()), ["Sport"])

    def test_invalid_data_is_ignored(self):
        ConfigManager.set("reason_presets", {"Bad": "text", "Half": {"A": ["x"], "B": "no"}})
        self.assertEqual(load_user_presets(), {"Half": {"A": ["x"]}})


if __name__ == "__main__":
    unittest.main()
