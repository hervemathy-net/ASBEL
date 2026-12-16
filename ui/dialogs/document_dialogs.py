"""
Document dialogs — Archiving and categorization of documents
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import os
from pathlib import Path

from core.managers.i18n import I18nManager
from ui.dialogs.messages import ask_confirmation, ask_text, show_message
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


def is_default_category(category: str) -> bool:
    """Return True when the category is one of the default (code based) categories."""
    return category in DEFAULT_CATEGORY_KEYS


def count_documents(meta: dict, category: str) -> int:
    """
    Count the documents filed in a category.

    Args:
        meta: The metadata dictionary of the view (``files`` maps a file name to its filing data).
        category: The stored category.

    Returns:
        The number of documents whose category is ``category`` (no category means the fallback one).
    """
    files = meta.get("files", {})
    return sum(1 for info in files.values() if isinstance(info, dict) and info.get("category", FALLBACK_CATEGORY) == category)


def rename_category(meta: dict, categories: list, old: str, new: str) -> str | None:
    """
    Rename a user category and move its documents to the new name.

    Args:
        meta: The metadata dictionary of the view.
        categories: The (mutable) list of categories, updated in place.
        old: The stored category to rename.
        new: The new name, as typed.

    Returns:
        None on success, otherwise the translation key of the reason of the refusal.
    """
    new = new.strip()
    if not new:
        return "dd_name_empty"
    if is_default_category(old):
        return "dd_default_protected"
    if old not in categories:
        return None
    others = [c for c in categories if c != old]
    if new in others or new in [get_category_label(c) for c in others]:
        return "dd_name_exists"
    if new == old:
        return None
    categories[categories.index(old)] = new
    for info in meta.get("files", {}).values():
        if isinstance(info, dict) and info.get("category") == old:
            info["category"] = new
    return None


def delete_category(meta: dict, categories: list, category: str) -> str | None:
    """
    Delete a user category that no document uses.

    Args:
        meta: The metadata dictionary of the view.
        categories: The (mutable) list of categories, updated in place.
        category: The stored category to delete.

    Returns:
        None on success, otherwise the translation key of the reason of the refusal.
    """
    if is_default_category(category):
        return "dd_default_protected"
    if count_documents(meta, category) > 0:
        return "dd_in_use"
    if category in categories:
        categories.remove(category)
    return None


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
    Show the dialog listing the document categories and allowing one to be added, renamed or deleted.

    The categories are stored in ``meta_data["categories"]`` of the calling view.

    Args:
        parent_widget: The calling view (exposing a ``meta_data`` dictionary).
        categories_list: Categories offered when the view has none yet.
        on_updated: Optional function called after a category has been added, renamed or deleted.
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

    lbl_categories = QLabel(I18nManager.tr("dd_existing"))
    lay.addWidget(lbl_categories)

    combo_categories = QComboBox()
    for category in categories:
        combo_categories.addItem(f"{get_category_label(category)} ({count_documents(meta, category)})", category)
    lay.addWidget(combo_categories)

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

    def refuse(error_key, category):
        show_message(
            dlg,
            I18nManager.tr("dd_dialog"),
            I18nManager.tr(error_key).format(name=get_category_label(category), count=count_documents(meta, category)),
            "warning",
        )

    def rename_selected():
        old = combo_categories.currentData()
        if old is None:
            return
        new_name, ok = ask_text(
            dlg,
            I18nManager.tr("dd_rename_title"),
            I18nManager.tr("dd_rename_prompt").format(name=get_category_label(old)),
        )
        if not ok:
            return
        error_key = rename_category(meta, categories, old, new_name)
        if error_key:
            refuse(error_key, old)
            return
        if on_updated:
            on_updated()
        show_message(
            dlg,
            I18nManager.tr("dd_dialog"),
            I18nManager.tr("dd_renamed").format(old=get_category_label(old), new=new_name.strip()),
            "success",
        )
        dlg.accept()

    def delete_selected():
        category = combo_categories.currentData()
        if category is None:
            return
        if is_default_category(category) or count_documents(meta, category) > 0:
            refuse(delete_category(meta, categories, category), category)
            return
        if not ask_confirmation(
            dlg,
            I18nManager.tr("dd_delete_title"),
            I18nManager.tr("dd_delete_confirm").format(name=get_category_label(category)),
        ):
            return
        delete_category(meta, categories, category)
        if on_updated:
            on_updated()
        show_message(
            dlg,
            I18nManager.tr("dd_dialog"),
            I18nManager.tr("dd_deleted").format(name=get_category_label(category)),
            "success",
        )
        dlg.accept()

    btn_add.clicked.connect(add_new_category)
    lay.addWidget(btn_add)

    btn_rename = create_button(
        I18nManager.tr("rename"),
        role="secondary",
        icon="edit",
        tooltip=I18nManager.tr("dd_rename_tooltip"),
        on_click=rename_selected,
    )
    btn_delete = create_button(
        I18nManager.tr("delete"),
        role="secondary",
        icon="delete",
        tooltip=I18nManager.tr("dd_delete_tooltip"),
        on_click=delete_selected,
    )
    edit_lay = QHBoxLayout()
    edit_lay.addWidget(btn_rename)
    edit_lay.addWidget(btn_delete)
    lay.addLayout(edit_lay)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
    lay.addWidget(btn_close)

    dlg.exec()
