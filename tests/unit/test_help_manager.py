"""
Tests unitaires pour le HelpManager (ui/managers/help.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core.managers.i18n import TRANSLATIONS
from ui.managers.help import HELP_TOPICS, HelpManager
from ui.qt_compat import QT_AVAILABLE, QPushButton


class TestHelpManager(unittest.TestCase):
    def test_help_topics_integrity(self):
        self.assertIn("guide_general", HELP_TOPICS)
        self.assertIn("tva", HELP_TOPICS)
        self.assertIn("ipm", HELP_TOPICS)
        self.assertIn("ubo", HELP_TOPICS)
        self.assertIn("raccourcis", HELP_TOPICS)

        info = HelpManager.get_topic_info("tva")
        self.assertIn("Art. 56bis", info["title"])
        self.assertIn("25 000", info["content"])

    def test_every_topic_is_translated_in_four_languages(self):
        for topic in HELP_TOPICS:
            for prefix in ("help_title_", "help_content_"):
                key = f"{prefix}{topic}"
                self.assertIn(key, TRANSLATIONS, f"Missing key {key}")
                for lang in ("fr", "nl", "de", "en"):
                    self.assertTrue(TRANSLATIONS[key].get(lang), f"Empty text for {key} in '{lang}'")

    def test_third_party_licenses_file_exists(self):
        root = Path(__file__).resolve().parents[2]
        licenses_file = root / "THIRD_PARTY_LICENSES.md"
        self.assertTrue(licenses_file.is_file(), "THIRD_PARTY_LICENSES.md is missing")
        content = licenses_file.read_text(encoding="utf-8")
        for name in ("PySide6", "ReportLab", "pypdf", "openpyxl", "Pillow", "Andika", "Hack", "Lucide"):
            self.assertIn(name, content, f"{name} is not listed in THIRD_PARTY_LICENSES.md")

    def test_create_help_button(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        btn = HelpManager.create_help_button(None, topic_key="ipm", text="Aide IPM")
        self.assertIsInstance(btn, QPushButton)
        self.assertEqual(btn.text(), "Aide IPM")

    def _make_manual_dir(self, languages):
        """Create a temporary base directory holding a manual for each given language."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        manual_dir = Path(tmp.name) / "assets" / "manual"
        manual_dir.mkdir(parents=True)
        for lang in languages:
            (manual_dir / f"user_manual.{lang}.html").write_text("<html></html>", encoding="utf-8")
        return Path(tmp.name)

    def test_manual_follows_the_language(self):
        base = self._make_manual_dir(["fr", "nl", "en"])
        with patch("ui.utils.assets.get_base_dir", return_value=base):
            self.assertEqual(HelpManager.get_manual_path("nl").name, "user_manual.nl.html")
            self.assertEqual(HelpManager.get_manual_path("fr").name, "user_manual.fr.html")

    def test_manual_falls_back_on_english_then_french(self):
        with patch("ui.utils.assets.get_base_dir", return_value=self._make_manual_dir(["fr", "en"])):
            self.assertEqual(HelpManager.get_manual_path("de").name, "user_manual.en.html")
        with patch("ui.utils.assets.get_base_dir", return_value=self._make_manual_dir(["fr"])):
            self.assertEqual(HelpManager.get_manual_path("nl").name, "user_manual.fr.html")

    def test_manual_is_none_when_nothing_is_shipped(self):
        with patch("ui.utils.assets.get_base_dir", return_value=self._make_manual_dir([])):
            self.assertIsNone(HelpManager.get_manual_path("fr"))

    def test_shipped_french_manual_exists(self):
        path = HelpManager.get_manual_path("fr")
        self.assertIsNotNone(path, "assets/manual/user_manual.fr.html is missing (run tools/build_manual.py)")
        self.assertTrue(path.is_file())

    def test_open_user_manual_opens_the_file(self):
        with (
            patch.object(HelpManager, "get_manual_path", return_value=Path("manual.html")),
            patch("ui.utils.system.open_with_system", return_value=True) as opener,
        ):
            self.assertTrue(HelpManager.open_user_manual(None))
        opener.assert_called_once()

    def test_open_user_manual_reports_a_missing_file(self):
        with (
            patch.object(HelpManager, "get_manual_path", return_value=None),
            patch("ui.dialogs.messages.show_message") as message,
        ):
            self.assertFalse(HelpManager.open_user_manual(None))
        message.assert_called_once()
        self.assertEqual(message.call_args.args[3], "error")

    def test_open_user_manual_reports_an_opening_failure(self):
        with (
            patch.object(HelpManager, "get_manual_path", return_value=Path("manual.html")),
            patch("ui.utils.system.open_with_system", return_value=False),
            patch("ui.dialogs.messages.show_message") as message,
        ):
            self.assertFalse(HelpManager.open_user_manual(None))
        message.assert_called_once()


if __name__ == "__main__":
    unittest.main()
