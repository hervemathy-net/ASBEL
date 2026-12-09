"""
Tests unitaires pour le sous-système PrintManager (ui/managers/print.py).
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from ui.qt_compat import QT_AVAILABLE
from ui.managers import PrintManager

class TestPrintManager(unittest.TestCase):

    def test_export_and_preview_report_dry_run(self):
        content = "=== RAPPORT DE TEST ASB€L ==="
        result_path = PrintManager.export_and_preview_report(None, "Rapport Test", "test_report.txt", content)
        self.assertTrue(bool(result_path))

    def test_preview_pdf_non_existent(self):
        res = PrintManager.preview_pdf(None, "/path/that/does/not/exist.pdf")
        self.assertFalse(res)

if __name__ == '__main__':
    unittest.main()
