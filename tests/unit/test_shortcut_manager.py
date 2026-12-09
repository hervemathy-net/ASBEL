"""
Tests unitaires pour le ShortcutManager (ui/managers/shortcut.py).
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.managers.shortcut import ShortcutManager


class TestShortcutManager(unittest.TestCase):

    def setUp(self):
        ShortcutManager.clear_registry()

    def test_register_shortcut(self):
        called = [False]
        def dummy_cb():
            called[0] = True

        ShortcutManager.register_shortcut(
            parent_widget=None,
            key_sequence="Ctrl+S",
            callback=dummy_cb,
            description="Enregistrer l'exercice",
            category="Test"
        )

        shortcuts = ShortcutManager.get_registered_shortcuts()
        self.assertEqual(len(shortcuts), 1)
        self.assertEqual(shortcuts[0]["key"], "Ctrl+S")
        self.assertEqual(shortcuts[0]["description"], "Enregistrer l'exercice")
        self.assertEqual(shortcuts[0]["category"], "Test")

        # Test execution of callback
        shortcuts[0]["callback"]()
        self.assertTrue(called[0])

    def test_setup_window_shortcuts_mock(self):
        class DummyWindow:
            def __init__(self):
                self.saved = False
                self.opened = False
            def enregistrer_exercice(self):
                self.saved = True
            def ouvrir_exercice(self):
                self.opened = True
            def creer_nouvel_exercice(self):
                pass
            def switch_view(self, idx):
                pass

        win = DummyWindow()
        ShortcutManager.setup_window_shortcuts(win)

        shortcuts = ShortcutManager.get_registered_shortcuts()
        self.assertGreater(len(shortcuts), 5)

        # Check registered categories
        categories = {s["category"] for s in shortcuts}
        self.assertIn("Exercice Comptable", categories)
        self.assertIn("Navigation Modules", categories)
        self.assertIn("Aide", categories)

if __name__ == '__main__':
    unittest.main()
