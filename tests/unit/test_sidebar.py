"""
Tests unitaires pour le SidebarManager (Gestionnaire de navigation latérale).
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.managers.sidebar import SidebarManager
from ui.qt_compat import QT_AVAILABLE, QApplication, QScrollArea


class TestSidebarManager(unittest.TestCase):
    def setUp(self):
        if QT_AVAILABLE and hasattr(QApplication, "instance"):
            try:
                self.app = QApplication.instance() or QApplication([])
            except Exception:
                self.app = None

    def test_sidebar_manager_creation_and_toggle(self):
        dummy_modules = [
            ("dashboard", "layout-grid", "Tableau de Bord", None),
            ("journal", "book-open", "Livre-Journal", None),
        ]
        selected_idx = [None]

        def on_select(idx):
            selected_idx[0] = idx

        sidebar = SidebarManager(None, dummy_modules, on_select)

        self.assertIsInstance(sidebar.get_widget(), QScrollArea)
        self.assertEqual(len(sidebar.buttons), 2)
        self.assertFalse(sidebar.collapsed)

        # Sélectionner le module 1
        sidebar.select_module(1)
        self.assertEqual(sidebar.current_index, 1)
        self.assertEqual(selected_idx[0], 1)

        # Réduire la barre latérale
        sidebar.toggle_collapse()
        self.assertTrue(sidebar.collapsed)

        # Développer la barre latérale
        sidebar.toggle_collapse()
        self.assertFalse(sidebar.collapsed)


if __name__ == "__main__":
    unittest.main()
