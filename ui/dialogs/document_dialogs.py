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
from ui.managers import DialogManager
from ui.qt_compat import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon, get_hd_action_icon

# Fallback category when neither the calling view nor the caller provides a list.
_FALLBACK_CATEGORIES = ["Documents Divers"]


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
        categories = categories_list if isinstance(categories_list, list) and categories_list else list(_FALLBACK_CATEGORIES)
        meta["categories"] = categories
    return categories


def assign_category_dialog(parent_widget, file_path, categories_list: list, is_new: bool = False, on_updated_cb=None):
    """
    Show the dialog filing a document in a category, with an optional note.

    The result is stored in ``meta_data["files"][<file name>]`` of the calling view.

    Args:
        parent_widget: The calling view (exposing a ``meta_data`` dictionary).
        file_path: Path (``str`` or ``Path``) of the document to file.
        categories_list: Categories offered when the view has none yet.
        is_new: True for a newly archived document: a confirmation message is then shown.
        on_updated_cb: Optional function called after the filing has been saved.
    """
    file_name = file_path.name if isinstance(file_path, Path) else os.path.basename(str(file_path))
    meta = _get_meta(parent_widget)
    files_dict = meta.setdefault("files", {})
    file_info = files_dict.get(file_name, {})
    categories = _resolve_categories(meta, categories_list)

    dlg = DialogManager.create_dialog(parent_widget, "Catégories de Documents")
    dlg.setWindowTitle(f"ASB€L — Classement de : {file_name}")
    dlg.resize(480, 280)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Classement et Catégorie de Document</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    combo_category = QComboBox()
    combo_category.addItems(categories)
    current_category = file_info.get("category", "Documents Divers")
    if current_category in categories:
        combo_category.setCurrentText(current_category)

    txt_note = QLineEdit(str(file_info.get("note", "")))
    txt_note.setPlaceholderText("ex. Facture traiteur du souper / Reçu cotisation")

    f_lay.addRow("Fichier :", QLabel(f"<b>{file_name}</b>"))
    f_lay.addRow("Catégorie :", combo_category)
    f_lay.addRow("Description / Note :", txt_note)
    lay.addLayout(f_lay)

    def save_category():
        filing_date = file_info.get("date", datetime.date.today().strftime("%Y-%m-%d"))
        files_dict[file_name] = {"category": combo_category.currentText(), "date": filing_date, "note": txt_note.text().strip()}
        meta["files"] = files_dict
        if on_updated_cb:
            on_updated_cb()
        if is_new:
            show_message(dlg, "Document Archivé", f"<b>Fichier {file_name} archivé dans la catégorie '{combo_category.currentText()}' !</b>", "success")
        dlg.accept()

    btn_save = QPushButton("Enregistrer le Classement")
    btn_save.setObjectName("primaryBtn")
    icon_save = get_hd_action_icon("save")
    if icon_save:
        btn_save.setIcon(icon_save)
    btn_save.clicked.connect(save_category)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_cancel = get_hd_action_icon("close")
    if icon_cancel:
        btn_cancel.setIcon(icon_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()


def manage_categories_dialog(parent_widget, categories_list: list, on_updated_cb=None):
    """
    Show the dialog listing the document categories and allowing a new one to be added.

    The categories are stored in ``meta_data["categories"]`` of the calling view.

    Args:
        parent_widget: The calling view (exposing a ``meta_data`` dictionary).
        categories_list: Categories offered when the view has none yet.
        on_updated_cb: Optional function called after a category has been added.
    """
    meta = _get_meta(parent_widget)
    categories = _resolve_categories(meta, categories_list)

    dlg = DialogManager.create_dialog(parent_widget, "Catégories de Documents")
    dlg.setWindowTitle("ASB€L — Gestionnaire des Catégories de Documents")
    dlg.resize(480, 320)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Catégories de Classement des Documents</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_categories = QLabel("<b>Catégories de classement existantes :</b><br>" + "<br>".join(f"• {c}" for c in categories))
    lbl_categories.setWordWrap(True)
    lay.addWidget(lbl_categories)

    btn_add = QPushButton("Ajouter une Nouvelle Catégorie")
    btn_add.setObjectName("primaryBtn")
    icon_add = get_hd_action_icon("add")
    if icon_add:
        btn_add.setIcon(icon_add)

    def add_new_category():
        new_category, ok = ask_text(dlg, "Nouvelle Catégorie", "Intitulé de la catégorie (ex. Subsides / Subventions) :")
        if ok and new_category.strip():
            clean_category = new_category.strip()
            if clean_category not in categories:
                categories.append(clean_category)
                meta["categories"] = categories
                if on_updated_cb:
                    on_updated_cb()
                show_message(dlg, "Catégorie Ajoutée", f"Catégorie <b>'{clean_category}'</b> ajoutée avec succès !", "success")
                dlg.accept()

    btn_add.clicked.connect(add_new_category)
    lay.addWidget(btn_add)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_close = get_hd_action_icon("close")
    if icon_close:
        btn_close.setIcon(icon_close)
    btn_close.clicked.connect(dlg.accept)
    lay.addWidget(btn_close)

    dlg.exec()
