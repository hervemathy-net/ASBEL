"""
Members Dues View — ASB€L
Member register and dues, with editing, dedicated columns and legal deadline reminders (Gazette / UBO).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import csv
import webbrowser
from decimal import Decimal
from pathlib import Path
from urllib.parse import quote

from core.managers.dues_reconciliation import DuesReconciliationManager
from core.managers.i18n import I18nManager
from core.managers.member import MemberManager
from core.models.member import DUES_DUE, DUES_NOT_APPLICABLE, DUES_PAID, DUES_PENDING, Member
from core.utils.filenames import JOURNAL_FILE, MEMBERS_FILE
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json, write_session_json
from core.utils.structured_reference import is_reference_of_year, next_structured_reference
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.member_dialogs import delete_member, edit_member, get_dues_status_label, get_role_label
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
        self.add_button = create_button(I18nManager.tr("add_member"), role="secondary", icon="add", on_click=lambda: self._edit_member_dialog())
        self.edit_button = create_button(I18nManager.tr("edit_member"), role="secondary", icon="edit", on_click=self._edit_selected_action)
        self.dues_button = create_button(I18nManager.tr("print_dues_call"), role="secondary", icon="reports", on_click=self._print_dues_call_action)
        self.register_button = create_button(
            I18nManager.tr("generate_member_register"), role="secondary", icon="governance", on_click=self._register_pdf_action
        )
        self.export_button = create_button(I18nManager.tr("export_contacts"), role="secondary", icon="export", on_click=self._export_contacts_action)
        self.delete_button = create_button(I18nManager.tr("delete_member"), role="secondary", icon="delete", on_click=self._delete_selected_action)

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

        # Double click on the dues status (column 6): paid -> pending -> not applicable -> paid
        if col == 6:
            current_status = str(member.get("dues_status", DUES_PENDING))
            if current_status == DUES_PAID:
                member["dues_status"] = DUES_PENDING
            elif current_status in (DUES_PENDING, DUES_DUE):
                member["dues_status"] = DUES_NOT_APPLICABLE
            else:
                member["dues_status"] = DUES_PAID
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
            member_type = get_role_label(str(member.get("member_type", "—")))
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

    @staticmethod
    def _open_mail(address: str, subject: str, body: str) -> bool:
        """Open the default mail client with a prefilled message. Return False when it cannot be opened."""
        body_crlf = body.replace("\n", "\r\n")
        url = f"mailto:{quote(address, safe='@')}?subject={quote(subject, safe='')}&body={quote(body_crlf, safe='')}"
        return webbrowser.open(url)

    def _send_dues_call_action(self):
        """Open a prefilled e-mail with the dues call (amount, bank details and structured communication)."""
        if not self.members_data:
            show_message(self, I18nManager.tr("print_dues_call"), I18nManager.tr("mb_none_for_dues"), "info")
            return

        current_row = self._selected_row()
        if not 0 <= current_row < len(self.members_data):
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("mb_select_for_dues"), "info")
            return

        member_data = self.members_data[current_row]
        member = Member.from_dict(member_data)
        if member.dues_amount <= Decimal("0.00"):
            show_message(self, I18nManager.tr("print_dues_call"), I18nManager.tr("mb_dues_zero").format(name=member.name), "info")
            return
        if not member.email.strip():
            show_message(self, I18nManager.tr("print_dues_call"), I18nManager.tr("mb_dues_no_email").format(name=member.name), "info")
            return
        if not require_fiscal_year(self, I18nManager.tr("mb_action_dues")):
            return

        org = get_organization_metadata()
        year = org["year"]
        reference = str(member_data.get("structured_reference", ""))
        if not is_reference_of_year(reference, year):
            reference = next_structured_reference(year)
            member_data["structured_reference"] = reference
            self._save_members()

        org_name = org.get("name") or I18nManager.tr("org_default_name")
        amount = f"{member.dues_amount:.2f}".replace(".", ",") + " €"
        subject = I18nManager.tr("mb_dues_subject").format(year=year, org=org_name)
        body = I18nManager.tr("mb_dues_body").format(
            name=member.name, year=year, org=org_name, amount=amount, iban=org.get("iban") or "—", reference=reference
        )
        if not self._open_mail(member.email.strip(), subject, body):
            show_message(self, I18nManager.tr("error"), I18nManager.tr("mb_dues_mail_failed"), "error")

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

        csv_path = self._ask_save_path(I18nManager.tr("mb_export_save"), I18nManager.tr("mb_csv_filter"), "contacts_membres_asbel.csv", ".csv")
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
                            get_role_label(str(member.get("member_type", ""))),
                            member.get("email", ""),
                            member.get("phone", ""),
                            member.get("address", ""),
                            member.get("admission_date", ""),
                            get_dues_status_label(str(member.get("dues_status", ""))),
                        ]
                    )
            show_message(self, I18nManager.tr("export_contacts"), I18nManager.tr("mb_export_done").format(path=csv_path), "success")
        except Exception as err:
            show_message(self, I18nManager.tr("error"), I18nManager.tr("mb_export_failed").format(error=err), "error")

    def refresh_data(self):
        """Reload the member register from the session and refill the table."""
        self.retranslate_ui()

        self.members_data = read_session_json(MEMBERS_FILE, [])

        # Dues paid by transfer with the structured communication are recognised in the journal
        is_frozen = getattr(self.window(), "fiscal_year_frozen", False)
        if self.members_data and not is_frozen and DuesReconciliationManager.match_payments(self.members_data, read_session_json(JOURNAL_FILE, [])):
            self._save_members()

        if self.members_data:
            rows = []
            for member in self.members_data:
                rows.append(
                    [
                        TableManager.format_cell_item(member.get("name", "—")),
                        TableManager.format_cell_item(get_role_label(str(member.get("member_type", "—")))),
                        TableManager.format_cell_item(member.get("email", "—")),
                        TableManager.format_cell_item(member.get("phone", "—")),
                        TableManager.format_cell_item(member.get("address", "—")),
                        TableManager.format_cell_item(member.get("admission_date", "—"), align="center"),
                        TableManager.format_status_item(get_dues_status_label(str(member.get("dues_status", DUES_PENDING))), align="center"),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("mb_empty_table"))
