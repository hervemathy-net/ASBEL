"""
Member Dialogs — Dialogues pour le Registre des Membres et Cotisations
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import json
from decimal import Decimal

from core.managers.i18n import I18nManager
from core.models.membre import MembreASBL
from core.storage.session import SessionManager
from core.utils.helpers import check_exercise_or_prompt
from ui.dialogs.messages import afficher_message_asbel
from ui.managers import DialogManager, FormManager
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
from ui.utils.assets import appliquer_icone, get_hd_action_icon

# Nom volontairement sans préfixe « Q » + majuscule : le test statique des classes Qt
# prendrait sinon cette constante pour une classe Qt non importée.
LISTE_QUALITES_MEMBRE = ["Membre Effectif", "Administrateur", "Président", "Trésorier", "Secrétaire", "Membre Adhérent", "Membre d'Honneur"]

# Alias de rétrocompatibilité (ancien nom).
QUALITES_MEMBRE = LISTE_QUALITES_MEMBRE


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans member_dialogs.py: {err}")


def editer_membre_dialog(parent_widget, members_data: list, item: dict | None = None, on_updated_cb=None):
    is_edit = item is not None
    if not check_exercise_or_prompt(parent_widget, "Édition du registre des membres"):
        return

    dlg = DialogManager.create_dialog(parent_widget, "Fiche Membre")
    dlg.setWindowTitle("ASB€L — Modifier une Fiche Membre" if is_edit else "ASB€L — Ajouter un Membre au Registre")
    dlg.resize(520, 480)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Modification de la Fiche Membre</b>" if is_edit else "<b>Saisie d'un Nouveau Membre au Registre Officiel</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    txt_nom = QLineEdit(str(item.get("nom", "")) if is_edit else "")
    txt_nom.setPlaceholderText("ex. Dupont Marc")

    combo_qualite = QComboBox()
    combo_qualite.addItems(LISTE_QUALITES_MEMBRE)
    if is_edit and item.get("qualite") in LISTE_QUALITES_MEMBRE:
        combo_qualite.setCurrentText(str(item.get("qualite")))

    txt_email = QLineEdit(str(item.get("email", "")) if is_edit else "")
    txt_email.setPlaceholderText("ex. marc.dupont@email.be")

    txt_tel = QLineEdit(str(item.get("telephone", "")) if is_edit else "")
    txt_tel.setPlaceholderText("ex. 0470 12 34 56")

    txt_adresse = QLineEdit(str(item.get("adresse", "")) if is_edit else "")
    txt_adresse.setPlaceholderText("ex. Rue de la Station 15, 1000 Bruxelles")

    today_str = datetime.date.today().strftime("%Y-%m-%d")
    txt_date = QLineEdit(str(item.get("date_admission", today_str)) if is_edit else today_str)

    spn_cotis = QDoubleSpinBox()
    spn_cotis.setRange(0.0, 5000.0)
    spn_cotis.setValue(float(item.get("cotisation_montant", 25.0)) if is_edit else 25.0)
    spn_cotis.setSuffix("€")

    combo_statut = QComboBox()
    combo_statut.addItems(["Payé", "En attente", "À payer", "Sans objet"])
    if is_edit and item.get("statut_cotisation"):
        combo_statut.setCurrentText(str(item.get("statut_cotisation")))

    lbl_email_fb = QLabel()
    lbl_email_fb.setObjectName("subText")
    lbl_date_fb = QLabel()
    lbl_date_fb.setObjectName("subText")

    FormManager.validate_email_field(txt_email, lbl_email_fb, required=False)
    FormManager.validate_date_field(txt_date, lbl_date_fb, required=False)

    f_lay.addRow("Nom et Prénom :", txt_nom)
    f_lay.addRow("Qualité / Statut :", combo_qualite)
    f_lay.addRow("Adresse E-mail :", txt_email)
    f_lay.addRow("", lbl_email_fb)
    f_lay.addRow("Numéro Téléphone :", txt_tel)
    f_lay.addRow("Adresse Postale :", txt_adresse)
    f_lay.addRow("Date d'Admission :", txt_date)
    f_lay.addRow("", lbl_date_fb)
    f_lay.addRow("Montant Cotisation (€) :", spn_cotis)
    f_lay.addRow("Statut Cotisation :", combo_statut)

    lay.addLayout(f_lay)

    def enregistrer():
        nom = txt_nom.text().strip()
        if not nom:
            afficher_message_asbel(dlg, "Champ Requis", "Le nom du membre est obligatoire.", "error")
            return

        m_obj = MembreASBL(
            nom=nom,
            qualite=combo_qualite.currentText(),
            email=txt_email.text().strip(),
            telephone=txt_tel.text().strip(),
            adresse=txt_adresse.text().strip(),
            date_admission=txt_date.text().strip(),
            cotisation_montant=Decimal(str(spn_cotis.value())),
            statut_cotisation=combo_statut.currentText(),
        )
        data_entry = m_obj.to_dict()

        if is_edit and item in members_data:
            idx = members_data.index(item)
            members_data[idx] = data_entry
        else:
            members_data.append(data_entry)

        if on_updated_cb:
            on_updated_cb()
        afficher_message_asbel(dlg, "Membre Enregistré", f"Fiche membre de <b>{nom}</b> enregistrée avec succès !", "success")
        dlg.accept()

    btn_save = QPushButton("Enregistrer la Fiche Membre")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save:
        btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(enregistrer)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()


def supprimer_membre_item(parent_widget, members_data: list, item: dict, on_updated_cb=None):
    """
    Supprime un membre du registre, puis propose d'ajouter les démarches légales
    (Moniteur Belge et Registre UBO) à l'échéancier.
    """
    if item not in members_data:
        return

    nom_m = item.get("nom", "le membre")
    qual_m = item.get("qualite", "Membre")
    members_data.remove(item)
    if on_updated_cb:
        on_updated_cb()
    afficher_message_asbel(parent_widget, "Suppression", f"Le membre <b>{nom_m}</b> a été supprimé du registre.", "success")
    proposer_echeance_legale_depart_dialog(parent_widget, nom_m, qual_m)


def proposer_echeance_legale_depart_dialog(parent_widget, nom_m, qual_m):
    rep = QMessageBox.question(
        parent_widget,
        "ASB€L — Démarches Réglementaires (Moniteur et UBO)",
        f"<b>Démarches légales requises ?</b><br><br>"
        f"Vous venez de supprimer le membre <b>{nom_m}</b> ({qual_m}).<br>"
        f"S'il s'agissait d'un administrateur ou d'un membre effectif, ce départ exige généralement :<br>"
        f"• La publication des modifications aux annexes du <b>Moniteur Belge</b> (Greffe du Tribunal).<br>"
        f"• La mise à jour du <b>Registre UBO</b> (SPF Finances).<br><br>"
        f"<b>Voulez-vous ajouter automatiquement un rappel dans votre Échéancier légal ?</b>",
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.Yes,
    )
    if rep == QMessageBox.Yes:
        ech_path = SessionManager.get_path("echeances.json")
        ech_list = []
        if ech_path.exists():
            try:
                with open(ech_path, encoding="utf-8") as f:
                    ech_list = json.load(f)
            except Exception as err:
                _log_ignored(err)
        if not ech_list:
            from ui.dialogs.legal_dialogs import DEFAULT_ECHEANCES

            ech_list = list(DEFAULT_ECHEANCES)

        now_date = datetime.date.today()
        in_30_days = now_date + datetime.timedelta(days=30)
        mois_names = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
        date_limite_str = f"{in_30_days.day} {mois_names[in_30_days.month - 1]}"

        ech_list.append(
            {
                "ech": date_limite_str,
                "titre": f"Mise à jour Moniteur Belge et Registre UBO (Départ de {nom_m})",
                "dest": "Greffe / Moniteur Belge et Registre UBO",
                "statut": "À réaliser (Prioritaire)",
            }
        )

        try:
            with open(ech_path, "w", encoding="utf-8") as f:
                json.dump(ech_list, f, indent=2, ensure_ascii=False)
            afficher_message_asbel(
                parent_widget,
                "Échéance Légale Ajoutée",
                f"<b>Rappel d'échéance légale ajouté à votre Échéancier !</b><br><br>• Formalité : Publication Moniteur et Registre UBO (Départ de {nom_m})",
                "success",
            )
        except Exception as e:
            afficher_message_asbel(parent_widget, "Erreur", f"Impossible d'enregistrer l'échéance : {e}", "error")
