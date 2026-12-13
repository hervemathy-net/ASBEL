"""
Tests unitaires pour le sous-système DialogManager (ui/components/dialog_manager.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.managers.dialog import DialogManager
from ui.qt_compat import QT_AVAILABLE, QDialog, QFileDialog


class TestDialogManager(unittest.TestCase):
    def test_create_dialog_instance(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        dlg = DialogManager.create_dialog(None, "Titre de Test", min_width=500)
        self.assertIsInstance(dlg, QDialog, "create_dialog doit renvoyer une instance QDialog")
        self.assertEqual(dlg.windowTitle(), "ASB€L — Titre de Test")
        self.assertEqual(dlg.minimumWidth(), 500)

    def test_configure_file_dialog(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        dlg = QFileDialog(None, "Test", "", "*")
        DialogManager.configure_file_dialog(dlg)
        self.assertTrue(dlg is not None)


if __name__ == "__main__":
    unittest.main()
