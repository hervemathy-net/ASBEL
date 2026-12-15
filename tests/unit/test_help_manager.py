"""
Tests unitaires pour le HelpManager (ui/managers/help.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
