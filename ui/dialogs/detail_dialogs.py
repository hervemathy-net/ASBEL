"""
Detail dialogs — Viewer of supporting documents and detail sheets of journal entries and other records
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR
from ui.dialogs.messages import show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPixmap,
    QPushButton,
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

# Titles of the detail sheets, per sheet type.
_SHEET_TITLES = {
    "entry": "Détails de l'Écriture Comptable",
    "member": "Fiche Membre et Cotisation",
    "sale": "Fiche Bon de Commande / Vente",
    "governance": "Fiche Procès-Verbal et Publication",
    "regulatory_tools": "Fiche Simulation Réglementaire",
}

# Displayed (French) label of the data keys; any other key is shown title-cased.
_FIELD_LABELS = {
    "entry_id": "Identifiant",
    "number": "N° d'ordre",
    "date": "Date",
    "counterparty": "Tiers / Contact",
    "reason": "Motif",
    "category": "Sous-catégorie",
    "pcmn_code": "Compte PCMN",
    "income": "Recette (€)",
    "expense": "Dépense (€)",
    "balance": "Solde (€)",
    "account": "Compte",
    "note": "Note",
    "supporting_doc": "Pièce justificative",
    "name": "Nom",
    "member_type": "Qualité",
    "email": "E-mail",
    "phone": "Téléphone",
    "address": "Adresse postale",
    "admission_date": "Date d'admission",
    "dues_amount": "Montant de la cotisation (€)",
    "dues_status": "Statut de la cotisation",
    "kind": "Nature de l'acte",
    "body": "Organe",
    "file_name": "Fichier",
    "status": "Statut",
    "resolutions": "Résolutions",
    "ceiling": "Plafond légal",
    "description": "Description",
    "amount": "Montant (€)",
    "ref": "Référence",
    "campaign": "Campagne",
    "form_status": "Statut du bon de commande",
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
        show_message(parent_widget, "Pièce Justificative", "Aucune pièce justificative physique n'est rattachée à cette écriture.", "info")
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

    dlg = DialogManager.create_dialog(parent_widget, f"Document : {clean_name}")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(14, 14, 14, 14)
    lay.setSpacing(10)

    hdr_lbl = QLabel(f"<b>Document archivé :</b> {clean_name}")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    if found_path:
        size_kb = found_path.stat().st_size / 1024.0
        meta_lbl = QLabel(f"<b>Taille :</b> {size_kb:.1f} Ko &nbsp;|&nbsp; <b>Fichier :</b> {found_path.name}")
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
                err_lbl = QLabel(f"Impossible de lire le contenu texte : {err}")
                lay.addWidget(err_lbl)
        else:
            info_lbl = QLabel(
                f"<br><div style='padding:20px; '>"
                f"<b>Document PDF / Archive Binaire :</b> {clean_name}<br><br>"
                f"Ce document est archivé en toute sécurité dans l'exercice comptable .asbel.<br>"
                f"Format : {ext.upper()} ({size_kb:.1f} Ko)</div>"
            )
            info_lbl.setWordWrap(True)
            lay.addWidget(info_lbl)

        btn_open_system = create_button("Ouvrir / Visualiser dans l'Application Système", role="primary", icon="view")
        btn_open_system.clicked.connect(lambda: open_with_system(found_path))
        lay.addWidget(btn_open_system)
    else:
        warn_lbl = QLabel(
            f"<br><div style='padding:20px;  color:var(--danger, #dc2626);'>"
            f"<b>Pièce justificative non trouvée :</b> '{clean_name}'<br><br>"
            f"L'écriture est bien enregistrée en comptabilité, mais le fichier joint "
            f"n'a pas pu être localisé dans le conteneur d'exercice .asbel.</div>"
        )
        warn_lbl.setWordWrap(True)
        lay.addWidget(warn_lbl)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_close = get_hd_action_icon("close")
    if icon_close:
        btn_close.setIcon(icon_close)
    btn_close.clicked.connect(dlg.accept)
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

    sheet_title = _SHEET_TITLES.get(sheet_type, "Fiche Détaillée")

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
        label_text = _FIELD_LABELS.get(key) or str(key).replace("_", " ").title()
        value_text = str(value)
        is_key_figure = "status" in key or "income" in key or "expense" in key or "amount" in key
        lbl_value = QLabel(f"<b>{value_text}</b>" if is_key_figure else value_text)
        lbl_value.setWordWrap(True)
        f_lay.addRow(f"{label_text} :", lbl_value)

    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    doc_name = item_data.get("supporting_doc")
    if doc_name and str(doc_name) not in _NO_DOC_VALUES:
        btn_doc = QPushButton("Visualiser la pièce justificative")
        btn_doc.setObjectName("primaryBtn")
        icon_view = get_hd_action_icon("view")
        if icon_view:
            btn_doc.setIcon(icon_view)
        btn_doc.clicked.connect(lambda: show_supporting_document(dlg, str(doc_name)))
        lay.addWidget(btn_doc)

    btn_lay = QHBoxLayout()

    if callable(on_delete):
        btn_delete = QPushButton("Supprimer cet élément")
        btn_delete.setObjectName("dangerBtn")
        icon_delete = get_hd_action_icon("delete")
        if icon_delete:
            btn_delete.setIcon(icon_delete)

        def do_delete():
            answer = QMessageBox.question(
                dlg,
                "ASB€L — Confirmation de Suppression",
                "<b>Êtes-vous sûr de vouloir supprimer définitivement cet élément ?</b><br><br>Cette action ne peut pas être annulée.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                on_delete(item_data)
                dlg.accept()

        btn_delete.clicked.connect(do_delete)
        btn_lay.addWidget(btn_delete)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_close = get_hd_action_icon("close")
    if icon_close:
        btn_close.setIcon(icon_close)
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()
