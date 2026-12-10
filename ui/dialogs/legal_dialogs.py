"""
Legal dialogs — regulatory deadlines calendar and organization details editing.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json

from core.managers.i18n import I18nManager
from core.managers.legal_calendar import LegalCalendarManager
from core.managers.session import SessionManager
from core.models.deadline import LegalDeadline
from core.utils.organization import get_organization_metadata
from ui.components.material_table import MaterialTable
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_text, show_message
from ui.managers import DialogManager, FormManager, HelpManager, TableManager, create_button
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

DEFAULT_DEADLINES = [
    {"ech": "31 Mars", "titre": "Déclaration Taxe sur le Patrimoine (IPM)", "dest": "SPF Finances", "statut": "À réaliser"},
    {"ech": "31 Mars", "titre": "Listing Clients TVA (Franchise Art. 56bis)", "dest": "SPF Finances (TVA)", "statut": "À réaliser"},
    {"ech": "30 Juin", "titre": "AG Ordinaire d'Approbation des Comptes", "dest": "Membres / AG", "statut": "À réaliser (Prioritaire)"},
    {"ech": "31 Juillet", "titre": "Dépôt Comptes Annuels (Annexe 8 PDF)", "dest": "Greffe Tribunal Entreprise", "statut": "À réaliser"},
    {"ech": "31 Décembre", "titre": "Confirmation Annuelle Registre UBO", "dest": "Registre UBO / Myminfin", "statut": "À réaliser"},
]


def _active_year() -> int:
    """Return the year of the active fiscal year (2026 when unavailable)."""
    return int(get_organization_metadata().get("year", 2026))


def is_deadline_overdue(item, active_year: int = 2026) -> bool:
    """
    Check whether a legal deadline is overdue.

    Args:
        item: a ``LegalDeadline`` or its dictionary form.
        active_year: year of the fiscal year in progress.

    Returns:
        True when the deadline has passed and is not marked as done.
    """
    deadline = LegalDeadline.from_dict(item) if isinstance(item, dict) else item
    return LegalCalendarManager.is_overdue(deadline, active_year)


def edit_organization_details(parent_widget):
    """
    Edit the official details of the organization (name, CBE number, IBAN, purpose).

    The values are saved in the ``meta.json`` of the active ``.asbel`` container.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    main_win = parent_widget.window()
    if not require_fiscal_year(parent_widget, "modification des coordonnées de l'ASBL"):
        return

    meta_path = SessionManager.get_path("meta.json")
    meta_data = {}
    if meta_path.exists():
        try:
            with open(meta_path, encoding="utf-8") as f:
                meta_data = json.load(f)
        except Exception as err:
            with contextlib.suppress(Exception):
                SessionManager.get_logger().debug(f"Incident ignoré dans legal_dialogs.py: {err}")

    dlg = DialogManager.create_dialog(parent_widget, "Coordonnées Officielles de l'ASBL")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(0, 0, 0, 0)
    s_lay.setSpacing(14)

    hdr = QLabel("<b>Coordonnées Officielles de l'Association</b>")
    hdr.setObjectName("viewTitle")
    s_lay.addWidget(hdr)

    sub = QLabel("<i>Ces informations figurent sur l'Annexe 8 PDF, les reçus et les extraits officiels de l'exercice.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    s_lay.addWidget(sub)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)
    f_lay.setHorizontalSpacing(14)

    org_info = get_organization_metadata()
    txt_name = QLineEdit(org_info["name"])
    txt_name.setPlaceholderText("ex. Votre ASBL")
    txt_cbe = QLineEdit(org_info["cbe_number"])
    txt_cbe.setPlaceholderText("ex. 0123.456.789")
    txt_iban = QLineEdit(org_info["iban"])
    txt_iban.setPlaceholderText("ex. BE68 0000 0000 0000")
    txt_description = QTextEdit()
    txt_description.setMaximumHeight(90)
    txt_description.setText(str(meta_data.get("description", "Exercice comptable de démonstration")))

    lbl_cbe_feedback = QLabel()
    lbl_cbe_feedback.setObjectName("subText")
    lbl_iban_feedback = QLabel()
    lbl_iban_feedback.setObjectName("subText")

    FormManager.validate_bce_field(txt_cbe, lbl_cbe_feedback, required=False)
    FormManager.validate_iban_field(txt_iban, lbl_iban_feedback, required=False)

    f_lay.addRow("Nom de l'ASBL :", txt_name)
    f_lay.addRow("N° BCE / BCE :", txt_cbe)
    f_lay.addRow("", lbl_cbe_feedback)
    f_lay.addRow("IBAN Bancaire :", txt_iban)
    f_lay.addRow("", lbl_iban_feedback)
    f_lay.addRow("Objet / Description :", txt_description)

    s_lay.addLayout(f_lay)
    s_lay.addStretch()

    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    def save_details():
        cbe_value = txt_cbe.text().strip()
        iban_value = txt_iban.text().strip()

        meta_data["org_name"] = txt_name.text().strip() or "Votre ASBL"
        meta_data["cbe_number"] = cbe_value
        meta_data["iban"] = iban_value
        meta_data["description"] = txt_description.toPlainText().strip()

        try:
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)

            if hasattr(main_win, "update_fiscal_year_display"):
                main_win.update_fiscal_year_display()
            if hasattr(main_win, "refresh_all_views"):
                main_win.refresh_all_views()

            show_message(dlg, "Enregistrement", "Coordonnées de l'ASBL enregistrées avec succès dans le conteneur d'exercice !", "success")
            dlg.accept()
        except Exception as err:
            show_message(dlg, "Erreur", f"Erreur lors de la sauvegarde : {err}", "error")

    btn_lay = QHBoxLayout()
    btn_help_ubo = HelpManager.create_help_button(
        dlg, "ubo", text="Guide UBO / Moniteur", tooltip="Consulter les règles relatives au Registre UBO et Moniteur Belge"
    )
    btn_lay.addWidget(btn_help_ubo)
    btn_lay.addStretch()
    btn_save = QPushButton("Enregistrer dans le conteneur (.asbel)")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save:
        btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(save_details)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def show_deadlines_calendar(parent_widget):
    """
    Open the Belgian regulatory deadlines calendar (general assembly, registry, IPM, UBO, VAT).

    The data is handled by ``LegalCalendarManager``. A double click toggles the status of a deadline.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    if not require_fiscal_year(parent_widget, "consultation de l'échéancier"):
        return

    active_year = _active_year()
    deadlines = LegalCalendarManager.load_echeances(active_year)

    dlg = DialogManager.create_dialog(parent_widget, "Calendrier et Échéancier Réglementaire Belge")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Calendrier et Échéancier des Formalités Légales et Fiscales</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel(
        "<i>Suivi des obligations réglementaires belges pour Nano-ASBL (Assemblées, Greffe, TVA, IPM, UBO). Double-cliquez sur une ligne pour basculer son statut.</i>"
    )
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    tbl = MaterialTable(["Date Limite", "Formalité / Obligation Légale", "Destinataire / Organisme", "Statut Réglementaire"])
    tbl_w = tbl.get_widget(dlg)
    lay.addWidget(tbl_w, 1)

    def refresh_table():
        nonlocal deadlines
        deadlines = LegalCalendarManager.load_echeances(active_year)
        if deadlines:
            rows = []
            for item in deadlines:
                date_item = TableManager.format_cell_item(item.ech or "—", align="center")
                title_item = TableManager.format_cell_item(item.titre or "—")
                recipient_item = TableManager.format_cell_item(item.dest or "—")
                status_item = TableManager.format_status_item(item.statut or "—", align="center")
                rows.append([date_item, title_item, recipient_item, status_item])
            TableManager.populate_table(tbl, rows)
        else:
            TableManager.populate_table(tbl, [], empty_message="Aucune échéance réglementaire définie.")

    refresh_table()

    def toggle_status(row, _col):
        if 0 <= row < len(deadlines):
            LegalCalendarManager.toggle_echeance_status(row, active_year)
            refresh_table()
            tbl.clear_cell_focus()

    tbl_w.cellDoubleClicked.connect(toggle_status)

    btn_lay = QHBoxLayout()
    btn_add = create_button("Ajouter une Échéance Personnalisée", role="primary", icon="add")

    def add_deadline():
        title, ok_title = ask_text(dlg, "Nouvelle Échéance", "Intitulé de la formalité / obligation :")
        if not ok_title or not title.strip():
            return
        due_date, ok_date = ask_text(dlg, "Nouvelle Échéance", "Date limite (ex. 15 Octobre) :")
        if not ok_date or not due_date.strip():
            return
        recipient, ok_recipient = ask_text(dlg, "Nouvelle Échéance", "Destinataire / Organisme (ex. Commune, Bailleur) :")
        if not ok_recipient:
            recipient = "Administration"

        LegalCalendarManager.add_echeance(title, due_date, recipient, active_year)
        refresh_table()

    btn_add.clicked.connect(add_deadline)
    btn_lay.addWidget(btn_add)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close")
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()


def show_overdue_reminder(parent_widget):
    """
    Remind the user of the overdue legal deadlines of the active fiscal year.

    The dialog is displayed only when at least one deadline is overdue.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    if not SessionManager.get_session_dir().exists():
        return

    active_year = _active_year()
    overdue = LegalCalendarManager.get_overdue_echeances(active_year)

    if not overdue:
        return

    dlg = DialogManager.create_dialog(parent_widget, "Rappel des Échéances Légales en Retard")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>Rappel des Échéances Légales en Retard — Exercice {active_year}</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel(
        f"<i>Attention : <b>{len(overdue)} formalité(s) réglementaire(s)</b> présente(nt) une date dépassée et n'a/ont pas été marquée(s) comme effectuée(s).</i>"
    )
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    tbl = MaterialTable(["Date Limite", "Formalité / Obligation Légale", "Destinataire / Organisme", "Statut"])
    tbl_w = tbl.get_widget(dlg)
    lay.addWidget(tbl_w, 1)

    tbl_w.setRowCount(len(overdue))
    for row, item in enumerate(overdue):
        tbl.set_cell_item(row, 0, str(item.ech or "—"))
        tbl.set_cell_item(row, 1, str(item.titre or "—"))
        tbl.set_cell_item(row, 2, str(item.dest or "—"))
        tbl.set_cell_item(row, 3, str(item.statut or "À réaliser"))

    btn_lay = QHBoxLayout()
    btn_open_full = create_button("Ouvrir le Calendrier Complet", role="primary", icon="view")

    def open_full_calendar():
        dlg.accept()
        show_deadlines_calendar(parent_widget)

    btn_open_full.clicked.connect(open_full_calendar)
    btn_lay.addWidget(btn_open_full)

    btn_close = create_button("Ignorer pour l'instant", role="cancel", icon="close")
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()
