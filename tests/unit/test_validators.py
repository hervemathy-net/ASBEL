"""
Unit tests for the Belgian data validators (core/utils/validators.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.utils.validators import (
    validate_belgian_iban,
    validate_cbe_number,
    validate_email,
    validate_nrn,
    validate_postal_code,
    validate_structured_communication,
)


class TestValidators(unittest.TestCase):
    def test_cbe_validation(self):
        self.assertTrue(validate_cbe_number("0909337584"))
        self.assertTrue(validate_cbe_number("0460.172.354"))
        self.assertTrue(validate_cbe_number("460.172.354"))
        self.assertFalse(validate_cbe_number("0909337513"))
        self.assertFalse(validate_cbe_number("1234567890"))

    def test_iban_validation(self):
        self.assertTrue(validate_belgian_iban("BE68 0012 3456 7803"))
        self.assertFalse(validate_belgian_iban("BE00 0000 0000 0000"))

    def test_structured_communication(self):
        self.assertTrue(validate_structured_communication("+++101/2345/67837+++"))
        self.assertFalse(validate_structured_communication("+++123/4567/89000+++"))

    def test_nrn_validation(self):
        self.assertTrue(validate_nrn("85.04.12-123.69"))
        self.assertTrue(validate_nrn("05.01.01-001.13"))
        self.assertFalse(validate_nrn("85.04.12-123.28"))
        self.assertFalse(validate_nrn("00.00.00-000.00"))

    def test_email_and_postal_code(self):
        self.assertTrue(validate_email("herve.mathy@asbel.be"))
        self.assertFalse(validate_email("adresse.invalide"))
        self.assertTrue(validate_postal_code("1000"))
        self.assertFalse(validate_postal_code("123"))


if __name__ == "__main__":
    unittest.main()
