from core.managers.i18n import I18nManager
from ui.managers import DialogManager
from ui.managers import create_button
"""
Legal Dialogs — Dialogues pour l'Échéancier réglementaire et l'Édition des coordonnées de l'ASBL
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json, datetime
from ui.qt_compat import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QTextEdit,
    QPushButton, QLabel, QScrollArea, QWidget
)
from core.storage.session import SessionManager
from core.utils.helpers import get_asbl_metadata
from core.managers.legal_calendar import LegalCalendarManager
from core.models.echeance import EcheanceLegale
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from ui.dialogs.messages import afficher_message_asbel, saisir_texte_asbel
from ui.dialogs.exercise_wizard import check_exercise_or_prompt
from ui.components.material_table import MaterialTable
from ui.managers import TableManager, FormManager, HelpManager, create_button

DEFAULT_ECHEANCES = [
    {"ech": "31 Mars", "titre": "Déclaration Taxe sur le Patrimoine (IPM)", "dest": "SPF Finances", "statut": "À réaliser"},
    {"ech": "31 Mars", "titre": "Listing Clients TVA (Franchise Art. 56bis)", "dest": "SPF Finances (TVA)", "statut": "À réaliser"},
    {"ech": "30 Juin", "titre": "AG Ordinaire d'Approbation des Comptes", "dest": "Membres / AG", "statut": "À réaliser (Prioritaire)"},
    {"ech": "31 Juillet", "titre": "Dépôt Comptes Annuels (Annexe 8 PDF)", "dest": "Greffe Tribunal Entreprise", "statut": "À réaliser"},
    {"ech": "31 Décembre", "titre": "Confirmation Annuelle Registre UBO", "dest": "Registre UBO / Myminfin", "statut": "À réaliser"}
]


def est_echeance_en_retard(item, annee_active=2026):
    """Utilise LegalCalendarManager pour vérifier le retard d'une échéance."""
    ech_obj = EcheanceLegale.from_dict(item) if isinstance(item, dict) else item
    return LegalCalendarManager.is_overdue(ech_obj, annee_active)


def editer_coordonnees_asbel_qt(parent_widget):
    """
    Ouvre une boîte de dialogue permettant de modifier les coordonnées officielles de l'ASBL
    (Nom, BCE, IBAN, Objet) et de les enregistrer directement dans le conteneur .asbel actif (meta.json).
    """
    main_win = parent_widget.window()
    if not check_exercise_or_prompt(parent_widget, "modification des coordonnées de l'ASBL"):
        return

    meta_path = SessionManager.get_path("meta.json")
    meta_data = {}
    if meta_path.exists():
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta_data = json.load(f)
        except Exception as err:
            try:
                SessionManager.get_logger().debug(f"Incident ignoré dans legal_dialogs.py: {err}")
            except Exception:
                pass

    dlg = DialogManager.create_dialog(parent_widget, "️ Coordonnées Officielles de l'ASBL")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(0, 0, 0, 0)
    s_lay.setSpacing(14)

    hdr = QLabel("<b>️ Coordonnées Officielles de l'Association</b>")
    hdr.setObjectName("viewTitle")
    s_lay.addWidget(hdr)

    sub = QLabel("<i>Ces informations figurent sur l'Annexe 8 PDF, les reçus et les extraits officiels de l'exercice.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    s_lay.addWidget(sub)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)
    f_lay.setHorizontalSpacing(14)

    asbl_info = get_asbl_metadata()
    txt_nom = QLineEdit(asbl_info["nom"])
    txt_nom.setPlaceholderText("ex. Votre ASBL")
    txt_bce = QLineEdit(asbl_info["bce"])
    txt_bce.setPlaceholderText("ex. 0123.456.789")
    txt_iban = QLineEdit(asbl_info["iban"])
    txt_iban.setPlaceholderText("ex. BE68 0000 0000 0000")
    txt_desc = QTextEdit()
    txt_desc.setMaximumHeight(90)
    txt_desc.setText(str(meta_data.get("description", "Exercice comptable de démonstration")))

    lbl_bce_feedback = QLabel()
    lbl_bce_feedback.setObjectName("subText")
    lbl_iban_feedback = QLabel()
    lbl_iban_feedback.setObjectName("subText")

    FormManager.validate_bce_field(txt_bce, lbl_bce_feedback, required=False)
    FormManager.validate_iban_field(txt_iban, lbl_iban_feedback, required=False)

    f_lay.addRow("Nom de l'ASBL :", txt_nom)
    f_lay.addRow("N° BCE / BCE :", txt_bce)
    f_lay.addRow("", lbl_bce_feedback)
    f_lay.addRow("IBAN Bancaire :", txt_iban)
    f_lay.addRow("", lbl_iban_feedback)
    f_lay.addRow("Objet / Description :", txt_desc)

    s_lay.addLayout(f_lay)
    s_lay.addStretch()

    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    def enregistrer_coordonnees():
        bce_val = txt_bce.text().strip()
        iban_val = txt_iban.text().strip()

        nom_saisi = txt_nom.text().strip() or "Votre ASBL"
        meta_data["asbl_name"] = nom_saisi
        meta_data["asbel_name"] = nom_saisi
        meta_data["nom_asbl"] = nom_saisi
        meta_data["nom"] = nom_saisi
        meta_data["bce"] = bce_val
        meta_data["iban"] = iban_val
        meta_data["numero_compte_bancaire"] = iban_val
        meta_data["description"] = txt_desc.toPlainText().strip()

        try:
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)

            if hasattr(main_win, "update_exercise_display"):
                main_win.update_exercise_display()
            if hasattr(main_win, "refresh_all_views"):
                main_win.refresh_all_views()

            afficher_message_asbel(
                dlg,
                "Enregistrement",
                "Coordonnées de l'ASBL enregistrées avec succès dans le conteneur d'exercice !",
                "success"
            )
            dlg.accept()
        except Exception as err:
            afficher_message_asbel(
                dlg,
                "Erreur",
                f"️ Erreur lors de la sauvegarde : {err}",
                "error"
            )

    btn_lay = QHBoxLayout()
    btn_help_ubo = HelpManager.create_help_button(dlg, "ubo", text="Guide UBO / Moniteur", tooltip="Consulter les règles relatives au Registre UBO et Moniteur Belge")
    btn_lay.addWidget(btn_help_ubo)
    btn_lay.addStretch()
    btn_save = QPushButton("Enregistrer dans le conteneur (.asbel)")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save: btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(enregistrer_coordonnees)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel: btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def afficher_calendrier_echeances_qt(parent_widget):
    """
    Ouvre l'interface de gestion du Calendrier et Échéancier Réglementaire Belge (AG, Greffe, IPM, UBO, TVA).
    Utilise LegalCalendarManager pour la gestion centralisée des données.
    """
    if not check_exercise_or_prompt(parent_widget, "consultation de l'échéancier"):
        return

    meta_path = SessionManager.get_path("meta.json")
    annee_active = 2026
    if meta_path.exists():
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta_data = json.load(f)
                annee_active = int(meta_data.get("annee", 2026))
        except Exception:
            pass

    echeances_objects = LegalCalendarManager.load_echeances(annee_active)

    dlg = DialogManager.create_dialog(parent_widget, "Calendrier et Échéancier Réglementaire Belge")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Calendrier et Échéancier des Formalités Légales et Fiscales</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel("<i>Suivi des obligations réglementaires belges pour Nano-ASBL (Assemblées, Greffe, TVA, IPM, UBO). Double-cliquez sur une ligne pour basculer son statut.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    tbl = MaterialTable(["Date Limite", "Formalité / Obligation Légale", "Destinataire / Organisme", "Statut Réglementaire"])
    tbl_w = tbl.get_widget(dlg)
    lay.addWidget(tbl_w, 1)

    def rafraichir_tableau():
        nonlocal echeances_objects
        echeances_objects = LegalCalendarManager.load_echeances(annee_active)
        if echeances_objects:
            rows = []
            for item in echeances_objects:
                ech_item = TableManager.format_cell_item(item.ech or "—", align="center")
                titre_item = TableManager.format_cell_item(item.titre or "—")
                dest_item = TableManager.format_cell_item(item.dest or "—")
                st_item = TableManager.format_status_item(item.statut or "—", align="center")
                rows.append([ech_item, titre_item, dest_item, st_item])
            TableManager.populate_table(tbl, rows)
        else:
            TableManager.populate_table(tbl, [], empty_message="Aucune échéance réglementaire définie.")

    rafraichir_tableau()

    def basculer_statut_row(row, col):
        if 0 <= row < len(echeances_objects):
            LegalCalendarManager.toggle_echeance_status(row, annee_active)
            rafraichir_tableau()
            tbl.clear_cell_focus()

    tbl_w.cellDoubleClicked.connect(basculer_statut_row)

    btn_lay = QHBoxLayout()
    btn_add = create_button("Ajouter une Échéance Personnalisée", role="primary", icon="add")

    def ajouter_echeance():
        titre, ok1 = saisir_texte_asbel(dlg, "Nouvelle Échéance", "Intitulé de la formalité / obligation :")
        if not ok1 or not titre.strip():
            return
        dt, ok2 = saisir_texte_asbel(dlg, "Nouvelle Échéance", "Date limite (ex. 15 Octobre) :")
        if not ok2 or not dt.strip():
            return
        dest, ok3 = saisir_texte_asbel(dlg, "Nouvelle Échéance", "Destinataire / Organisme (ex. Commune, Bailleur) :")
        if not ok3:
            dest = "Administration"

        LegalCalendarManager.add_echeance(titre, dt, dest, annee_active)
        rafraichir_tableau()

    btn_add.clicked.connect(ajouter_echeance)
    btn_lay.addWidget(btn_add)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close")
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()


def verifier_et_afficher_rappel_echeances_qt(parent_widget):
    """
    Vérifie s'il y a des échéances légales en retard pour l'exercice actif via LegalCalendarManager.
    Si et seulement s'il y a des échéances en retard, affiche une pop-up de rappel ciblée.
    """
    if not SessionManager.get_session_dir().exists():
        return

    meta_path = SessionManager.get_path("meta.json")
    annee_active = 2026
    if meta_path.exists():
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta_data = json.load(f)
                annee_active = int(meta_data.get("annee", 2026))
        except Exception as err:
            try:
                SessionManager.get_logger().debug(f"Incident ignoré dans legal_dialogs.py: {err}")
            except Exception:
                pass

    en_retard = LegalCalendarManager.get_overdue_echeances(annee_active)

    if not en_retard:
        return

    dlg = DialogManager.create_dialog(parent_widget, "️ Rappel des Échéances Légales en Retard")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>️ Rappel des Échéances Légales en Retard — Exercice {annee_active}</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel(f"<i>Attention : <b>{len(en_retard)} formalité(s) réglementaire(s)</b>présente(nt) une date dépassée et n'a/ont pas été marquée(s) comme effectuée(s).</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    tbl = MaterialTable(["Date Limite", "Formalité / Obligation Légale", "Destinataire / Organisme", "Statut"])
    tbl_w = tbl.get_widget(dlg)
    lay.addWidget(tbl_w, 1)

    tbl_w.setRowCount(len(en_retard))
    for row, item in enumerate(en_retard):
        tbl.set_cell_item(row, 0, str(item.ech or "—"))
        tbl.set_cell_item(row, 1, str(item.titre or "—"))
        tbl.set_cell_item(row, 2, str(item.dest or "—"))
        tbl.set_cell_item(row, 3, str(item.statut or "À réaliser"))

    btn_lay = QHBoxLayout()
    btn_open_full = create_button("Ouvrir le Calendrier Complet", role="primary", icon="view")

    def ouvrir_calendrier_complet():
        dlg.accept()
        afficher_calendrier_echeances_qt(parent_widget)

    btn_open_full.clicked.connect(ouvrir_calendrier_complet)
    btn_lay.addWidget(btn_open_full)

    btn_close = create_button("Ignorer pour l'instant", role="cancel", icon="close")
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()
