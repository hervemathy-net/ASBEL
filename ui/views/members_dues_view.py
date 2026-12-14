"""
Members Dues View — ASB€L v0.7.64
Member register and dues, with editing, dedicated columns and legal deadline reminders (Gazette / UBO).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import csv
from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.member import MemberManager
from core.models.member import Member
from core.utils.filenames import MEMBERS_FILE
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.member_dialogs import delete_member, edit_member
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import QFrame, QLabel, QMessageBox, QVBoxLayout


class MembersDuesView(BaseResponsiveView):
    """Register of the members and of their yearly dues."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.members_data = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel("Membres et Registre des Cotisations")
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        subtitle = QLabel("<b>Gestion des Membres, Registre Officiel et Cotisations :</b>")
        actions_layout.addWidget(subtitle)

        btn_add = create_button(I18nManager.tr("add_member"), role="secondary", icon="add")
        btn_edit = create_button(I18nManager.tr("edit_member"), role="secondary", icon="edit")
        btn_dues_call = create_button(I18nManager.tr("print_dues_call"), role="secondary", icon="reports")
        btn_register = create_button(I18nManager.tr("generate_member_register"), role="secondary", icon="governance")
        btn_export = create_button(I18nManager.tr("export_contacts"), role="secondary", icon="export")
        btn_delete = create_button(I18nManager.tr("delete_member"), role="secondary", icon="delete")

        # A lambda keeps the "checked" argument of clicked() from being taken as the member.
        btn_add.clicked.connect(lambda: self._edit_member_dialog())
        btn_edit.clicked.connect(self._edit_selected_action)
        btn_dues_call.clicked.connect(self._print_dues_call_action)
        btn_register.clicked.connect(self._register_pdf_action)
        btn_export.clicked.connect(self._export_contacts_action)
        btn_delete.clicked.connect(self._delete_selected_action)

        grid = ResponsiveGrid([btn_add, btn_edit, btn_dues_call, btn_register, btn_export, btn_delete], actions_frame)
        actions_layout.addWidget(grid)
        self.content_layout.addWidget(actions_frame)

        self.material_table = MaterialTable(["Nom / Prénom", "Qualité", "E-mail", "Téléphone", "Adresse", "Date Admission", "Statut Cotisation"])
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.members_data or row < 0 or row >= len(self.members_data):
            return
        member = self.members_data[row]

        # Double click on the dues status (column 6): Payé -> En attente -> Sans objet -> Payé
        if col == 6:
            current_status = str(member.get("dues_status", "En attente"))
            if "Payé" in current_status:
                member["dues_status"] = "En attente"
            elif "attente" in current_status or "payer" in current_status:
                member["dues_status"] = "Sans objet"
            else:
                member["dues_status"] = "Payé"
            self._save_members()
            self.refresh_data()
            return

        self._edit_member_dialog(member)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _selected_row(self) -> int:
        """Return the index of the selected table row, or -1 when nothing is selected."""
        table_widget = self.material_table.get_widget(self.container)
        return table_widget.currentRow() if table_widget else -1

    def _edit_selected_action(self):
        if not self.members_data:
            show_message(self, "Édition Membre", "Aucun membre enregistré à modifier.", "info")
            return

        current_row = self._selected_row()
        if 0 <= current_row < len(self.members_data):
            self._edit_member_dialog(self.members_data[current_row])
        else:
            show_message(self, "Sélection Requise", "Veuillez d'abord sélectionner un membre dans le tableau pour le modifier.", "info")

    def _edit_member_dialog(self, item=None):
        """Open the member form: creation when ``item`` is None, edition otherwise."""
        if not require_fiscal_year(self, "Gestion du registre des membres"):
            return
        edit_member(self, self.members_data, item=item, on_updated=lambda: (self._save_members(), self.refresh_data()))

    def _save_members(self):
        write_session_json(MEMBERS_FILE, self.members_data)

    def _delete_member(self, item):
        """Delete a member and offer the related legal steps (Gazette / UBO)."""
        delete_member(self, self.members_data, item, on_updated=lambda: (self._save_members(), self.refresh_data()))

    def _delete_selected_action(self):
        if not self.members_data:
            show_message(self, "Suppression", "Aucun membre enregistré à supprimer.", "info")
            return

        current_row = self._selected_row()
        if 0 <= current_row < len(self.members_data):
            member = self.members_data[current_row]
            name = member.get("name", "—")
            member_type = member.get("member_type", "—")
            answer = QMessageBox.question(
                self,
                "ASB€L — Confirmation de Suppression",
                f"<b>Voulez-vous supprimer le membre sélectionné :</b><br><br>• {name} ({member_type}) ?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                self._delete_member(member)
        else:
            show_message(self, "Sélection Requise", "Veuillez cliquer sur un membre dans le tableau pour le sélectionner avant de supprimer.", "info")

    def _ask_save_path(self, title: str, filter_str: str, default_name: str, suffix: str) -> Path | None:
        """Ask where to save a file. Return the chosen path (with ``suffix`` added if missing), or None if cancelled."""
        path = ask_file_path(self, title, filter_str, mode="save", default_name=default_name)
        if not path:
            return None
        if not str(path).lower().endswith(suffix):
            path = f"{path}{suffix}"
        return Path(path)

    def _print_dues_call_action(self):
        if not self.members_data:
            show_message(self, "Appel de Cotisation", "Aucun membre enregistré pour générer un appel de cotisation.", "info")
            return

        current_row = self._selected_row()
        if not 0 <= current_row < len(self.members_data):
            show_message(self, "Sélection Requise", "Veuillez d'abord sélectionner le membre à qui adresser l'appel de cotisation.", "info")
            return

        member = Member.from_dict(self.members_data[current_row])
        year = get_organization_metadata()["year"]
        safe_name = "".join(char if char.isalnum() else "_" for char in member.name).strip("_") or "Membre"
        target = self._ask_save_path(
            "Enregistrer l'appel de cotisation", "Fichiers PDF (*.pdf)", f"{year}-Appel_Cotisation_{safe_name}.pdf", ".pdf"
        )
        if target is None:
            return

        try:
            pdf_path = MemberManager.generate_dues_call_pdf(member, str(target))
        except Exception as err:
            show_message(self, "Erreur", f"Impossible de générer l'appel de cotisation : {err}", "error")
            return

        show_message(self, "Appel de Cotisation", f"<b>Appel de cotisation généré avec succès !</b><br><br><b>Fichier :</b> {pdf_path}", "success")

    def _register_pdf_action(self):
        if not self.members_data:
            show_message(self, "Registre Membres", "Aucun membre enregistré pour générer le registre.", "info")
            return

        year = get_organization_metadata()["year"]
        target = self._ask_save_path(
            "Enregistrer le registre officiel des membres", "Fichiers PDF (*.pdf)", f"{year}-Registre_Officiel_Membres.pdf", ".pdf"
        )
        if target is None:
            return

        try:
            pdf_path = MemberManager.generate_official_register_pdf(str(target))
        except Exception as err:
            show_message(self, "Erreur", f"Impossible de générer le registre : {err}", "error")
            return

        show_message(self, "Registre Membres", f"<b>Registre officiel des membres généré au format PDF !</b><br><br><b>Fichier :</b> {pdf_path}", "success")

    def _export_contacts_action(self):
        if not self.members_data:
            show_message(self, "Export Contacts", "Aucun membre à exporter.", "info")
            return

        csv_path = self._ask_save_path("Exporter les contacts", "Fichiers CSV (*.csv)", "contacts_membres_asbel.csv", ".csv")
        if csv_path is None:
            return

        try:
            with open(csv_path, "w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Nom", "Qualite", "Email", "Telephone", "Adresse", "DateAdmission", "StatutCotisation"])
                for member in self.members_data:
                    writer.writerow(
                        [
                            member.get("name", ""),
                            member.get("member_type", ""),
                            member.get("email", ""),
                            member.get("phone", ""),
                            member.get("address", ""),
                            member.get("admission_date", ""),
                            member.get("dues_status", ""),
                        ]
                    )
            show_message(self, "Export Contacts", f"<b>Liste de contacts exportée sous :</b><br>{csv_path}", "success")
        except Exception as err:
            show_message(self, "Erreur", f"Erreur lors de l'export : {err}", "error")

    def refresh_data(self):
        """Reload the member register from the session and refill the table."""
        if hasattr(self, "title_label") and self.title_label:
            self.title_label.setText(I18nManager.tr("members"))

        self.members_data = read_session_json(MEMBERS_FILE, [])

        if self.members_data:
            rows = []
            for member in self.members_data:
                rows.append(
                    [
                        TableManager.format_cell_item(member.get("name", "—")),
                        TableManager.format_cell_item(member.get("member_type", "—")),
                        TableManager.format_cell_item(member.get("email", "—")),
                        TableManager.format_cell_item(member.get("phone", "—")),
                        TableManager.format_cell_item(member.get("address", "—")),
                        TableManager.format_cell_item(member.get("admission_date", "—"), align="center"),
                        TableManager.format_status_item(member.get("dues_status", "En attente"), align="center"),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message="Aucun membre enregistré dans cet exercice.")
