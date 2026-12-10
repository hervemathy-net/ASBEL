"""
Unit tests for the SEPA QR Code generator.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.sepa.qr_generator import PureQRCode, generate_sepa_qr

# Fixed fictitious data: the tests must be deterministic.
TEST_IBAN = "BE68 0012 3456 7803"
TEST_NAME = "École ASBL"


class TestSEPA(unittest.TestCase):
    def test_sepa_payload(self):
        sepa = generate_sepa_qr(TEST_IBAN, TEST_NAME, 50.0, "Cotisation 2026")
        self.assertIn("BE68001234567803", sepa["payload"])

    def test_payload_format_epc(self):
        """The payload follows the EPC structure: service tag, version, IBAN without spaces, amount."""
        sepa = generate_sepa_qr(TEST_IBAN, TEST_NAME, 50.0, "Cotisation 2026")
        lines = sepa["payload"].split("\n")
        self.assertEqual(lines[0], "BCD")
        self.assertEqual(lines[1], "002")
        self.assertEqual(lines[3], "SCT")
        self.assertEqual(lines[5], "Ecole ASBL")  # accent removed
        self.assertEqual(lines[6], "BE68001234567803")
        self.assertEqual(lines[7], "EUR50.00")
        self.assertEqual(lines[9], "")  # no structured reference
        self.assertEqual(lines[10], "Cotisation 2026")  # free-text reference

    def test_structured_reference(self):
        """A structured reference (VCS) is placed in its dedicated field."""
        vcs = "+++202/6000/00125+++"
        sepa = generate_sepa_qr(TEST_IBAN, TEST_NAME, 12.5, vcs)
        lines = sepa["payload"].split("\n")
        self.assertEqual(lines[7], "EUR12.50")
        self.assertEqual(lines[9], vcs)
        self.assertEqual(lines[10], "")

    def test_zero_amount_replaced_by_one_cent(self):
        """A zero amount is replaced by EUR0.01 (the EPC format requires a positive amount)."""
        sepa = generate_sepa_qr(TEST_IBAN, TEST_NAME, 0.0, "Don libre")
        self.assertEqual(sepa["amount_text"], "EUR0.01")

    def test_square_matrix_and_finder_patterns(self):
        """The matrix is square (size 21 + 4 x (version - 1)) and carries the 3 finder patterns."""
        matrix = generate_sepa_qr(TEST_IBAN, TEST_NAME, 50.0, "Cotisation 2026")["matrix"]
        size = len(matrix)
        self.assertGreaterEqual(size, 21)
        self.assertEqual((size - 21) % 4, 0)
        for row in matrix:
            self.assertEqual(len(row), size)

        # No cell may remain undetermined (None)
        self.assertTrue(all(cell is not None for row in matrix for cell in row))

        # Corners of the finder patterns: top-left, top-right, bottom-left
        for r, c in [(0, 0), (0, size - 7), (size - 7, 0)]:
            self.assertTrue(matrix[r][c])  # corner of the outer square
            self.assertTrue(matrix[r + 3][c + 3])  # center of the pattern
            self.assertFalse(matrix[r + 1][c + 1])  # light inner ring

    def test_deterministic_generation(self):
        """Two calls with the same data produce exactly the same matrix."""
        m1 = generate_sepa_qr(TEST_IBAN, TEST_NAME, 50.0, "Cotisation 2026")["matrix"]
        m2 = generate_sepa_qr(TEST_IBAN, TEST_NAME, 50.0, "Cotisation 2026")["matrix"]
        self.assertEqual(m1, m2)

    def test_different_data_gives_different_matrices(self):
        """Different data gives a different matrix."""
        m1 = generate_sepa_qr(TEST_IBAN, TEST_NAME, 50.0, "Cotisation 2026")["matrix"]
        m2 = generate_sepa_qr(TEST_IBAN, TEST_NAME, 75.0, "Cotisation 2026")["matrix"]
        self.assertNotEqual(m1, m2)

    def test_encode_text_minimal_version(self):
        """A short text fits in version 1 (21 x 21 matrix)."""
        matrix = PureQRCode.encode_text("ASBEL", ecc="M")
        self.assertEqual(len(matrix), 21)


if __name__ == "__main__":
    unittest.main()
