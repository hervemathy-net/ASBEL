"""
Unit tests for the regulatory calculators (VAT franchise, heritage tax).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.calculators.regulatory import HeritageTaxCalculator, VATCalculator


class TestCalculators(unittest.TestCase):
    def test_vat_calculator(self):
        self.assertFalse(VATCalculator.check_threshold(15000)["exceeded"])
        self.assertTrue(VATCalculator.check_threshold(30000)["exceeded"])

    def test_heritage_tax_calculator(self):
        self.assertTrue(HeritageTaxCalculator.calculate_tax(40000)["is_exempt"])
        self.assertTrue(HeritageTaxCalculator.calculate_tax(50000)["is_exempt"])
        self.assertFalse(HeritageTaxCalculator.calculate_tax(100000)["is_exempt"])
        self.assertEqual(HeritageTaxCalculator.calculate_tax(100000)["tax_due"], 75.0)
        self.assertEqual(HeritageTaxCalculator.calculate_tax(300000)["tax_due"], 450.0)
        self.assertEqual(HeritageTaxCalculator.calculate_tax(600000)["tax_due"], 1500.0)


if __name__ == "__main__":
    unittest.main()
