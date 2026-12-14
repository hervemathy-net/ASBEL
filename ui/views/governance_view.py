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
from core.models.governance import (
    REGISTRY_NOT_REQUIRED,
    REGISTRY_TO_FILE,
    RESOLUTION_APPROVED,
    AssemblyResolution,
    GeneralAssembly,
)
from core.utils.filenames import DOCUMENTS_DIR, MEMBERS_FILE
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import (
    GOVERNANCE_KIND_KEYS,
    GOVERNANCE_STATUS_KEYS,
    get_governance_kind_label,
    get_governance_status_label,
    show_entry_details,
)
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
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        self.subtitle_label = QLabel()
        act_layout.addWidget(self.subtitle_label)

        self.draft_button = create_button(
            I18nManager.tr("draft_ag_minutes"), role="secondary", icon="new", on_click=self._draft_minutes_dialog
        )
        self.publish_button = create_button(
            I18nManager.tr("publish_gazette"), role="secondary", icon="export", on_click=self._publish_gazette_dialog
        )
        self.calendar_button = create_button(
            I18nManager.tr("legal_calendar"), role="secondary", icon="calendar", on_click=lambda: show_deadlines_calendar(self)
        )
        self.ubo_button = create_button(
            I18nManager.tr("ubo_administrators"), role="secondary", icon="members", on_click=self._ubo_register_dialog
        )
        self.delete_button = create_button(
            I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._delete_selected_action
        )
        buttons = [self.draft_button, self.publish_button, self.calendar_button, self.ubo_button, self.delete_button]
        act_layout.addWidget(ResponsiveGrid(buttons, act_frame))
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
            (self.draft_button, "draft_ag_minutes", "gov_draft_tooltip"),
            (self.publish_button, "publish_gazette", "gov_publish_tooltip"),
            (self.calendar_button, "legal_calendar", "gov_calendar_tooltip"),
            (self.ubo_button, "ubo_administrators", "gov_ubo_tooltip"),
            (self.delete_button, "delete", "gov_delete_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            button.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _on_cell_double_clicked(self, row, col):
        if not self.governance_data or row < 0 or row >= len(self.governance_data):
            return
        act = self.governance_data[row]
        show_entry_details(self, act, sheet_type="governance", on_delete=self._delete_act)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _draft_minutes_dialog(self):
        if not require_fiscal_year(self, I18nManager.tr("gov_draft_title")):
            return

        dlg = DialogManager.create_dialog(self, I18nManager.tr("gov_minutes_dialog"), min_width=540, min_height=500)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel(I18nManager.tr("gov_minutes_header"))
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        form = QFormLayout()
        form.setVerticalSpacing(10)

        combo_kind = QComboBox()
        for kind_code, kind_key in GOVERNANCE_KIND_KEYS.items():
            combo_kind.addItem(I18nManager.tr(kind_key), kind_code)

        txt_date = QLineEdit(datetime.date.today().strftime("%Y-%m-%d"))

        txt_organ = QLineEdit(I18nManager.tr("gov_default_organ"))

        # Default attendance: number of full members registered in the session
        members = read_session_json(MEMBERS_FILE, [])
        member_stats = GovernanceManager.calculate_member_stats(members if isinstance(members, list) else [])
        default_present = max(1, member_stats["effective"])

        txt_present = QLineEdit(str(default_present))
        txt_represented = QLineEdit("0")

        txt_resolutions = QTextEdit()
        txt_resolutions.setPlaceholderText(I18nManager.tr("gov_resolutions_placeholder"))
        txt_resolutions.setText(I18nManager.tr("gov_default_resolutions"))

        combo_status = QComboBox()
        for status_code, status_key in GOVERNANCE_STATUS_KEYS.items():
            combo_status.addItem(I18nManager.tr(status_key), status_code)

        form.addRow(I18nManager.tr("gov_field_kind"), combo_kind)
        form.addRow(I18nManager.tr("gov_field_date"), txt_date)
        form.addRow(I18nManager.tr("gov_field_organ"), txt_organ)
        form.addRow(I18nManager.tr("gov_field_present"), txt_present)
        form.addRow(I18nManager.tr("gov_field_represented"), txt_represented)
        form.addRow(I18nManager.tr("gov_field_resolutions"), txt_resolutions)
        form.addRow(I18nManager.tr("gov_field_status"), combo_status)

        layout.addLayout(form)

        def save_minutes():
            # The act stores language-independent codes; the content of the PDF follows the active language.
            kind = str(combo_kind.currentData())
            status = str(combo_status.currentData())

            try:
                date_text = datetime.date.fromisoformat(txt_date.text().strip()).isoformat()
            except ValueError:
                show_message(dlg, I18nManager.tr("gov_date_invalid_title"), I18nManager.tr("gov_date_invalid"), "error")
                return

            try:
                present = int(txt_present.text().strip())
                represented = int(txt_represented.text().strip() or "0")
            except ValueError:
                present, represented = 0, -1
            if present < 1 or represented < 0:
                show_message(
                    dlg,
                    I18nManager.tr("gov_count_invalid_title"),
                    I18nManager.tr("gov_count_invalid"),
                    "error",
                )
                return

            assembly = GeneralAssembly(
                assembly_type=kind.upper(),
                meeting_date=date_text,
                location=I18nManager.tr("gov_default_location"),
                members_present=present,
                members_represented=represented,
                registry_status=REGISTRY_TO_FILE if status == "to_publish" else REGISTRY_NOT_REQUIRED,
                body=txt_organ.text().strip(),
            )

            # The field lists the resolutions that were adopted: each line is therefore approved, and
            # there is no vote per resolution.
            lines = txt_resolutions.toPlainText().strip().split("\n")
            resolutions = [
                AssemblyResolution(
                    title=I18nManager.tr("gov_resolution_default_title"), description=line.strip(), status=RESOLUTION_APPROVED
                )
                for line in lines
                if line.strip()
            ]

            if not resolutions:
                resolutions.append(
                    AssemblyResolution(
                        title=I18nManager.tr("gov_resolution_fallback_title"),
                        description=I18nManager.tr("gov_resolution_fallback_text"),
                        status=RESOLUTION_APPROVED,
                    )
                )

            default_name = f"{date_text[:4]}-PV_{assembly.assembly_type}_{date_text}.pdf"
            path = ask_file_path(
                dlg, I18nManager.tr("gov_save_dialog"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=default_name
            )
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
                show_message(dlg, I18nManager.tr("error"), I18nManager.tr("gov_pv_failed").format(error=err), "error")
                return
            pdf_name = Path(pdf_path).name

            act = {
                "kind": kind,
                "date": date_text,
                "body": txt_organ.text().strip(),
                "file_name": pdf_name,
                "status": status,
                "resolutions": txt_resolutions.toPlainText().strip(),
            }

            self.governance_data.append(act)
            self._save_acts()
            self.refresh_data()

            show_message(
                dlg,
                I18nManager.tr("gov_pv_saved_title"),
                I18nManager.tr("gov_pv_saved").format(path=pdf_path),
                "success",
            )
            dlg.accept()

        buttons = QHBoxLayout()
        buttons.addWidget(
            create_button(
                I18nManager.tr("gov_save_pv"),
                role="primary",
                icon="save",
                tooltip=I18nManager.tr("gov_save_pv_tooltip"),
                on_click=save_minutes,
            ),
            2,
        )
        buttons.addWidget(create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject), 1)
        layout.addLayout(buttons)

        dlg.exec()

    def _publish_gazette_dialog(self):
        dlg = DialogManager.create_dialog(self, I18nManager.tr("gov_gazette_title"), min_width=560, min_height=420)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel(I18nManager.tr("gov_gazette_header"))
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        guide_label = QLabel(I18nManager.tr("gov_gazette_guide"))
        guide_label.setWordWrap(True)
        layout.addWidget(guide_label)

        layout.addWidget(create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept))

        dlg.exec()

    def _ubo_register_dialog(self):
        dlg = DialogManager.create_dialog(self, I18nManager.tr("gov_ubo_title"), min_width=540, min_height=380)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel(I18nManager.tr("gov_ubo_header"))
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        ubo_label = QLabel(I18nManager.tr("gov_ubo_text"))
        ubo_label.setWordWrap(True)
        layout.addWidget(ubo_label)

        layout.addWidget(create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept))

        dlg.exec()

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

        if not self.governance_data:
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("gov_none_to_delete"), "info")
            return

        table = self.material_table.get_widget(self.container)
        current_row = table.currentRow() if table else -1

        if 0 <= current_row < len(self.governance_data):
            act = self.governance_data[current_row]
            if ask_confirmation(
                self,
                I18nManager.tr("gov_delete_confirm_title"),
                I18nManager.tr("gov_delete_confirm").format(
                    kind=get_governance_kind_label(str(act.get("kind", "—"))), date=act.get("date", "—")
                ),
            ):
                self._remove_act(act)
                show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("gov_act_deleted"), "success")
        else:
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("gov_select_to_delete"), "info")

    def refresh_data(self):
        self.retranslate_ui()
        self.governance_data = GovernanceManager.load_governance_acts()

        if self.governance_data:
            rows = []
            for act in self.governance_data:
                kind_item = TableManager.format_cell_item(get_governance_kind_label(str(act.get("kind", "—"))))
                date_item = TableManager.format_cell_item(act.get("date", "—"), align="center")
                body_item = TableManager.format_cell_item(act.get("body", "—"))
                file_item = TableManager.format_cell_item(act.get("file_name", "PV_AG.pdf"), align="center")
                status_item = TableManager.format_status_item(
                    get_governance_status_label(str(act.get("status", "—"))), align="center"
                )
                rows.append([kind_item, date_item, body_item, file_item, status_item])
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("gov_empty_table"))
