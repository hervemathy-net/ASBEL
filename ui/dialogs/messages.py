"""
Messages and interactive dialogs — Message boxes, confirmations, prompts and file picker
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import os

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.formatters import filter_import_duplicates
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.icons import get_icon
from ui.qt_compat import (
    QT_AVAILABLE,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPixmap,
    QSpinBox,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon, get_asset_path

# Lucide icon and color of each message type (no text emoji, see CONVENTIONS.md).
_MSG_ICONS = {
    "info": ("search", "#0284c7"),
    "success": ("check", "#059669"),
    "warning": ("calendar", "#d97706"),
    "error": ("cancel", "#dc2626"),
}


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in messages.py: {err}")


def _get_valid_parent_widget(parent):
    """Return the widget to use as the parent of a Qt dialog (the parent itself or its window), or None."""
    if not QT_AVAILABLE or parent is None:
        return None
    try:
        if isinstance(parent, QWidget):
            return parent
        if hasattr(parent, "window") and callable(parent.window):
            win = parent.window()
            if isinstance(win, QWidget):
                return win
    except Exception as err:
        _log_ignored(err)
    return None


def _message_icon(msg_type: str):
    """Return a ``QLabel`` holding the vector icon of a message type, or None when it cannot be built."""
    name, color = _MSG_ICONS.get(msg_type, _MSG_ICONS["info"])
    icon = get_icon(name, color_hex=color, size=22)
    if icon and hasattr(icon, "pixmap"):
        pix = icon.pixmap(22, 22)
        if not pix.isNull():
            label = QLabel()
            label.setPixmap(pix)
            label.setStyleSheet("background: transparent;")
            return label
    return None


def show_message(parent, title: str, message: str, type_msg: str = "info"):
    """
    Show a styled, blocking message box.

    Args:
        parent: Parent widget (or any object exposing ``window()``).
        title: Title of the message.
        message: Text of the message (HTML allowed).
        type_msg: ``info``, ``success``, ``warning`` or ``error`` (selects the icon).
    """
    if not QT_AVAILABLE:
        SessionManager.get_logger().warning(f"Message not shown, Qt is not available: [{title}] {message}")
        return

    dlg = DialogManager.create_dialog(parent, title, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lay = QHBoxLayout()
    hdr_lay.setSpacing(8)
    icon_label = _message_icon(type_msg)
    if icon_label is not None:
        hdr_lay.addWidget(icon_label)
    hdr_lbl = QLabel(f"<b>{title}</b>")
    hdr_lbl.setObjectName("viewTitle")
    hdr_lay.addWidget(hdr_lbl, 1)
    lay.addLayout(hdr_lay)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    msg_lbl.setStyleSheet("font-size: 12.5px; line-height: 1.4;")
    lay.addWidget(msg_lbl)

    btn_ok = create_button(I18nManager.tr("ok"), role="primary", icon="check", on_click=dlg.accept)
    lay.addWidget(btn_ok)

    dlg.exec()


def ask_confirmation(parent, title: str, message: str) -> bool:
    """
    Show a yes / no confirmation dialog.

    Args:
        parent: Parent widget.
        title: Title of the dialog.
        message: Question (HTML allowed).

    Returns:
        True when the user confirms (always True when Qt is not available).
    """
    if not QT_AVAILABLE:
        return True

    dlg = DialogManager.create_dialog(parent, title, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lbl = QLabel(f"<b>{title}</b>")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    msg_lbl.setStyleSheet("font-size: 12.5px; line-height: 1.4;")
    lay.addWidget(msg_lbl)

    btn_lay = QHBoxLayout()
    btn_yes = create_button(I18nManager.tr("yes"), role="primary", icon="check", on_click=dlg.accept)
    btn_no = create_button(I18nManager.tr("no"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_yes)
    btn_lay.addWidget(btn_no)
    lay.addLayout(btn_lay)

    return dlg.exec() == QDialog.Accepted


def ask_text(parent, title: str, message: str, default_value: str = "") -> tuple[str, bool]:
    """
    Show a single-line text prompt.

    Args:
        parent: Parent widget.
        title: Title of the dialog.
        message: Text shown above the input field.
        default_value: Initial content of the field.

    Returns:
        A tuple ``(text, accepted)``; the text is stripped.
    """
    if not QT_AVAILABLE:
        return default_value, True

    dlg = DialogManager.create_dialog(parent, title, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lbl = QLabel(f"<b>{title}</b>")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    lay.addWidget(msg_lbl)

    txt_input = QLineEdit(default_value)
    lay.addWidget(txt_input)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("confirm"), role="primary", icon="check", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_ok)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    accepted = dlg.exec() == QDialog.Accepted
    return txt_input.text().strip(), accepted


def ask_number(parent, title: str, message: str, min_val: int = 2000, max_val: int = 2100, default_val: int = 2026) -> tuple[int, bool]:
    """
    Show an integer prompt (spin box).

    Args:
        parent: Parent widget.
        title: Title of the dialog.
        message: Text shown above the spin box.
        min_val: Smallest accepted value.
        max_val: Largest accepted value.
        default_val: Initial value.

    Returns:
        A tuple ``(number, accepted)``.
    """
    if not QT_AVAILABLE:
        return default_val, True

    dlg = DialogManager.create_dialog(parent, title, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lbl = QLabel(f"<b>{title}</b>")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    lay.addWidget(msg_lbl)

    spin = QSpinBox()
    spin.setRange(min_val, max_val)
    spin.setValue(default_val)
    lay.addWidget(spin)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("confirm"), role="primary", icon="check", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_ok)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    accepted = dlg.exec() == QDialog.Accepted
    return spin.value(), accepted


def ask_file_path(parent_widget, title: str, filter_str: str | None = None, mode: str = "open", default_name: str = "") -> str:
    """
    Open a non-native Qt file picker, fully styled by the QSS of the active theme and translated into the active language.

    Replaces ``QFileDialog.getOpenFileName`` and ``QFileDialog.getSaveFileName``.

    Args:
        parent_widget: Parent widget.
        title: Title of the dialog, prefixed with "ASB€L — ".
        filter_str: Qt file filter (e.g. ``"PDF files (*.pdf)"``); the fiscal year container filter when omitted.
        mode: ``open`` to pick an existing file, ``save`` to choose where to write one.
        default_name: Suggested file name in save mode.

    Returns:
        The selected path, or an empty string when the dialog is cancelled.
    """
    if not QT_AVAILABLE:
        return default_name

    filter_str = filter_str or I18nManager.tr("da_container_filter")
    parent = _get_valid_parent_widget(parent_widget)
    dlg = QFileDialog(parent, f"ASB€L — {title}", "", filter_str)

    if hasattr(QFileDialog, "Option") and hasattr(QFileDialog.Option, "DontUseNativeDialog"):
        dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    elif hasattr(QFileDialog, "DontUseNativeDialog"):
        dlg.setOption(QFileDialog.DontUseNativeDialog, True)

    if mode == "save":
        if hasattr(QFileDialog, "AcceptMode") and hasattr(QFileDialog.AcceptMode, "AcceptSave"):
            dlg.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        elif hasattr(QFileDialog, "AcceptSave"):
            dlg.setAcceptMode(QFileDialog.AcceptSave)
        if default_name:
            dlg.selectFile(default_name)
    else:
        if hasattr(QFileDialog, "AcceptMode") and hasattr(QFileDialog.AcceptMode, "AcceptOpen"):
            dlg.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
        elif hasattr(QFileDialog, "AcceptOpen"):
            dlg.setAcceptMode(QFileDialog.AcceptOpen)

    DialogManager.configure_file_dialog(dlg)

    if dlg.exec():
        files = dlg.selectedFiles()
        if files:
            return files[0]
    return ""


def handle_import_duplicates(parent, existing_entries: list[dict], new_entries: list[dict]) -> list[dict]:
    """
    Remove from an import the entries already present in the journal.

    Duplicates are never imported. When some of the entries are duplicates, the user confirms the
    import of the remaining ones; when all of them are, a message says that nothing is imported.

    Args:
        parent: Parent widget of the dialogs.
        existing_entries: Entries already present in the journal.
        new_entries: Freshly imported entries.

    Returns:
        The entries to add to the journal (empty when there is nothing new or the user cancels).
    """
    if not new_entries:
        return []

    non_duplicates, duplicates = filter_import_duplicates(existing_entries, new_entries)

    if not duplicates:
        return list(new_entries)

    if not non_duplicates:
        show_message(
            parent,
            I18nManager.tr("ms_dup_title"),
            I18nManager.tr("ms_dup_all").format(count=len(duplicates)),
            "info",
        )
        return []

    confirmed = ask_confirmation(
        parent,
        I18nManager.tr("ms_dup_title"),
        I18nManager.tr("ms_dup_partial").format(new_count=len(non_duplicates), duplicate_count=len(duplicates)),
    )
    return non_duplicates if confirmed else []


def show_layout_preview_dialog(mode_num: int, parent_dialog=None):
    """
    Show a modal window with the explanatory diagram of an order form layout (``layout_<n>.png``).

    Args:
        mode_num: Layout number, 1 (two forms per A4 landscape page), 2 (one form per landscape page)
            or 3 (one form per A4 page, user file on the front, generated part on the back).
        parent_dialog: Parent dialog.
    """
    file_name = f"layout_{mode_num}.png"
    img_path = get_asset_path(file_name)

    dlg = QDialog(parent_dialog)
    layout_title = I18nManager.tr(f"ms_layout_model_{mode_num}")
    dlg.setWindowTitle(I18nManager.tr("ms_layout_window").format(title=layout_title))
    dlg.resize(720, 540)
    apply_window_icon(dlg)

    v_lay = QVBoxLayout(dlg)
    v_lay.setContentsMargins(18, 16, 18, 16)
    v_lay.setSpacing(12)

    lbl_title = QLabel(I18nManager.tr("ms_layout_header").format(title=layout_title))
    lbl_title.setObjectName("viewTitle")
    lbl_title.setAlignment(Qt.AlignCenter)
    v_lay.addWidget(lbl_title)

    lbl_desc = QLabel(I18nManager.tr("ms_layout_desc"))
    lbl_desc.setObjectName("subText")
    lbl_desc.setAlignment(Qt.AlignCenter)
    v_lay.addWidget(lbl_desc)

    lbl_img = QLabel()
    lbl_img.setAlignment(Qt.AlignCenter)
    lbl_img.setStyleSheet("background: #ffffff; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 8px;")

    if img_path and os.path.exists(img_path):
        pix = QPixmap(img_path)
        if not pix.isNull():
            lbl_img.setPixmap(pix.scaled(660, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            lbl_img.setText(I18nManager.tr("ms_layout_load_failed"))
    else:
        lbl_img.setText(I18nManager.tr("ms_layout_missing").format(name=file_name))

    v_lay.addWidget(lbl_img, 1)

    btn_close = create_button(I18nManager.tr("close"), role="secondary", icon="close", on_click=dlg.accept)
    v_lay.addWidget(btn_close, 0, Qt.AlignCenter)

    dlg.exec()
