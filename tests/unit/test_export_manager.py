"""
Unit tests for ExportManager (CSV export)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest

from ui.managers.export import ExportManager


class TestExportManager(unittest.TestCase):
    def test_export_to_csv(self):
        data = [{"Nom": "Dupont", "Ville": "Bruxelles", "Cotisation": 25.0}, {"Nom": "Martin", "Ville": "Liège", "Cotisation": 30.0}]
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f_path = f.name

        try:
            ok = ExportManager.export_to_csv(None, data, f_path)
            self.assertTrue(ok)
            self.assertTrue(os.path.exists(f_path))
            self.assertGreater(os.path.getsize(f_path), 0)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)


if __name__ == "__main__":
    unittest.main()
