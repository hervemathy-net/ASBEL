"""
Password dialogs — Asking the password of an encrypted backup
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from ui.dialogs.messages import show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.qt_compat import QFormLayout, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout
from ui.utils.assets import apply_window_icon

MIN_PASSWORD_LENGTH = 8


def get_password_error(password: str, confirmation: str | None = None) -> str | None:
    """
    Check a typed password.

    Args:
        password: The typed password.
        confirmation: The second typing when a new password is created, None when an existing one is asked.

    Returns:
        None when the password is acceptable, otherwise the translation key of the reason of the refusal.
    """
    if not password:
        return "pw_empty"
    if confirmation is None:
        return None
    if len(password) < MIN_PASSWORD_LENGTH:
        return "pw_too_short"
    if password != confirmation:
        return "pw_mismatch"
    return None


def ask_password(parent, title: str, message: str, confirm: bool = False) -> str | None:
    """
    Ask the user for a password in a modal dialog (the typed characters are hidden).

    Args:
        parent: Parent widget.
        title: Title of the dialog.
        message: Explanation shown above the fields.
        confirm: True to create a new password (typed twice, minimum length), False to enter an existing one.

    Returns:
        The password, or None when the dialog is cancelled.
    """
    dlg = DialogManager.create_dialog(parent, title)
    dlg.setWindowTitle(title)
    dlg.setMinimumHeight(300 if confirm else 250)
    dlg.resize(480, 320 if confirm else 270)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    lbl_message = QLabel(message)
    lbl_message.setWordWrap(True)
    lay.addWidget(lbl_message)

    form = QFormLayout()
    form.setVerticalSpacing(10)
    txt_password = QLineEdit()
    txt_password.setEchoMode(QLineEdit.EchoMode.Password)
    form.addRow(I18nManager.tr("pw_field"), txt_password)
    txt_confirm = None
    if confirm:
        txt_confirm = QLineEdit()
        txt_confirm.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow(I18nManager.tr("pw_field_confirm"), txt_confirm)
    lay.addLayout(form)
    # Keeps the fields clear of the buttons, whatever the height of the dialog
    lay.addSpacing(8)
    lay.addStretch(1)

    result = {"password": None}

    def submit():
        password = txt_password.text()
        error_key = get_password_error(password, txt_confirm.text() if txt_confirm else None)
        if error_key:
            show_message(dlg, title, I18nManager.tr(error_key).format(count=MIN_PASSWORD_LENGTH), "warning")
            return
        result["password"] = password
        dlg.accept()

    txt_password.returnPressed.connect(submit)

    btn_ok = create_button(I18nManager.tr("validate"), role="primary", icon="save", on_click=submit)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_ok, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()
    return result["password"]
