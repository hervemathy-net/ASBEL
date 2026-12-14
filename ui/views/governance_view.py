"""
Governance View — ASB€L v0.7.64
Register of general assemblies and board minutes, with legal formalities shortcuts.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import shutil
from pathlib import Path

from core.managers.governance import GovernanceManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.governance import AssemblyResolution, GeneralAssembly
from core.utils.filenames import DOCUMENTS_DIR, MEMBERS_FILE
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_entry_details
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.legal_dialogs import show_deadlines_calendar
from ui.dialogs.messages import ask_confirmation, ask_file_path, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QVBoxLayout,
)


class GovernanceView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.governance_data = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel("Gouvernance, AG et Formalités Légales")
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        act_layout.addWidget(QLabel("<b>Actes de Gouvernance et Assemblées Générales :</b>"))

        buttons = [
            create_button(I18nManager.tr("draft_ag_minutes"), role="secondary", icon="new", on_click=self._draft_minutes_dialog),
            create_button(I18nManager.tr("publish_gazette"), role="secondary", icon="export", on_click=self._publish_gazette_dialog),
            create_button(I18nManager.tr("legal_calendar"), role="secondary", icon="calendar", on_click=lambda: show_deadlines_calendar(self)),
            create_button(I18nManager.tr("ubo_administrators"), role="secondary", icon="members", on_click=self._ubo_register_dialog),
            create_button(I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._delete_selected_action),
        ]
        act_layout.addWidget(ResponsiveGrid(buttons, act_frame))
        self.content_layout.addWidget(act_frame)

        self.material_table = MaterialTable(["Nature de l'Acte", "Date Séance", "Organe / Décision", "Fichier PV", "Statut Publicité"])
        tbl_w = self.material_table.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.governance_data or row < 0 or row >= len(self.governance_data):
            return
        act = self.governance_data[row]
        show_entry_details(self, act, sheet_type="governance", on_delete=self._delete_act)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _draft_minutes_dialog(self):
        if not require_fiscal_year(self, "Rédaction de Procès-Verbal"):
            return

        dlg = DialogManager.create_dialog(self, "Saisie d'un Procès-Verbal d'AG / CA", min_width=540, min_height=500)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel("<b>Rédaction et Enregistrement d'un Procès-Verbal</b>")
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        form = QFormLayout()
        form.setVerticalSpacing(10)

        combo_kind = QComboBox()
        for label, code in (
            ("AG Ordinaire Annuelle", "AGO"),
            ("AG Extraordinaire", "AGE"),
            ("Conseil d'Administration", "CA"),
            ("Conseil de Gestion / Bureau", "BUREAU"),
        ):
            combo_kind.addItem(label, code)

        txt_date = QLineEdit(datetime.date.today().strftime("%Y-%m-%d"))

        txt_organ = QLineEdit("Membres Effectifs et Administrateurs")

        # Default attendance: number of full members registered in the session
        members = read_session_json(MEMBERS_FILE, [])
        member_stats = GovernanceManager.calculate_member_stats(members if isinstance(members, list) else [])
        default_present = max(1, member_stats["effective"])

        txt_present = QLineEdit(str(default_present))
        txt_represented = QLineEdit("0")

        txt_resolutions = QTextEdit()
        txt_resolutions.setPlaceholderText("Résolutions adoptées, approbation des comptes, nomination d'administrateurs...")
        txt_resolutions.setText(
            "1. Approbation des comptes annuels de l'exercice.\n2. Décharge accordée aux administrateurs.\n3. Adoption du budget prévisionnel."
        )

        combo_status = QComboBox()
        combo_status.addItems(["Signé et Approuvé", "En attente de signature", "À publier au Moniteur Belge"])

        form.addRow("Nature de la séance :", combo_kind)
        form.addRow("Date de la réunion :", txt_date)
        form.addRow("Organe / Participants :", txt_organ)
        form.addRow("Membres présents :", txt_present)
        form.addRow("Membres représentés :", txt_represented)
        form.addRow("Décisions et Résolutions :", txt_resolutions)
        form.addRow("Statut de la séance :", combo_status)

        layout.addLayout(form)

        def save_minutes():
            kind = combo_kind.currentText()

            try:
                date_text = datetime.date.fromisoformat(txt_date.text().strip()).isoformat()
            except ValueError:
                show_message(dlg, "Date invalide", "Saisissez la date de la réunion au format AAAA-MM-JJ.", "error")
                return

            try:
                present = int(txt_present.text().strip())
                represented = int(txt_represented.text().strip() or "0")
            except ValueError:
                present, represented = 0, -1
            if present < 1 or represented < 0:
                show_message(
                    dlg,
                    "Effectifs invalides",
                    "Les membres présents (au moins 1) et représentés (0 ou plus) doivent être des nombres entiers.",
                    "error",
                )
                return

            assembly = GeneralAssembly(
                assembly_type=str(combo_kind.currentData()),
                meeting_date=date_text,
                location="Siège Social",
                members_present=present,
                members_represented=represented,
                registry_status=combo_status.currentText(),
                body=txt_organ.text().strip(),
            )

            lines = txt_resolutions.toPlainText().strip().split("\n")
            resolutions = [AssemblyResolution(title="Décision AG", description=line.strip(), status="Approuvée") for line in lines if line.strip()]

            if not resolutions:
                resolutions.append(
                    AssemblyResolution(title="Approbation générale", description="Acceptation des rapports d'activité et de comptabilité.", status="Approuvée")
                )

            default_name = f"{date_text[:4]}-PV_{assembly.assembly_type}_{date_text}.pdf"
            path = ask_file_path(dlg, "Enregistrer le procès-verbal en PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=default_name)
            if not path:
                return
            if not path.lower().endswith(".pdf"):
                path += ".pdf"

            try:
                pdf_path = GovernanceManager.generate_pv_pdf(assembly, resolutions, get_organization_metadata(), output_path=path)
                # Copy kept in the .asbel container, because the table of acts refers to this file
                docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
                docs_dir.mkdir(parents=True, exist_ok=True)
                archive_path = docs_dir / Path(pdf_path).name
                if archive_path.resolve() != Path(pdf_path).resolve():
                    shutil.copy(pdf_path, archive_path)
            except Exception as err:
                show_message(dlg, "Erreur", f"Impossible de générer le procès-verbal : {err}", "error")
                return
            pdf_name = Path(pdf_path).name

            act = {
                "kind": kind,
                "date": date_text,
                "body": txt_organ.text().strip(),
                "file_name": pdf_name,
                "status": combo_status.currentText(),
                "resolutions": txt_resolutions.toPlainText().strip(),
            }

            self.governance_data.append(act)
            self._save_acts()
            self.refresh_data()

            show_message(
                dlg,
                "PV Enregistré",
                f"<b>Procès-Verbal enregistré et généré avec succès !</b><br><br><b>Fichier :</b> {pdf_path}",
                "success",
            )
            dlg.accept()

        buttons = QHBoxLayout()
        buttons.addWidget(create_button("Enregistrer le PV et Générer PDF", role="primary", icon="save", on_click=save_minutes), 2)
        buttons.addWidget(create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject), 1)
        layout.addLayout(buttons)

        dlg.exec()

    def _publish_gazette_dialog(self):
        dlg = DialogManager.create_dialog(self, "Publication aux Annexes du Moniteur Belge", min_width=560, min_height=420)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel("<b>Guide de Publication aux Annexes du Moniteur Belge</b>")
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        guide_label = QLabel(
            "<b>Procédure de publication officielle pour Nano-ASBL (Loi CSA) :</b><br><br>"
            "1. <b>Formulaire I :</b> Pour la création, les modifications de statuts ou la dissolution.<br>"
            "2. <b>Formulaire II :</b> Pour les nominations, démissions ou changements de sièges.<br>"
            "3. <b>Droits de Greffe :</b> Le paiement des droits de publication s'effectue auprès du Moniteur Belge.<br>"
            "4. <b>Pièces à joindre :</b> Le PV signé de l'AG ou du CA + la preuve de virement.<br><br>"
            "<i>Conseil : ASB€L génère automatiquement les PVs au format requis par le Greffe du Tribunal de l'Entreprise.</i>"
        )
        guide_label.setWordWrap(True)
        layout.addWidget(guide_label)

        layout.addWidget(create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept))

        dlg.exec()

    def _ubo_register_dialog(self):
        dlg = DialogManager.create_dialog(self, "Registre des Bénéficiaires Effectifs (UBO)", min_width=540, min_height=380)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel("<b>Confirmation Annuelle Registre UBO (SPF Finances)</b>")
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        ubo_label = QLabel(
            "<b>Obligation réglementaire annuelle Registre UBO :</b><br><br>"
            "Toute ASBL belge doit confirmer ou mettre à jour annuellement la liste de ses bénéficiaires effectifs "
            "(administrateurs et personnes chargées de la gestion journalière) sur le portail MyMinfin du SPF Finances.<br><br>"
            "• <b>Échéance :</b> Annuelle (avant le 31 décembre)<br>"
            "• <b>Statut :</b> à confirmer par l'association sur MyMinfin (ASB€L ne vérifie pas cette conformité)."
        )
        ubo_label.setWordWrap(True)
        layout.addWidget(ubo_label)

        layout.addWidget(create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept))

        dlg.exec()

    def _delete_act(self, act):
        if not require_fiscal_year(self, "Suppression d'un acte de gouvernance"):
            return
        if act in self.governance_data:
            self._remove_act(act)
            show_message(self, "Suppression", "L'acte de gouvernance a été supprimé.", "success")

    def _save_acts(self):
        GovernanceManager.save_governance_acts(self.governance_data)

    def _remove_act(self, act):
        """Remove an act and its archived minutes PDF, then save and refresh the table."""
        self.governance_data.remove(act)
        self._delete_archived_pdf(act)
        self._save_acts()
        self.refresh_data()

    def _delete_archived_pdf(self, act):
        """Delete the archived PDF of an act, unless another act still refers to it."""
        file_name = Path(str(act.get("file_name", ""))).name
        if not file_name:
            return
        if any(Path(str(other.get("file_name", ""))).name == file_name for other in self.governance_data):
            return
        archive_path = SessionManager.get_path(DOCUMENTS_DIR) / file_name
        try:
            if archive_path.is_file():
                archive_path.unlink()
        except OSError as err:
            SessionManager.get_logger().warning("Impossible de supprimer %s : %s", archive_path, err)

    def _delete_selected_action(self):
        if not require_fiscal_year(self, "Suppression d'un acte de gouvernance"):
            return

        if not self.governance_data:
            show_message(self, "Suppression", "Aucun acte de gouvernance enregistré à supprimer.", "info")
            return

        table = self.material_table.get_widget(self.container)
        current_row = table.currentRow() if table else -1

        if 0 <= current_row < len(self.governance_data):
            act = self.governance_data[current_row]
            if ask_confirmation(
                self,
                "Confirmation de Suppression",
                f"<b>Voulez-vous supprimer l'acte sélectionné :</b><br><br>• {act.get('kind', '—')} ({act.get('date', '—')}) ?"
                "<br><br>Le procès-verbal archivé (PDF) sera aussi supprimé.",
            ):
                self._remove_act(act)
                show_message(self, "Suppression", "L'acte de gouvernance a été supprimé.", "success")
        else:
            show_message(self, "Sélection Requise", "Veuillez cliquer sur un acte dans le tableau pour le sélectionner avant de supprimer.", "info")

    def refresh_data(self):
        if hasattr(self, "title_label") and self.title_label:
            self.title_label.setText(I18nManager.tr("governance"))
        self.governance_data = GovernanceManager.load_governance_acts()

        if self.governance_data:
            rows = []
            for act in self.governance_data:
                kind_item = TableManager.format_cell_item(act.get("kind", "—"))
                date_item = TableManager.format_cell_item(act.get("date", "—"), align="center")
                body_item = TableManager.format_cell_item(act.get("body", "—"))
                file_item = TableManager.format_cell_item(act.get("file_name", "PV_AG.pdf"), align="center")
                status_item = TableManager.format_status_item(act.get("status", "—"), align="center")
                rows.append([kind_item, date_item, body_item, file_item, status_item])
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message="Aucun acte de gouvernance ou PV enregistré.")
