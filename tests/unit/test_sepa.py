"""
Tests unitaires pour le générateur de QR Code SEPA.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.sepa.qr_generator import generer_sepa_qr


class TestSEPA(unittest.TestCase):
    def test_sepa_payload(self):
        sepa = generer_sepa_qr("BE68 0012 3456 7803", "École ASBL", 50.0, "Cotisation 2026")
        self.assertIn("BE68001234567803", sepa["payload"])


if __name__ == "__main__":
    unittest.main()
