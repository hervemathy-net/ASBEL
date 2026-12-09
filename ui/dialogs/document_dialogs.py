from core.managers.i18n import I18nManager
"""
Document Dialogs — Dialogues pour l'Archivage et la Catégorisation de Documents
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json
from ui.qt_compat import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QComboBox, QPushButton, QLabel, QListWidget, QListWidgetItem, Qt
)
from ui.managers import DialogManager, create_button
from core.storage.session import SessionManager
from core.utils.helpers import check_exercise_or_prompt
from ui.dialogs.messages import afficher_message_asbel, saisir_texte_asbel
from ui.utils.assets import appliquer_icone, get_hd_action_icon

def affecter_categorie_dialog(parent_widget, fpath: str, categories_list: list, is_new: bool = False, on_updated_cb=None):
    fname = fpath.name if isinstance(fpath, Path) else os.path.basename(str(fpath))
    files_dict = self.meta_data.get("files", {})
    f_info = files_dict.get(fname, {})

    dlg = DialogManager.create_dialog(parent_widget, "Catégories de Documents")
    dlg.setWindowTitle(f"ASB€L — ️ Classement de : {fname}")
    dlg.resize(480, 280)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>️ Classement et Catégorie de Document</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    combo_cat = QComboBox()
    cats = self.meta_data.get("categories", DEFAULT_CATEGORIES)
    combo_cat.addItems(cats)
    cur_cat = f_info.get("category", "Documents Divers")
    if cur_cat in cats:
        combo_cat.setCurrentText(cur_cat)

    txt_note = QLineEdit(str(f_info.get("note", "")))
    txt_note.setPlaceholderText("ex. Facture traiteur du souper / Reçu cotisation")

    f_lay.addRow("Fichier :", QLabel(f"<b>{fname}</b>"))
    f_lay.addRow("Catégorie :", combo_cat)
    f_lay.addRow("Description / Note :", txt_note)
    lay.addLayout(f_lay)

    def enregistrer_cat():
        now_str = f_info.get("date", datetime.date.today().strftime("%Y-%m-%d"))
        files_dict[fname] = {
            "category": combo_cat.currentText(),
            "date": now_str,
            "note": txt_note.text().strip()
        }
        self.meta_data["files"] = files_dict
        pass
        if on_updated_cb: on_updated_cb()
        if is_new:
            afficher_message_asbel(dlg, "Document Archivé", f"<b>Fichier {fname} archivé dans la catégorie '{combo_cat.currentText()}'!</b>", "success")
        dlg.accept()

    btn_save = QPushButton("Enregistrer le Classement")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save: btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(enregistrer_cat)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel: btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()

def gerer_categories_dialog(parent_widget, categories_list: list, on_updated_cb=None):
    cats = self.meta_data.get("categories", DEFAULT_CATEGORIES)
    
    dlg = DialogManager.create_dialog(parent_widget, "Catégories de Documents")
    dlg.setWindowTitle("ASB€L — ️ Gestionnaire des Catégories de Documents")
    dlg.resize(480, 320)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>️ Catégories de Classement des Documents</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_cat_list = QLabel("<b>Catégories de classement existantes :</b><br>"+ "<br>".join([f"• {c}"for c in cats]))
    lbl_cat_list.setWordWrap(True)
    lay.addWidget(lbl_cat_list)

    btn_add_cat = QPushButton("Ajouter une Nouvelle Catégorie")
    btn_add_cat.setObjectName("primaryBtn")
    icon_btn_add_cat = get_hd_action_icon("add")
    if icon_btn_add_cat: btn_add_cat.setIcon(icon_btn_add_cat)

    def ajouter_nouvelle_cat():
        n_cat, ok = saisir_texte_asbel(dlg, "Nouvelle Catégorie", "Intitulé de la catégorie (ex. ️ Subsides / Subventions) :")
        if ok and n_cat.strip():
            c_clean = n_cat.strip()
            if c_clean not in cats:
                cats.append(c_clean)
                self.meta_data["categories"] = cats
                pass
                if on_updated_cb: on_updated_cb()
                afficher_message_asbel(dlg, "Catégorie Ajoutée", f"Catégorie <b>'{c_clean}'</b>ajoutée avec succès !", "success")
                dlg.accept()

    btn_add_cat.clicked.connect(ajouter_nouvelle_cat)
    lay.addWidget(btn_add_cat)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_btn_close = get_hd_action_icon("close")
    if icon_btn_close: btn_close.setIcon(icon_btn_close)
    btn_close.clicked.connect(dlg.accept)
    lay.addWidget(btn_close)

    dlg.exec()
