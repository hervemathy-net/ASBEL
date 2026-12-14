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
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        self.subtitle_label = QLabel()
        actions_layout.addWidget(self.subtitle_label)

        # A lambda keeps the "checked" argument of clicked() from being taken as the member.
        self.add_button = create_button(
            I18nManager.tr("add_member"), role="secondary", icon="add", on_click=lambda: self._edit_member_dialog()
        )
        self.edit_button = create_button(
            I18nManager.tr("edit_member"), role="secondary", icon="edit", on_click=self._edit_selected_action
        )
        self.dues_button = create_button(
            I18nManager.tr("print_dues_call"), role="secondary", icon="reports", on_click=self._print_dues_call_action
        )
        self.register_button = create_button(
            I18nManager.tr("generate_member_register"), role="secondary", icon="governance", on_click=self._register_pdf_action
        )
        self.export_button = create_button(
            I18nManager.tr("export_contacts"), role="secondary", icon="export", on_click=self._export_contacts_action
        )
        self.delete_button = create_button(
            I18nManager.tr("delete_member"), role="secondary", icon="delete", on_click=self._delete_selected_action
        )

        buttons = [
            self.add_button,
            self.edit_button,
            self.dues_button,
            self.register_button,
            self.export_button,
            self.delete_button,
        ]
        actions_layout.addWidget(ResponsiveGrid(buttons, actions_frame))
        self.content_layout.addWidget(actions_frame)

        self.material_table = MaterialTable(self._get_headers())
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the members table."""
        keys = (
            "mb_col_name",
            "mb_col_type",
            "mb_col_email",
            "mb_col_phone",
            "mb_col_address",
            "mb_col_admission",
            "mb_col_dues",
        )
        return [I18nManager.tr(key) for key in keys]

    def _get_status_label(self, status: str) -> str:
        """Return the translated label of a stored dues status (the stored value stays in French)."""
        if "Payé" in status:
            return I18nManager.tr("mb_status_paid")
        if "attente" in status or "payer" in status:
            return I18nManager.tr("mb_status_pending")
        if "objet" in status:
            return I18nManager.tr("mb_status_none")
        return status

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("members"))
        self.subtitle_label.setText(I18nManager.tr("mb_subtitle"))

        buttons = (
            (self.add_button, "add_member", None),
            (self.edit_button, "edit_member", None),
            (self.dues_button, "print_dues_call", "mb_dues_tooltip"),
            (self.register_button, "generate_member_register", "mb_register_tooltip"),
            (self.export_button, "export_contacts", "mb_export_tooltip"),
            (self.delete_button, "delete_member", None),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            if tooltip_key:
                button.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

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
            show_message(self, I18nManager.tr("mb_edit_title"), I18nManager.tr("mb_none_to_edit"), "info")
            return

        current_row = self._selected_row()
        if 0 <= current_row < len(self.members_data):
            self._edit_member_dialog(self.members_data[current_row])
        else:
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("mb_select_to_edit"), "info")

    def _edit_member_dialog(self, item=None):
        """Open the member form: creation when ``item`` is None, edition otherwise."""
        if not require_fiscal_year(self, I18nManager.tr("mb_register_title")):
            return
        edit_member(self, self.members_data, item=item, on_updated=lambda: (self._save_members(), self.refresh_data()))

    def _save_members(self):
        write_session_json(MEMBERS_FILE, self.members_data)

    def _delete_member(self, item):
        """Delete a member and offer the related legal steps (Gazette / UBO)."""
        delete_member(self, self.members_data, item, on_updated=lambda: (self._save_members(), self.refresh_data()))

    def _delete_selected_action(self):
        if not self.members_data:
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("mb_none_to_delete"), "info")
            return

        current_row = self._selected_row()
        if 0 <= current_row < len(self.members_data):
            member = self.members_data[current_row]
            name = member.get("name", "—")
            member_type = member.get("member_type", "—")
            answer = QMessageBox.question(
                self,
                I18nManager.tr("mb_delete_confirm_title"),
                I18nManager.tr("mb_delete_confirm").format(name=name, member_type=member_type),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                self._delete_member(member)
        else:
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("mb_select_to_delete"), "info")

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
            show_message(self, I18nManager.tr("print_dues_call"), I18nManager.tr("mb_none_for_dues"), "info")
            return

        current_row = self._selected_row()
        if not 0 <= current_row < len(self.members_data):
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("mb_select_for_dues"), "info")
            return

        member = Member.from_dict(self.members_data[current_row])
        year = get_organization_metadata()["year"]
        safe_name = "".join(char if char.isalnum() else "_" for char in member.name).strip("_") or "Membre"
        target = self._ask_save_path(
            I18nManager.tr("mb_dues_save"),
            I18nManager.tr("pdf_files_filter"),
            f"{year}-Appel_Cotisation_{safe_name}.pdf",
            ".pdf",
        )
        if target is None:
            return

        try:
            pdf_path = MemberManager.generate_dues_call_pdf(member, str(target))
        except Exception as err:
            show_message(self, I18nManager.tr("error"), I18nManager.tr("mb_dues_failed").format(error=err), "error")
            return

        show_message(
            self, I18nManager.tr("print_dues_call"), I18nManager.tr("mb_dues_done").format(path=pdf_path), "success"
        )

    def _register_pdf_action(self):
        if not self.members_data:
            show_message(self, I18nManager.tr("generate_member_register"), I18nManager.tr("mb_none_for_register"), "info")
            return

        year = get_organization_metadata()["year"]
        target = self._ask_save_path(
            I18nManager.tr("mb_register_save"),
            I18nManager.tr("pdf_files_filter"),
            f"{year}-Registre_Officiel_Membres.pdf",
            ".pdf",
        )
        if target is None:
            return

        try:
            pdf_path = MemberManager.generate_official_register_pdf(str(target))
        except Exception as err:
            show_message(self, I18nManager.tr("error"), I18nManager.tr("mb_register_failed").format(error=err), "error")
            return

        show_message(
            self,
            I18nManager.tr("generate_member_register"),
            I18nManager.tr("mb_register_done").format(path=pdf_path),
            "success",
        )

    def _export_contacts_action(self):
        if not self.members_data:
            show_message(self, I18nManager.tr("export_contacts"), I18nManager.tr("mb_none_to_export"), "info")
            return

        csv_path = self._ask_save_path(
            I18nManager.tr("mb_export_save"), I18nManager.tr("mb_csv_filter"), "contacts_membres_asbel.csv", ".csv"
        )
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
            show_message(
                self, I18nManager.tr("export_contacts"), I18nManager.tr("mb_export_done").format(path=csv_path), "success"
            )
        except Exception as err:
            show_message(self, I18nManager.tr("error"), I18nManager.tr("mb_export_failed").format(error=err), "error")

    def refresh_data(self):
        """Reload the member register from the session and refill the table."""
        self.retranslate_ui()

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
                        TableManager.format_status_item(
                            self._get_status_label(str(member.get("dues_status", "En attente"))), align="center"
                        ),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("mb_empty_table"))
