"""
FormManager — Gestionnaire de Formulaires, Validation Visuelle Réactive et Saisie Sécurisée
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re, datetime
from ui.qt_compat import QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QFormLayout, QLabel, QPushButton, QT_AVAILABLE
from ui.managers.theme import ThemeManager

class FormValidator:
    """
    Gestionnaire réactif de groupe de champs (formulaire complet).
    Permet de lier un bouton de validation qui ne s'active que lorsque
    tous les champs obligatoires du formulaire sont valides.
    """
    def __init__(self, submit_button: QPushButton = None):
        self.submit_button = submit_button
        self.fields = []

    def add_field(self, widget, check_callback, feedback_label: QLabel = None, required: bool = True):
        field_info = {
            'widget': widget,
            'check_callback': check_callback,
            'label': feedback_label,
            'required': required,
            'is_valid': not required
        }
        self.fields.append(field_info)

        def validate(*args):
            text = ""
            if hasattr(widget, "text") and callable(widget.text):
                text = widget.text().strip()
            elif hasattr(widget, "currentText") and callable(widget.currentText):
                text = widget.currentText().strip()
            elif hasattr(widget, "value") and callable(widget.value):
                text = str(widget.value())

            if not text and not required:
                field_info['is_valid'] = True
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

            field_info['is_valid'] = is_valid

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
        if self.submit_button and hasattr(self.submit_button, "setEnabled"):
            all_ok = all(f['is_valid'] for f in self.fields)
            self.submit_button.setEnabled(all_ok)

    def is_valid(self) -> bool:
        return all(f['is_valid'] for f in self.fields)


class FormManager:
    """
    Gestionnaire centralisé de saisie, validation visuelle réactive et liaison de formulaires.
    """

    @staticmethod
    def create_form_validator(submit_button: QPushButton = None) -> FormValidator:
        return FormValidator(submit_button=submit_button)

    @staticmethod
    def setup_field_validation(widget, check_callback, feedback_label: QLabel = None, required: bool = True):
        validator = FormValidator()
        return validator.add_field(widget, check_callback, feedback_label, required=required)

    @staticmethod
    def validate_iban_field(widget: QLineEdit, feedback_label: QLabel = None, required: bool = True):
        from core.utils.validators import valider_iban_belge
        def check_iban(val):
            ok = valider_iban_belge(val)
            return ok, "IBAN valide" if ok else "Format IBAN belge invalide (ex. BE68...)"
        return FormManager.setup_field_validation(widget, check_iban, feedback_label, required=required)

    @staticmethod
    def validate_bce_field(widget: QLineEdit, feedback_label: QLabel = None, required: bool = True):
        from core.utils.validators import valider_bce
        def check_bce(val):
            ok = valider_bce(val)
            return ok, "Numéro BCE valide" if ok else "Numéro BCE invalide (ex. 0123.456.789)"
        return FormManager.setup_field_validation(widget, check_bce, feedback_label, required=required)

    @staticmethod
    def validate_email_field(widget: QLineEdit, feedback_label: QLabel = None, required: bool = True):
        from core.utils.validators import valider_email
        def check_email(val):
            ok = valider_email(val)
            return ok, "Adresse e-mail valide" if ok else "Format e-mail invalide"
        return FormManager.setup_field_validation(widget, check_email, feedback_label, required=required)

    @staticmethod
    def validate_date_field(widget: QLineEdit, feedback_label: QLabel = None, required: bool = True):
        def check_date(val):
            try:
                datetime.datetime.strptime(val, "%Y-%m-%d")
                return True, "Date valide (AAAA-MM-JJ)"
            except Exception:
                return False, "Format date invalide (AAAA-MM-JJ)"
        return FormManager.setup_field_validation(widget, check_date, feedback_label, required=required)

    @staticmethod
    def validate_postal_code_field(widget: QLineEdit, feedback_label: QLabel = None, required: bool = True):
        from core.utils.validators import valider_code_postal
        def check_postal(val):
            ok = valider_code_postal(val)
            return ok, "Code postal belge valide" if ok else "Code postal invalide (1000..9999)"
        return FormManager.setup_field_validation(widget, check_postal, feedback_label, required=required)

    @staticmethod
    def validate_amount_field(widget, feedback_label: QLabel = None, min_amount: float = 0.01, required: bool = True):
        def check_amount(val):
            try:
                v = float(str(val).replace(",", "."))
                ok = v >= min_amount
                return ok, f"Montant valide ({v:.2f} €)" if ok else f"Montant supérieur ou égal à {min_amount:.2f} € requis"
            except Exception:
                return False, "Montant numérique invalide"
        return FormManager.setup_field_validation(widget, check_amount, feedback_label, required=required)
