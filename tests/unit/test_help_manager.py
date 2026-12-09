"""
Tests unitaires pour le HelpManager (ui/managers/help.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.managers import HELP_TOPICS, HelpManager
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

    def test_create_help_button(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        btn = HelpManager.create_help_button(None, topic_key="ipm", text="Aide IPM")
        self.assertIsInstance(btn, QPushButton)
        self.assertEqual(btn.text(), "Aide IPM")

if __name__ == '__main__':
    unittest.main()
