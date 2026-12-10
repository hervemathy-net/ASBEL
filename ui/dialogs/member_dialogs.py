"""
Member dialogs — member register and dues dialogs.
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import json
from decimal import Decimal

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.member import Member
from core.utils.filenames import DEADLINES_FILE
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.managers import DialogManager, FormManager
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon

MEMBER_ROLES = ["Membre Effectif", "Administrateur", "Président", "Trésorier", "Secrétaire", "Membre Adhérent", "Membre d'Honneur"]


def _log_ignored(err):
    """Log an ignored incident without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans member_dialogs.py: {err}")


def edit_member(parent_widget, members_data: list, item: dict | None = None, on_updated=None):
    """
    Add a member to the register, or edit an existing one.

    Args:
        parent_widget: widget the dialog is attached to.
        members_data: list of member dictionaries, modified in place.
        item: the member to edit, or None to add a new one.
        on_updated: callback called once the register has been modified.
    """
    is_edit = item is not None
    if not require_fiscal_year(parent_widget, "Édition du registre des membres"):
        return

    dlg = DialogManager.create_dialog(parent_widget, "Fiche Membre")
    dlg.setWindowTitle("ASB€L — Modifier une Fiche Membre" if is_edit else "ASB€L — Ajouter un Membre au Registre")
    dlg.resize(520, 480)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Modification de la Fiche Membre</b>" if is_edit else "<b>Saisie d'un Nouveau Membre au Registre Officiel</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    txt_name = QLineEdit(str(item.get("nom", "")) if is_edit else "")
    txt_name.setPlaceholderText("ex. Dupont Marc")

    combo_role = QComboBox()
    combo_role.addItems(MEMBER_ROLES)
    if is_edit and item.get("qualite") in MEMBER_ROLES:
        combo_role.setCurrentText(str(item.get("qualite")))

    txt_email = QLineEdit(str(item.get("email", "")) if is_edit else "")
    txt_email.setPlaceholderText("ex. marc.dupont@email.be")

    txt_phone = QLineEdit(str(item.get("telephone", "")) if is_edit else "")
    txt_phone.setPlaceholderText("ex. 0470 12 34 56")

    txt_address = QLineEdit(str(item.get("adresse", "")) if is_edit else "")
    txt_address.setPlaceholderText("ex. Rue de la Station 15, 1000 Bruxelles")

    today_text = datetime.date.today().strftime("%Y-%m-%d")
    txt_admission_date = QLineEdit(str(item.get("date_admission", today_text)) if is_edit else today_text)

    spn_dues = QDoubleSpinBox()
    spn_dues.setRange(0.0, 5000.0)
    spn_dues.setValue(float(item.get("cotisation_montant", 25.0)) if is_edit else 25.0)
    spn_dues.setSuffix("€")

    combo_dues_status = QComboBox()
    combo_dues_status.addItems(["Payé", "En attente", "À payer", "Sans objet"])
    if is_edit and item.get("statut_cotisation"):
        combo_dues_status.setCurrentText(str(item.get("statut_cotisation")))

    lbl_email_feedback = QLabel()
    lbl_email_feedback.setObjectName("subText")
    lbl_date_feedback = QLabel()
    lbl_date_feedback.setObjectName("subText")

    FormManager.validate_email_field(txt_email, lbl_email_feedback, required=False)
    FormManager.validate_date_field(txt_admission_date, lbl_date_feedback, required=False)

    f_lay.addRow("Nom et Prénom :", txt_name)
    f_lay.addRow("Qualité / Statut :", combo_role)
    f_lay.addRow("Adresse E-mail :", txt_email)
    f_lay.addRow("", lbl_email_feedback)
    f_lay.addRow("Numéro Téléphone :", txt_phone)
    f_lay.addRow("Adresse Postale :", txt_address)
    f_lay.addRow("Date d'Admission :", txt_admission_date)
    f_lay.addRow("", lbl_date_feedback)
    f_lay.addRow("Montant Cotisation (€) :", spn_dues)
    f_lay.addRow("Statut Cotisation :", combo_dues_status)

    lay.addLayout(f_lay)

    def save_member():
        name = txt_name.text().strip()
        if not name:
            show_message(dlg, "Champ Requis", "Le nom du membre est obligatoire.", "error")
            return

        member = Member(
            nom=name,
            qualite=combo_role.currentText(),
            email=txt_email.text().strip(),
            telephone=txt_phone.text().strip(),
            adresse=txt_address.text().strip(),
            date_admission=txt_admission_date.text().strip(),
            cotisation_montant=Decimal(str(spn_dues.value())),
            statut_cotisation=combo_dues_status.currentText(),
        )
        member_data = member.to_dict()

        if is_edit and item in members_data:
            index = members_data.index(item)
            members_data[index] = member_data
        else:
            members_data.append(member_data)

        if on_updated:
            on_updated()
        show_message(dlg, "Membre Enregistré", f"Fiche membre de <b>{name}</b> enregistrée avec succès !", "success")
        dlg.accept()

    btn_save = QPushButton("Enregistrer la Fiche Membre")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save:
        btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(save_member)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def delete_member(parent_widget, members_data: list, item: dict, on_updated=None):
    """
    Delete a member from the register, then offer to add the legal formalities to the deadlines.

    The formalities concerned are the Moniteur belge publication and the UBO register update.

    Args:
        parent_widget: widget the dialogs are attached to.
        members_data: list of member dictionaries, modified in place.
        item: the member to delete.
        on_updated: callback called once the register has been modified.
    """
    if item not in members_data:
        return

    member_name = item.get("nom", "le membre")
    member_role = item.get("qualite", "Membre")
    members_data.remove(item)
    if on_updated:
        on_updated()
    show_message(parent_widget, "Suppression", f"Le membre <b>{member_name}</b> a été supprimé du registre.", "success")
    offer_departure_deadline(parent_widget, member_name, member_role)


def offer_departure_deadline(parent_widget, member_name, member_role):
    """
    Offer to add the formalities caused by a member's departure to the legal deadlines.

    Args:
        parent_widget: widget the dialogs are attached to.
        member_name: name of the member who left.
        member_role: role of the member who left.
    """
    answer = QMessageBox.question(
        parent_widget,
        "ASB€L — Démarches Réglementaires (Moniteur et UBO)",
        f"<b>Démarches légales requises ?</b><br><br>"
        f"Vous venez de supprimer le membre <b>{member_name}</b> ({member_role}).<br>"
        f"S'il s'agissait d'un administrateur ou d'un membre effectif, ce départ exige généralement :<br>"
        f"• La publication des modifications aux annexes du <b>Moniteur Belge</b> (Greffe du Tribunal).<br>"
        f"• La mise à jour du <b>Registre UBO</b> (SPF Finances).<br><br>"
        f"<b>Voulez-vous ajouter automatiquement un rappel dans votre Échéancier légal ?</b>",
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.Yes,
    )
    if answer == QMessageBox.Yes:
        deadlines_path = SessionManager.get_path(DEADLINES_FILE)
        deadlines = []
        if deadlines_path.exists():
            try:
                with open(deadlines_path, encoding="utf-8") as f:
                    deadlines = json.load(f)
            except Exception as err:
                _log_ignored(err)
        if not deadlines:
            from ui.dialogs.legal_dialogs import DEFAULT_DEADLINES

            deadlines = list(DEFAULT_DEADLINES)

        due_date = datetime.date.today() + datetime.timedelta(days=30)
        month_names = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
        deadline_date = f"{due_date.day} {month_names[due_date.month - 1]}"

        deadlines.append(
            {
                "ech": deadline_date,
                "titre": f"Mise à jour Moniteur Belge et Registre UBO (Départ de {member_name})",
                "dest": "Greffe / Moniteur Belge et Registre UBO",
                "statut": "À réaliser (Prioritaire)",
            }
        )

        try:
            with open(deadlines_path, "w", encoding="utf-8") as f:
                json.dump(deadlines, f, indent=2, ensure_ascii=False)
            show_message(
                parent_widget,
                "Échéance Légale Ajoutée",
                f"<b>Rappel d'échéance légale ajouté à votre Échéancier !</b><br><br>• Formalité : Publication Moniteur et Registre UBO (Départ de {member_name})",
                "success",
            )
        except Exception as err:
            show_message(parent_widget, "Erreur", f"Impossible d'enregistrer l'échéance : {err}", "error")
