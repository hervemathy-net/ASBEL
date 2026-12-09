"""
Tests unitaires pour la fonctionnalité Drag et Drop de MaterialTable.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.components.material_table import MaterialTable
from ui.qt_compat import QT_AVAILABLE, QApplication


class TestDragDrop(unittest.TestCase):
    def test_material_table_accepts_drops(self):
        if not QT_AVAILABLE:
            return
        app = QApplication.instance() or QApplication([])
        tbl = MaterialTable(["Col1", "Col2"])
        self.assertTrue(tbl.acceptDrops(), "MaterialTable doit accepter le glisser-déposer (setAcceptDrops(True))")
        self.assertTrue(hasattr(tbl, "set_file_drop_callback"), "MaterialTable doit posséder la méthode set_file_drop_callback")

        cb_called = [False]

        def dummy_cb(file_paths):
            cb_called[0] = True

        tbl.set_file_drop_callback(dummy_cb)
        self.assertEqual(tbl._file_drop_callback, dummy_cb)


if __name__ == "__main__":
    unittest.main()
