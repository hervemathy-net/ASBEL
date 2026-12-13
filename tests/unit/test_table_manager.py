"""
Tests unitaires pour le sous-système TableManager (ui/components/table_manager.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.managers.table import TableManager
from ui.qt_compat import QT_AVAILABLE, QTableWidgetItem


class TestTableManager(unittest.TestCase):
    def test_format_cell_item(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        item = TableManager.format_cell_item("Test String", align="center", tooltip="Aide")
        self.assertIsInstance(item, QTableWidgetItem)
        self.assertEqual(item.text(), "Test String")
        self.assertEqual(item.toolTip(), "Aide")

    def test_format_amount_item(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        item_pos = TableManager.format_amount_item(1250.50, show_sign=True)
        self.assertIsInstance(item_pos, QTableWidgetItem)
        self.assertEqual(item_pos.text(), "+1 250,50 €")

        item_neg = TableManager.format_amount_item(-42.10)
        self.assertEqual(item_neg.text(), "-42,10 €")

    def test_format_status_item(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        item = TableManager.format_status_item("Effectuée / Conforme")
        self.assertEqual(item.text(), "Effectuée / Conforme")


if __name__ == "__main__":
    unittest.main()
