"""
Detail dialogs — Viewer of supporting documents and detail sheets of journal entries and other records
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR
from core.utils.supporting_docs import get_doc_label
from ui.dialogs.campaign_dialogs import ORDER_STATUS_KEYS, get_order_status_label
from ui.dialogs.counter_dialogs import get_payment_mode_label, get_ticket_status_label
from ui.dialogs.member_dialogs import get_dues_status_label, get_role_label
from ui.dialogs.messages import show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.qt_compat import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPixmap,
    QScrollArea,
    Qt,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon
from ui.utils.system import open_with_system

# Values meaning "no supporting document" in the data.
_NO_DOC_VALUES = ["—", "-", "None", "null"]

# Translation key of the title of the detail sheets, per sheet type.
_SHEET_TITLES = {
    "entry": "dt_sheet_entry",
    "member": "dt_sheet_member",
    "sale": "dt_sheet_sale",
    "governance": "dt_sheet_governance",
    "regulatory_tools": "dt_sheet_regulatory",
}

# Translation key of the label of the data keys; any other key is shown title-cased.
_FIELD_LABELS = {
    "entry_id": "dt_field_entry_id",
    "number": "col_number",
    "date": "col_date",
    "counterparty": "col_counterparty",
    "reason": "col_reason",
    "category": "col_subcategory",
    "pcmn_code": "dt_field_pcmn_code",
    "income": "col_income",
    "expense": "col_expense",
    "balance": "col_balance",
    "account": "col_account",
    "note": "col_note",
    "supporting_doc": "dt_field_supporting_doc",
    "name": "dt_field_name",
    "member_type": "mb_col_type",
    "email": "mb_col_email",
    "phone": "mb_col_phone",
    "address": "dt_field_address",
    "admission_date": "dt_field_admission_date",
    "dues_amount": "dt_field_dues_amount",
    "dues_status": "dt_field_dues_status",
    "kind": "dt_field_kind",
    "body": "dt_field_body",
    "file_name": "dt_field_file_name",
    "status": "ld_col_status_short",
    "resolutions": "dt_field_resolutions",
    "ceiling": "dt_field_ceiling",
    "description": "dt_field_description",
    "amount": "col_amount",
    "ref": "cp_col_ref",
    "campaign": "dt_field_campaign",
    "form_status": "dt_field_form_status",
    "items": "dt_field_items",
    "received_amount": "dt_field_received_amount",
    "mode": "ct_col_mode",
}


# Translation key of the label of each stored code of a governance act.
GOVERNANCE_KIND_KEYS = {
    "ago": "gov_kind_ago",
    "age": "gov_kind_age",
    "ca": "gov_kind_ca",
    "bureau": "gov_kind_bureau",
}
GOVERNANCE_STATUS_KEYS = {
    "signed": "gov_status_signed",
    "awaiting_signature": "gov_status_pending",
    "to_publish": "gov_status_publish",
}


def get_governance_kind_label(kind: str) -> str:
    """
    Return the translated label of the kind code of a governance act.

    Args:
        kind: the kind as stored in the act (``ago``, ``age``, ``ca`` or ``bureau``).

    Returns:
        The label in the current language, or the kind itself when it is not a known code.
    """
    key = GOVERNANCE_KIND_KEYS.get(kind)
    return I18nManager.tr(key) if key else kind


def get_governance_status_label(status: str) -> str:
    """
    Return the translated label of the status code of a governance act.

    Args:
        status: the status as stored in the act (``signed``, ``awaiting_signature`` or ``to_publish``).

    Returns:
        The label in the current language, or the status itself when it is not a known code.
    """
    key = GOVERNANCE_STATUS_KEYS.get(status)
    return I18nManager.tr(key) if key else status


def get_status_label(status: str) -> str:
    """
    Return the translated label of a stored order, ticket or governance act status code.

    Other values are returned as stored.

    Args:
        status: the status as stored in the record.

    Returns:
        The label in the current language, or the status itself when it is not a known code.
    """
    if status in ORDER_STATUS_KEYS:
        return get_order_status_label(status)
    if status in GOVERNANCE_STATUS_KEYS:
        return get_governance_status_label(status)
    return get_ticket_status_label(status)


def get_account_label(account: str) -> str:
    """
    Return the translated label of the account code of a journal entry.

    Args:
        account: the account as stored in the entry (``bank`` or ``cash``).

    Returns:
        The label in the current language, or the account itself when it is not a known code.
    """
    if account in ("bank", "cash"):
        return I18nManager.tr(account)
    return account


# Stored values that are codes: function giving their label in the current language.
_VALUE_LABELS = {
    "dues_status": get_dues_status_label,
    "member_type": get_role_label,
    "status": get_status_label,
    "form_status": get_order_status_label,
    "kind": get_governance_kind_label,
    "mode": get_payment_mode_label,
    "account": get_account_label,
    "supporting_doc": get_doc_label,
}


def show_supporting_document(parent_widget, doc_name_or_path: str):
    """
    Find and display the supporting document attached to a journal entry.

    Text files (.txt, .json, .csv, .md, .log) are shown in the dialog, images (.png, .jpg...) as a
    picture; any other document (PDF...) is described and can be opened with the system application.

    Args:
        parent_widget: Parent widget of the dialog.
        doc_name_or_path: File name stored in the entry, or a path.
    """
    if not doc_name_or_path or str(doc_name_or_path).strip() in _NO_DOC_VALUES:
        show_message(parent_widget, I18nManager.tr("dt_doc_title"), I18nManager.tr("dt_doc_none"), "info")
        return

    clean_name = str(doc_name_or_path).strip()
    session_dir = SessionManager.get_session_dir()

    candidates = [
        Path(clean_name),
        session_dir / clean_name,
        session_dir / DOCUMENTS_DIR / clean_name,
        session_dir / DOCUMENTS_DIR / Path(clean_name).name,
        Path(DOCUMENTS_DIR) / clean_name,
        Path(DOCUMENTS_DIR) / Path(clean_name).name,
        Path.cwd() / clean_name,
        Path.cwd() / DOCUMENTS_DIR / clean_name,
    ]

    found_path = None
    for candidate in candidates:
        if candidate.exists() and candidate.is_file():
            found_path = candidate.resolve()
            break

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("dt_doc_dialog").format(name=clean_name))

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(14, 14, 14, 14)
    lay.setSpacing(10)

    hdr_lbl = QLabel(I18nManager.tr("dt_doc_header").format(name=clean_name))
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    if found_path:
        size_kb = found_path.stat().st_size / 1024.0
        meta_lbl = QLabel(I18nManager.tr("dt_doc_meta").format(size=f"{size_kb:.1f}", name=found_path.name))
        meta_lbl.setObjectName("subText")
        lay.addWidget(meta_lbl)

        ext = found_path.suffix.lower()
        if ext in [".png", ".jpg", ".jpeg", ".bmp"]:
            pix = QPixmap(str(found_path))
            if not pix.isNull():
                img_lbl = QLabel()
                img_lbl.setAlignment(Qt.AlignCenter)
                img_lbl.setPixmap(pix.scaled(600, 380, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                lay.addWidget(img_lbl)
        elif ext in [".txt", ".json", ".csv", ".md", ".log"]:
            try:
                with open(found_path, encoding="utf-8", errors="replace") as fp:
                    content = fp.read()
                txt_edit = QTextEdit()
                txt_edit.setObjectName("monoText")  # embedded monospace font (Hack)
                txt_edit.setReadOnly(True)
                txt_edit.setPlainText(content)
                lay.addWidget(txt_edit)
            except Exception as err:
                err_lbl = QLabel(I18nManager.tr("dt_doc_read_failed").format(error=err))
                lay.addWidget(err_lbl)
        else:
            info_lbl = QLabel(I18nManager.tr("dt_doc_binary").format(name=clean_name, format=ext.upper(), size=f"{size_kb:.1f}"))
            info_lbl.setWordWrap(True)
            lay.addWidget(info_lbl)

        btn_open_system = create_button(
            I18nManager.tr("dt_open_button"),
            role="primary",
            icon="view",
            tooltip=I18nManager.tr("dt_open_tooltip"),
        )
        btn_open_system.clicked.connect(lambda: open_with_system(found_path))
        lay.addWidget(btn_open_system)
    else:
        warn_lbl = QLabel(I18nManager.tr("dt_doc_missing").format(name=clean_name))
        warn_lbl.setWordWrap(True)
        lay.addWidget(warn_lbl)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
    lay.addWidget(btn_close)
    dlg.exec()


def show_entry_details(parent_widget, item_data: dict, sheet_type: str = "entry", on_delete=None):
    """
    Show a compact detail sheet listing every field of a record, with a secured delete option.

    Args:
        parent_widget: Parent widget of the dialog.
        item_data: The record (dictionary) to display.
        sheet_type: ``entry``, ``member``, ``sale``, ``governance`` or ``regulatory_tools`` (selects the title).
        on_delete: Optional function called with the record when the user confirms its deletion;
            the delete button is shown only when it is given.
    """
    if not item_data:
        return

    sheet_title = I18nManager.tr(_SHEET_TITLES.get(sheet_type, "dt_sheet_default"))

    dlg = QDialog(parent_widget)
    dlg.setWindowTitle(f"ASB€L — {sheet_title}")
    dlg.resize(550, 460)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>{sheet_title}</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")

    scroll_content = QWidget()
    f_lay = QFormLayout(scroll_content)
    f_lay.setContentsMargins(0, 0, 0, 0)
    f_lay.setVerticalSpacing(10)
    f_lay.setHorizontalSpacing(14)

    for key, value in item_data.items():
        label_key = _FIELD_LABELS.get(key)
        label_text = I18nManager.tr(label_key) if label_key else str(key).replace("_", " ").title()
        if key == "items" and isinstance(value, dict):
            value_text = ", ".join(f"{name} × {quantity}" for name, quantity in value.items()) or "—"
        else:
            value_text = _VALUE_LABELS.get(key, str)(str(value))
        is_key_figure = "status" in key or "income" in key or "expense" in key or "amount" in key
        lbl_value = QLabel(f"<b>{value_text}</b>" if is_key_figure else value_text)
        lbl_value.setWordWrap(True)
        f_lay.addRow(I18nManager.tr("dt_field_label").format(label=label_text), lbl_value)

    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    doc_name = item_data.get("supporting_doc")
    if doc_name and str(doc_name) not in _NO_DOC_VALUES:
        btn_doc = create_button(
            I18nManager.tr("dt_view_doc"),
            role="primary",
            icon="view",
            tooltip=I18nManager.tr("dt_view_doc_tooltip"),
            on_click=lambda: show_supporting_document(dlg, str(doc_name)),
        )
        lay.addWidget(btn_doc)

    btn_lay = QHBoxLayout()

    if callable(on_delete):
        btn_delete = create_button(
            I18nManager.tr("delete"),
            role="danger",
            icon="delete",
            tooltip=I18nManager.tr("dt_delete_tooltip"),
        )

        def do_delete():
            answer = QMessageBox.question(
                dlg,
                I18nManager.tr("mb_delete_confirm_title"),
                I18nManager.tr("dt_delete_confirm"),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                on_delete(item_data)
                dlg.accept()

        btn_delete.clicked.connect(do_delete)
        btn_lay.addWidget(btn_delete)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()
