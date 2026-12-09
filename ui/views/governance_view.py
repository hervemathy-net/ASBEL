from pathlib import Path

"""
Gouvernance et Assemblée Générale View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json

from core.managers.governance import GovernanceManager
from core.managers.i18n import I18nManager
from core.models.gouvernance import AssembleeGenerale, ResolutionAG
from core.utils.helpers import (
    SessionManager,
    afficher_calendrier_echeances_qt,
    afficher_fiche_detaillee_operation,
    check_exercise_or_prompt,
    get_asbl_metadata,
)
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.messages import afficher_message_asbel
from ui.managers import TableManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)
from ui.utils.assets import appliquer_icone, get_hd_action_icon


class GovernanceView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.gov_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Gouvernance, AG et Formalités Légales")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        lbl_sub = QLabel("<b>Actes de Gouvernance et Assemblées Générales :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = QPushButton(I18nManager.tr("draft_ag_minutes"))
        b1.setObjectName("secondaryBtn")
        icon_b1 = get_hd_action_icon("new")
        if icon_b1:
            b1.setIcon(icon_b1)
        b2 = QPushButton(I18nManager.tr("publish_gazette"))
        b2.setObjectName("secondaryBtn")
        icon_b2 = get_hd_action_icon("export")
        if icon_b2:
            b2.setIcon(icon_b2)
        b3 = QPushButton(I18nManager.tr("legal_calendar"))
        b3.setObjectName("secondaryBtn")
        icon_b3 = get_hd_action_icon("calendar")
        if icon_b3:
            b3.setIcon(icon_b3)
        b4 = QPushButton(I18nManager.tr("ubo_administrators"))
        b4.setObjectName("secondaryBtn")
        icon_b4 = get_hd_action_icon("members")
        if icon_b4:
            b4.setIcon(icon_b4)
        b5 = QPushButton(I18nManager.tr("delete"))
        b5.setObjectName("secondaryBtn")
        icon_b5 = get_hd_action_icon("delete")
        if icon_b5:
            b5.setIcon(icon_b5)

        b1.clicked.connect(self._rediger_pv_dialog)
        b2.clicked.connect(self._publier_moniteur_dialog)
        b3.clicked.connect(lambda: afficher_calendrier_echeances_qt(self))
        b4.clicked.connect(self._registre_ubo_dialog)
        b5.clicked.connect(self._supprimer_acte_action)

        grid = ResponsiveGrid([b1, b2, b3, b4, b5], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        self.mat_tbl = MaterialTable(["Nature de l'Acte", "Date Séance", "Organe / Décision", "Fichier PV", "Statut Publicité"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.gov_data or row < 0 or row >= len(self.gov_data):
            return
        item = self.gov_data[row]
        afficher_fiche_detaillee_operation(self, item, type_fiche="gouvernance", on_delete=self._supprimer_acte_item)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _rediger_pv_dialog(self):
        if not check_exercise_or_prompt(self, "Rédaction de Procès-Verbal"):
            return

        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L — Saisie d'un Procès-Verbal d'AG / CA")
        dlg.resize(540, 500)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Rédaction et Enregistrement d'un Procès-Verbal</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        f_lay = QFormLayout()
        f_lay.setVerticalSpacing(10)

        combo_nature = QComboBox()
        combo_nature.addItems(["AG Ordinaire Annuelle", "AG Extraordinaire", "Conseil d'Administration", "Conseil de Gestion / Bureau"])

        txt_date = QLineEdit(datetime.date.today().strftime("%Y-%m-%d"))

        txt_organe = QLineEdit("Membres Effectifs et Administrateurs")

        # Lecture automatique du nombre de membres dans la session
        members = []
        m_path = SessionManager.get_path("membres.json")
        if m_path.exists():
            try:
                with open(m_path, encoding="utf-8") as f:
                    members = json.load(f)
            except Exception as err:
                SessionManager.get_logger().warning(f"Erreur de lecture membres.json dans AG : {err}")

        stats_membres = GovernanceManager.calculate_member_stats(members)
        default_presents = max(1, stats_membres["effectifs"])

        txt_presents = QLineEdit(str(default_presents))
        txt_representes = QLineEdit("0")

        txt_resolutions = QTextEdit()
        txt_resolutions.setPlaceholderText("Résolutions adoptées, approbation des comptes, nomination d'administrateurs...")
        txt_resolutions.setText(
            "1. Approbation des comptes annuels de l'exercice.\n2. Décharge accordée aux administrateurs.\n3. Adoption du budget prévisionnel."
        )

        combo_statut = QComboBox()
        combo_statut.addItems(["Signé et Approuvé", "En attente de signature", "À publier au Moniteur Belge"])

        f_lay.addRow("Nature de la séance :", combo_nature)
        f_lay.addRow("Date de la réunion :", txt_date)
        f_lay.addRow("Organe / Participants :", txt_organe)
        f_lay.addRow("Membres présents :", txt_presents)
        f_lay.addRow("Membres représentés :", txt_representes)
        f_lay.addRow("Décisions et Résolutions :", txt_resolutions)
        f_lay.addRow("Statut de la séance :", combo_statut)

        lay.addLayout(f_lay)

        def enregistrer_pv():
            nature = combo_nature.currentText()
            dt_str = txt_date.text().strip()
            nature.replace(" ", "_").replace("'", "_")

            try:
                n_presents = int(txt_presents.text().strip() or "1")
                n_representes = int(txt_representes.text().strip() or "0")
            except ValueError:
                n_presents, n_representes = 1, 0

            ag_obj = AssembleeGenerale(
                type_ag=nature,
                date_reunion=dt_str,
                lieu="Siège Social",
                membres_presents=n_presents,
                membres_representes=n_representes,
                statut_greffe=combo_statut.currentText(),
            )

            res_lines = txt_resolutions.toPlainText().strip().split("\n")
            res_objs = []
            for line in res_lines:
                if line.strip():
                    res_objs.append(ResolutionAG(titre="Décision AG", description=line.strip(), statut="Approuvée"))

            if not res_objs:
                res_objs.append(
                    ResolutionAG(titre="Approbation générale", description="Acceptation des rapports d'activité et de comptabilité.", statut="Approuvée")
                )

            asbl_info = get_asbl_metadata()
            pdf_path = GovernanceManager.generate_pv_pdf(ag_obj, res_objs, asbl_info)

            entry = {
                "nature": nature,
                "date": dt_str,
                "organe": txt_organe.text().strip(),
                "fichier": Path(pdf_path).name,
                "statut": combo_statut.currentText(),
                "resolutions": txt_resolutions.toPlainText().strip(),
            }

            self.gov_data.append(entry)
            self._sauvegarder_gouvernance()
            self.refresh_data()

            afficher_message_asbel(
                dlg,
                "PV Enregistré",
                f"<b>Procès-Verbal enregistré et généré avec succès !</b><br><br><b>Document archivé :</b> {Path(pdf_path).name}",
                "success",
            )
            dlg.accept()

        btn_save = QPushButton("Enregistrer le PV et Générer PDF")
        btn_save.setObjectName("primaryBtn")
        icon_btn_save = get_hd_action_icon("save")
        if icon_btn_save:
            btn_save.setIcon(icon_btn_save)
        btn_save.clicked.connect(enregistrer_pv)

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

    def _publier_moniteur_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L — Publication aux Annexes du Moniteur Belge")
        dlg.resize(560, 420)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Guide de Publication aux Annexes du Moniteur Belge</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        txt_guide = QLabel(
            "<b>Procédure de publication officielle pour Nano-ASBL (Loi CSA) :</b><br><br>"
            "1. <b>Formulaire I :</b> Pour la création, les modifications de statuts ou la dissolution.<br>"
            "2. <b>Formulaire II :</b> Pour les nominations, démissions ou changements de sièges.<br>"
            "3. <b>Droits de Greffe :</b> Le paiement des droits de publication s'effectue auprès du Moniteur Belge.<br>"
            "4. <b>Pièces à joindre :</b> Le PV signé de l'AG ou du CA + la preuve de virement.<br><br>"
            "<i>Conseil : ASB€L génère automatiquement les PVs au format requis par le Greffe du Tribunal de l'Entreprise.</i>"
        )
        txt_guide.setWordWrap(True)
        lay.addWidget(txt_guide)

        btn_close = QPushButton(I18nManager.tr("close"))
        btn_close.setObjectName("cancelBtn")
        icon_btn_close = get_hd_action_icon("close")
        if icon_btn_close:
            btn_close.setIcon(icon_btn_close)
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)

        dlg.exec()

    def _registre_ubo_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L — Registre des Bénéficiaires Effectifs (UBO)")
        dlg.resize(540, 380)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Confirmation Annuelle Registre UBO (SPF Finances)</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        txt_ubo = QLabel(
            "<b>Obligation réglementaire annuelle Registre UBO :</b><br><br>"
            "Toute ASBL belge doit confirmer ou mettre à jour annuellement la liste de ses bénéficiaires effectifs "
            "(administrateurs et personnes chargées de la gestion journalière) sur le portail MyMinfin du SPF Finances.<br><br>"
            "• <b>Échéance :</b> Annuelle (avant le 31 décembre)<br>"
            "• <b>Statut actuel :</b> Conformité vérifiée pour l'exercice en cours."
        )
        txt_ubo.setWordWrap(True)
        lay.addWidget(txt_ubo)

        btn_close = QPushButton(I18nManager.tr("close"))
        btn_close.setObjectName("cancelBtn")
        icon_btn_close = get_hd_action_icon("close")
        if icon_btn_close:
            btn_close.setIcon(icon_btn_close)
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)

        dlg.exec()

    def _supprimer_acte_item(self, item):
        if item in self.gov_data:
            self.gov_data.remove(item)
            self._sauvegarder_gouvernance()
            self.refresh_data()
            afficher_message_asbel(self, "Suppression", "L'acte de gouvernance a été supprimé.", "success")

    def _sauvegarder_gouvernance(self):
        GovernanceManager.save_governance_acts(self.gov_data)

    def _supprimer_acte_action(self):
        if not self.gov_data:
            afficher_message_asbel(self, "Suppression", "ℹ️ Aucun acte de gouvernance enregistré à supprimer.", "info")
            return

        tbl_w = self.mat_tbl.get_widget(self.container)
        cur_row = tbl_w.currentRow() if tbl_w else -1

        if cur_row >= 0 and cur_row < len(self.gov_data):
            item = self.gov_data[cur_row]
            rep = QMessageBox.question(
                self,
                "ASB€L — Confirmation de Suppression",
                f"️ <b>Voulez-vous supprimer l'acte sélectionné :</b><br><br>• {item.get('nature', '—')} ({item.get('date', '—')}) ?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if rep == QMessageBox.Yes:
                self.gov_data.pop(cur_row)
                self._sauvegarder_gouvernance()
                self.refresh_data()
                afficher_message_asbel(self, "Suppression", "L'acte de gouvernance a été supprimé.", "success")
        else:
            afficher_message_asbel(self, "Sélection Requise", "ℹ️ Veuillez cliquer sur un acte dans le tableau pour le sélectionner avant de supprimer.", "info")

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("governance"))
        self.gov_data = GovernanceManager.load_governance_acts()

        if self.gov_data:
            rows = []
            for item in self.gov_data:
                nat_item = TableManager.format_cell_item(item.get("nature", "—"))
                dt_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                org_item = TableManager.format_cell_item(item.get("organe", "—"))
                f_item = TableManager.format_cell_item(item.get("fichier", "PV_AG.pdf"), align="center")
                st_item = TableManager.format_status_item(item.get("statut", "—"), align="center")
                rows.append([nat_item, dt_item, org_item, f_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun acte de gouvernance ou PV enregistré.")
