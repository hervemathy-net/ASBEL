"""
Governance View — ASB€L
Register of general assemblies and board minutes, with legal formalities shortcuts.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import html
from pathlib import Path

from core.managers.governance import GovernanceManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import (
    get_governance_kind_label,
    get_governance_status_label,
    show_entry_details,
)
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.governance_dialogs import draft_minutes, edit_convocation, edit_voting_rules
from ui.dialogs.legal_dialogs import show_deadlines_calendar
from ui.dialogs.messages import ask_confirmation, show_message
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import QFrame, QLabel, QVBoxLayout


class GovernanceView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.governance_data = []
        # Rows of the table: ("act", act dictionary) or ("convocation", Convocation)
        self.entries: list[tuple[str, object]] = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        self.subtitle_label = QLabel()
        act_layout.addWidget(self.subtitle_label)

        self.convocation_button = create_button(
            I18nManager.tr("gov_convocation_button"), role="secondary", icon="calendar", on_click=lambda: edit_convocation(self)
        )
        self.rules_button = create_button(I18nManager.tr("gov_rules_button"), role="secondary", icon="edit", on_click=lambda: edit_voting_rules(self))
        self.draft_button = create_button(I18nManager.tr("draft_ag_minutes"), role="secondary", icon="new", on_click=self._draft_minutes_dialog)
        self.calendar_button = create_button(
            I18nManager.tr("legal_calendar"), role="secondary", icon="calendar", on_click=lambda: show_deadlines_calendar(self)
        )
        self.delete_button = create_button(I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._delete_selected_action)
        buttons = [
            self.convocation_button,
            self.rules_button,
            self.draft_button,
            self.calendar_button,
            self.delete_button,
        ]
        act_layout.addWidget(ResponsiveGrid(buttons, parent=act_frame))
        self.content_layout.addWidget(act_frame)

        self.material_table = MaterialTable(self._get_headers())
        tbl_w = self.material_table.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the acts table."""
        keys = ("gov_col_kind", "gov_col_date", "gov_col_body", "gov_col_file", "gov_col_status")
        return [I18nManager.tr(key) for key in keys]

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("governance"))
        self.subtitle_label.setText(I18nManager.tr("gov_subtitle"))

        buttons = (
            (self.convocation_button, "gov_convocation_button", "gov_convocation_tooltip"),
            (self.rules_button, "gov_rules_button", "gov_rules_tooltip"),
            (self.draft_button, "draft_ag_minutes", "gov_draft_tooltip"),
            (self.calendar_button, "legal_calendar", "gov_calendar_tooltip"),
            (self.delete_button, "delete", "gov_delete_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            button.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _on_cell_double_clicked(self, row, col):
        if not 0 <= row < len(self.entries):
            return
        kind, item = self.entries[row]
        if kind == "act":
            show_entry_details(self, item, sheet_type="governance", on_delete=self._delete_act)
        else:
            self._show_convocation(item)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    @staticmethod
    def _entry_date(entry) -> str:
        """Return the date used to sort a row of the table."""
        kind, item = entry
        return str(item.get("date", "")) if kind == "act" else item.meeting_date

    def _has_minutes(self, convocation) -> bool:
        """Tell whether minutes were already drafted from a convocation."""
        for act in self.governance_data:
            if act.get("kind") == convocation.kind and convocation.meeting_date in (act.get("date"), act.get("convocation_date")):
                return True
        return False

    def _build_entries(self) -> list[tuple[str, object]]:
        """List the acts and the convocations still waiting for their minutes, most recent first."""
        entries: list[tuple[str, object]] = [("act", act) for act in self.governance_data]
        for convocation in GovernanceManager.load_convocations():
            if not self._has_minutes(convocation):
                entries.append(("convocation", convocation))
        entries.sort(key=self._entry_date, reverse=True)
        return entries

    def _show_convocation(self, convocation):
        """Show the details of a convocation."""
        agenda = "<br>".join(f"{number}. {html.escape(point.title)}" for number, point in enumerate(convocation.agenda, 1))
        message = I18nManager.tr("gov_conv_detail").format(
            kind=get_governance_kind_label(convocation.kind),
            date=convocation.meeting_date,
            time=convocation.meeting_time or "—",
            location=html.escape(convocation.location or "—"),
            agenda=agenda,
        )
        show_message(self, I18nManager.tr("gov_conv_title"), message, "info")

    def _delete_convocation(self, convocation):
        """Delete a convocation after confirmation."""
        message = I18nManager.tr("gov_conv_delete_confirm").format(kind=get_governance_kind_label(convocation.kind), date=convocation.meeting_date)
        if not ask_confirmation(self, I18nManager.tr("gov_delete_confirm_title"), message):
            return
        convocations = GovernanceManager.load_convocations()
        if convocation in convocations:
            convocations.remove(convocation)
        if GovernanceManager.save_convocations(convocations):
            self.refresh_data()
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("gov_conv_deleted"), "success")
        else:
            show_message(self, I18nManager.tr("error"), I18nManager.tr("gov_conv_failed"), "error")

    def _draft_minutes_dialog(self):
        act = draft_minutes(self)
        if act:
            self.governance_data.append(act)
            self._save_acts()
            self.refresh_data()

    def _delete_act(self, act):
        if not require_fiscal_year(self, I18nManager.tr("gov_delete_title_req")):
            return
        if act in self.governance_data:
            self._remove_act(act)
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("gov_act_deleted"), "success")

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
            SessionManager.get_logger().warning("Cannot delete %s: %s", archive_path, err)

    def _delete_selected_action(self):
        if not require_fiscal_year(self, I18nManager.tr("gov_delete_title_req")):
            return

        if not self.entries:
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("gov_none_to_delete"), "info")
            return

        table = self.material_table.get_widget(self.container)
        current_row = table.currentRow() if table else -1

        if 0 <= current_row < len(self.entries):
            kind, act = self.entries[current_row]
            if kind == "convocation":
                self._delete_convocation(act)
                return
            if ask_confirmation(
                self,
                I18nManager.tr("gov_delete_confirm_title"),
                I18nManager.tr("gov_delete_confirm").format(kind=get_governance_kind_label(str(act.get("kind", "—"))), date=act.get("date", "—")),
            ):
                self._remove_act(act)
                show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("gov_act_deleted"), "success")
        else:
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("gov_select_to_delete"), "info")

    def refresh_data(self):
        self.retranslate_ui()
        self.governance_data = GovernanceManager.load_governance_acts()
        self.entries = self._build_entries()

        if self.entries:
            rows = []
            for kind, item in self.entries:
                if kind == "act":
                    kind_item = TableManager.format_cell_item(get_governance_kind_label(str(item.get("kind", "—"))))
                    date_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                    body_item = TableManager.format_cell_item(item.get("body", "—"))
                    file_item = TableManager.format_cell_item(item.get("file_name", "PV_AG.pdf"), align="center")
                    status_item = TableManager.format_status_item(get_governance_status_label(str(item.get("status", "—"))), align="center")
                else:
                    kind_item = TableManager.format_cell_item(get_governance_kind_label(item.kind))
                    date_item = TableManager.format_cell_item(item.meeting_date, align="center")
                    body_item = TableManager.format_cell_item(item.location or "—")
                    file_item = TableManager.format_cell_item("—", align="center")
                    status_item = TableManager.format_status_item(I18nManager.tr("gov_status_convened"), align="center")
                rows.append([kind_item, date_item, body_item, file_item, status_item])
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("gov_empty_table"))
