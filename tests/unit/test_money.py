"""
Unit tests for the conversion of amounts to Decimal.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal

from core.utils.money import quantize_money, to_decimal, to_money


class TestMoney(unittest.TestCase):
    def test_empty_values_give_zero(self):
        self.assertEqual(to_money(None), Decimal("0.00"))
        self.assertEqual(to_money(""), Decimal("0.00"))
        self.assertEqual(to_money(0), Decimal("0.00"))

    def test_result_is_decimal_with_two_decimals(self):
        result = to_money(12.5)
        self.assertIsInstance(result, Decimal)
        self.assertEqual(str(result), "12.50")

    def test_round_half_up(self):
        self.assertEqual(to_money("2.675"), Decimal("2.68"))
        self.assertEqual(to_money("2.674"), Decimal("2.67"))

    def test_float_noise_is_removed(self):
        self.assertEqual(to_money(0.1 + 0.2), Decimal("0.30"))

    def test_numeric_string(self):
        self.assertEqual(to_money("1000"), Decimal("1000.00"))

    def test_to_decimal_is_exact_and_tolerant(self):
        self.assertEqual(to_decimal("0.0015"), Decimal("0.0015"))
        self.assertEqual(to_decimal(41.48), Decimal("41.48"))
        self.assertEqual(to_decimal(None), Decimal(0))
        self.assertEqual(to_decimal(""), Decimal(0))
        self.assertEqual(to_decimal("abc"), Decimal(0))

    def test_quantize_money_rounds_half_up(self):
        self.assertEqual(quantize_money(Decimal("2.675")), Decimal("2.68"))
        self.assertEqual(str(quantize_money(Decimal("3"))), "3.00")


if __name__ == "__main__":
    unittest.main()
