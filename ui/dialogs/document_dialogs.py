"""
Document dialogs — Archiving and categorization of documents
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import os
from pathlib import Path

from core.managers.i18n import I18nManager
from ui.dialogs.messages import ask_text, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.qt_compat import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon

# Translation key of the label of each default category, per stored category code.
# Categories added by the user are stored (and shown) as typed.
DEFAULT_CATEGORY_KEYS = {
    "supporting_docs": "da_cat_supporting_docs",
    "statutes_gazette": "da_cat_statutes_gazette",
    "bank_statements": "da_cat_bank_statements",
    "members_dues": "da_cat_members_dues",
    "reports_annexes": "da_cat_reports_annexes",
    "miscellaneous": "da_cat_miscellaneous",
}
DEFAULT_CATEGORIES = tuple(DEFAULT_CATEGORY_KEYS)

# Category of a document filed without an explicit choice, and fallback when no list is available.
FALLBACK_CATEGORY = "miscellaneous"


def get_category_label(category: str) -> str:
    """
    Return the translated label of a stored document category.

    Args:
        category: the category as stored (a default category code, or a name typed by the user).

    Returns:
        The label in the current language, or the category itself when it is not a default code.
    """
    key = DEFAULT_CATEGORY_KEYS.get(category)
    return I18nManager.tr(key) if key else category


def _get_meta(parent_widget) -> dict:
    """
    Return the metadata dictionary of the calling view (its ``meta_data`` attribute).

    A detached dictionary is returned when the view has none: changes are then not shared.
    """
    meta = getattr(parent_widget, "meta_data", None)
    if not isinstance(meta, dict):
        meta = {"categories": [], "files": {}}
    return meta


def _resolve_categories(meta: dict, categories_list) -> list:
    """Return the (mutable) list of categories, attaching it to ``meta`` when it was missing."""
    categories = meta.get("categories")
    if not isinstance(categories, list) or not categories:
        categories = categories_list if isinstance(categories_list, list) and categories_list else [FALLBACK_CATEGORY]
        meta["categories"] = categories
    return categories


def assign_category(parent_widget, file_path, categories_list: list, is_new: bool = False, on_updated=None):
    """
    Show the dialog filing a document in a category, with an optional note.

    The result is stored in ``meta_data["files"][<file name>]`` of the calling view.

    Args:
        parent_widget: The calling view (exposing a ``meta_data`` dictionary).
        file_path: Path (``str`` or ``Path``) of the document to file.
        categories_list: Categories offered when the view has none yet.
        is_new: True for a newly archived document: a confirmation message is then shown.
        on_updated: Optional function called after the filing has been saved.
    """
    file_name = file_path.name if isinstance(file_path, Path) else os.path.basename(str(file_path))
    meta = _get_meta(parent_widget)
    files_dict = meta.setdefault("files", {})
    file_info = files_dict.get(file_name, {})
    categories = _resolve_categories(meta, categories_list)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("dd_dialog"))
    dlg.setWindowTitle(I18nManager.tr("dd_classify_window").format(name=file_name))
    dlg.resize(480, 280)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("dd_classify_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    combo_category = QComboBox()
    for category in categories:
        combo_category.addItem(get_category_label(category), category)
    current_index = combo_category.findData(file_info.get("category", FALLBACK_CATEGORY))
    if current_index >= 0:
        combo_category.setCurrentIndex(current_index)

    txt_note = QLineEdit(str(file_info.get("note", "")))
    txt_note.setPlaceholderText(I18nManager.tr("dd_note_hint"))

    f_lay.addRow(I18nManager.tr("dd_field_file"), QLabel(f"<b>{file_name}</b>"))
    f_lay.addRow(I18nManager.tr("dd_field_category"), combo_category)
    f_lay.addRow(I18nManager.tr("dd_field_note"), txt_note)
    lay.addLayout(f_lay)

    def save_category():
        filing_date = file_info.get("date", datetime.date.today().strftime("%Y-%m-%d"))
        files_dict[file_name] = {"category": combo_category.currentData(), "date": filing_date, "note": txt_note.text().strip()}
        meta["files"] = files_dict
        if on_updated:
            on_updated()
        if is_new:
            show_message(
                dlg,
                I18nManager.tr("dd_archived_title"),
                I18nManager.tr("dd_archived").format(name=file_name, category=combo_category.currentText()),
                "success",
            )
        dlg.accept()

    btn_save = create_button(
        I18nManager.tr("dd_save_button"),
        role="primary",
        icon="save",
        tooltip=I18nManager.tr("dd_save_tooltip"),
        on_click=save_category,
    )
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()


def manage_categories(parent_widget, categories_list: list, on_updated=None):
    """
    Show the dialog listing the document categories and allowing a new one to be added.

    The categories are stored in ``meta_data["categories"]`` of the calling view.

    Args:
        parent_widget: The calling view (exposing a ``meta_data`` dictionary).
        categories_list: Categories offered when the view has none yet.
        on_updated: Optional function called after a category has been added.
    """
    meta = _get_meta(parent_widget)
    categories = _resolve_categories(meta, categories_list)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("dd_dialog"))
    dlg.setWindowTitle(I18nManager.tr("dd_manage_window"))
    dlg.resize(480, 320)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("dd_manage_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_categories = QLabel(
        I18nManager.tr("dd_existing") + "<br>" + "<br>".join(f"• {get_category_label(c)}" for c in categories)
    )
    lbl_categories.setWordWrap(True)
    lay.addWidget(lbl_categories)

    btn_add = create_button(
        I18nManager.tr("dd_add_button"),
        role="primary",
        icon="add",
        tooltip=I18nManager.tr("dd_add_tooltip"),
    )

    def add_new_category():
        new_category, ok = ask_text(dlg, I18nManager.tr("dd_new_title"), I18nManager.tr("dd_new_prompt"))
        if ok and new_category.strip():
            clean_category = new_category.strip()
            known = categories + [get_category_label(c) for c in categories]
            if clean_category not in known:
                categories.append(clean_category)
                meta["categories"] = categories
                if on_updated:
                    on_updated()
                show_message(
                    dlg,
                    I18nManager.tr("dd_added_title"),
                    I18nManager.tr("dd_added").format(name=clean_category),
                    "success",
                )
                dlg.accept()

    btn_add.clicked.connect(add_new_category)
    lay.addWidget(btn_add)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
    lay.addWidget(btn_close)

    dlg.exec()
