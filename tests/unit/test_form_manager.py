"""
Tests unitaires pour le sous-système FormManager (ui/managers/form.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from ui.qt_compat import QT_AVAILABLE, QLineEdit, QLabel, QPushButton
from ui.managers import FormManager, FormValidator

class TestFormManager(unittest.TestCase):

    def test_form_validator_creation(self):
        validator = FormManager.create_form_validator(None)
        self.assertIsInstance(validator, FormValidator)
        self.assertTrue(validator.is_valid())

    def test_validation_functions_exist(self):
        self.assertTrue(hasattr(FormManager, 'validate_iban_field'))
        self.assertTrue(hasattr(FormManager, 'validate_bce_field'))
        self.assertTrue(hasattr(FormManager, 'validate_email_field'))
        self.assertTrue(hasattr(FormManager, 'validate_date_field'))
        self.assertTrue(hasattr(FormManager, 'validate_postal_code_field'))
        self.assertTrue(hasattr(FormManager, 'validate_amount_field'))

if __name__ == '__main__':
    unittest.main()
