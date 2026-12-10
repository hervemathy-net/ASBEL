"""
FormManager — Reactive visual validation and safe input of forms
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime

from core.utils.validators import (
    validate_belgian_iban,
    validate_cbe_number,
    validate_email,
    validate_postal_code,
)
from ui.managers.theme import ThemeManager
from ui.qt_compat import QLabel, QLineEdit, QPushButton


class FormValidator:
    """
    Reactive validator of a group of fields (a whole form).
    A submit button can be bound to it: it is enabled only when
    every required field of the form is valid.
    """

    def __init__(self, submit_button: QPushButton | None = None):
        self.submit_button = submit_button
        self.fields = []

    def add_field(self, widget, check_callback, feedback_label: QLabel | None = None, required: bool = True):
        """
        Register a field and validate it each time its value changes.

        Args:
            widget: The input widget (line edit, combo box or spin box).
            check_callback: Called with the text of the field; returns a bool, or a (bool, message) tuple.
            feedback_label: Label showing the validation message.
            required: When False, an empty field is valid.

        Returns:
            The validate function, which can be called to force a new validation.
        """
        field_info = {"widget": widget, "check_callback": check_callback, "label": feedback_label, "required": required, "is_valid": not required}
        self.fields.append(field_info)

        def validate(*args):
            text = ""
            # A spin box is read through value(): its text() carries the prefix and suffix ("12,50 €").
            if hasattr(widget, "value") and callable(widget.value):
                text = str(widget.value())
            elif hasattr(widget, "text") and callable(widget.text):
                text = widget.text().strip()
            elif hasattr(widget, "currentText") and callable(widget.currentText):
                text = widget.currentText().strip()

            if not text and not required:
                field_info["is_valid"] = True
                if feedback_label:
                    feedback_label.setText("")
                if hasattr(widget, "setStyleSheet"):
                    widget.setStyleSheet("")
                self.update_submit_button()
                return True

            is_valid, msg = True, ""
            if callable(check_callback):
                res = check_callback(text)
                if isinstance(res, tuple) and len(res) == 2:
                    is_valid, msg = res[0], res[1]
                else:
                    is_valid = bool(res)

            field_info["is_valid"] = is_valid

            cur_theme = getattr(ThemeManager, "current_theme", "light")
            colors = ThemeManager.get_theme_colors(cur_theme)

            if is_valid:
                if feedback_label:
                    feedback_label.setText(f"<font color='{colors['accent']}'>✓ {msg or 'Valide'}</font>")
                if hasattr(widget, "setStyleSheet"):
                    widget.setStyleSheet(f"border: 1.5px solid {colors['accent']} !important;")
            else:
                if feedback_label:
                    feedback_label.setText(f"<font color='{colors['danger_bg']}'>✗ {msg or 'Invalide'}</font>")
                if hasattr(widget, "setStyleSheet"):
                    widget.setStyleSheet("border: 1.5px solid #dc2626 !important;")

            self.update_submit_button()
            return is_valid

        if hasattr(widget, "textChanged"):
            widget.textChanged.connect(validate)
        elif hasattr(widget, "currentTextChanged"):
            widget.currentTextChanged.connect(validate)
        elif hasattr(widget, "valueChanged"):
            widget.valueChanged.connect(validate)

        validate()
        return validate

    def update_submit_button(self):
        """Enable the submit button only when every field is valid."""
        if self.submit_button and hasattr(self.submit_button, "setEnabled"):
            all_ok = all(f["is_valid"] for f in self.fields)
            self.submit_button.setEnabled(all_ok)

    def is_valid(self) -> bool:
        """Return True when every field of the form is valid."""
        return all(f["is_valid"] for f in self.fields)


class FormManager:
    """
    Centralized manager of the input, the reactive visual validation and the binding of forms.
    """

    @staticmethod
    def create_form_validator(submit_button: QPushButton | None = None) -> FormValidator:
        """Create a validator of a whole form, bound to an optional submit button."""
        return FormValidator(submit_button=submit_button)

    @staticmethod
    def setup_field_validation(widget, check_callback, feedback_label: QLabel | None = None, required: bool = True):
        """Validate a single field with a custom check. See ``FormValidator.add_field``."""
        validator = FormValidator()
        return validator.add_field(widget, check_callback, feedback_label, required=required)

    @staticmethod
    def validate_iban_field(widget: QLineEdit, feedback_label: QLabel | None = None, required: bool = True):
        """Validate a field as a Belgian IBAN."""

        def check_iban(val):
            ok = validate_belgian_iban(val)
            return ok, "IBAN valide" if ok else "Format IBAN belge invalide (ex. BE68...)"

        return FormManager.setup_field_validation(widget, check_iban, feedback_label, required=required)

    @staticmethod
    def validate_cbe_field(widget: QLineEdit, feedback_label: QLabel | None = None, required: bool = True):
        """Validate a field as an enterprise number of the CBE (BCE)."""

        def check_cbe(val):
            ok = validate_cbe_number(val)
            return ok, "Numéro BCE valide" if ok else "Numéro BCE invalide (ex. 0123.456.789)"

        return FormManager.setup_field_validation(widget, check_cbe, feedback_label, required=required)

    @staticmethod
    def validate_email_field(widget: QLineEdit, feedback_label: QLabel | None = None, required: bool = True):
        """Validate a field as an e-mail address."""

        def check_email(val):
            ok = validate_email(val)
            return ok, "Adresse e-mail valide" if ok else "Format e-mail invalide"

        return FormManager.setup_field_validation(widget, check_email, feedback_label, required=required)

    @staticmethod
    def validate_date_field(widget: QLineEdit, feedback_label: QLabel | None = None, required: bool = True):
        """Validate a field as an ISO date (YYYY-MM-DD)."""

        def check_date(val):
            try:
                datetime.datetime.strptime(val, "%Y-%m-%d")
                return True, "Date valide (AAAA-MM-JJ)"
            except Exception:
                return False, "Format date invalide (AAAA-MM-JJ)"

        return FormManager.setup_field_validation(widget, check_date, feedback_label, required=required)

    @staticmethod
    def validate_postal_code_field(widget: QLineEdit, feedback_label: QLabel | None = None, required: bool = True):
        """Validate a field as a Belgian postal code."""

        def check_postal(val):
            ok = validate_postal_code(val)
            return ok, "Code postal belge valide" if ok else "Code postal invalide (1000..9999)"

        return FormManager.setup_field_validation(widget, check_postal, feedback_label, required=required)

    @staticmethod
    def validate_amount_field(widget, feedback_label: QLabel | None = None, min_amount: float = 0.01, required: bool = True):
        """Validate a field (line edit or spin box) as an amount of at least ``min_amount``."""

        def check_amount(val):
            try:
                v = float(str(val).replace(",", "."))
                ok = v >= min_amount
                return ok, f"Montant valide ({v:.2f} €)" if ok else f"Montant supérieur ou égal à {min_amount:.2f} € requis"
            except Exception:
                return False, "Montant numérique invalide"

        return FormManager.setup_field_validation(widget, check_amount, feedback_label, required=required)
