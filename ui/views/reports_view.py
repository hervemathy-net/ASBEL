"""
Reports View — ASB€L v0.7.64
Generation of the legally required PDF reports and annexes (journal, annexes 7 and 8, budget).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import shutil
from decimal import Decimal
from pathlib import Path

from core.managers.budget import BudgetManager
from core.managers.fiscal_year import FiscalYearManager
from core.managers.i18n import I18nManager
from core.managers.pdf_report import PdfReportManager
from core.managers.session import SessionManager
from core.utils.filenames import BUDGET_FILE, DOCUMENTS_DIR, JOURNAL_FILE, META_FILE
from core.utils.money import to_money
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.budget_dialogs import edit_budget
from ui.dialogs.detail_dialogs import show_supporting_document
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers.factory import create_button
from ui.managers.print import PrintManager
from ui.managers.table import TableManager
from ui.qt_compat import QFrame, QLabel, QVBoxLayout
from ui.utils.background import run_in_background

# Reports of the table: key -> (file name without year and extension, title key, description key)
REPORTS = {
    "annex_8": ("Annexe_8_Recettes_Depenses", "report_title_annex_8", "report_desc_annex_8"),
    "annex_7": ("Annexe_7_Etat_Patrimoine", "report_title_annex_7", "report_desc_annex_7"),
    "journal": ("Livre_Journal_Complet", "report_title_journal", "report_desc_journal"),
    "budget": ("Budget_Previsionnel", "report_title_budget", "report_desc_budget"),
}


class ReportsView(BaseResponsiveView):
    """List of the generated reports, with the actions generating each PDF report."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.reports_data = []
        self._build_contents()

    def _build_contents(self):
        # The texts are written by retranslate_ui, called by refresh_data.
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        self.subtitle = QLabel()
        actions_layout.addWidget(self.subtitle)

        self.btn_journal = create_button(I18nManager.tr("full_journal_pdf"), role="secondary", icon="journal", on_click=self._journal_pdf_action)
        self.btn_annex_8 = create_button(I18nManager.tr("annex_8_pdf"), role="secondary", icon="reports", on_click=self._annex_8_action)
        self.btn_annex_7 = create_button(I18nManager.tr("annex_7_pdf"), role="secondary", icon="governance", on_click=self._annex_7_action)
        self.btn_budget_edit = create_button(I18nManager.tr("budget_enter"), role="secondary", icon="cash", on_click=self._budget_edit_action)
        self.btn_budget = create_button(I18nManager.tr("budget_pdf"), role="secondary", icon="pdf", on_click=self._budget_pdf_action)

        grid = ResponsiveGrid([self.btn_journal, self.btn_annex_8, self.btn_annex_7, self.btn_budget_edit, self.btn_budget], actions_frame)
        actions_layout.addWidget(grid)
        self.content_layout.addWidget(actions_frame)
        self.actions_frame = actions_frame

        self.material_table = MaterialTable(self._column_titles())
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _column_titles(self) -> list:
        """Return the headers of the table of reports in the active language."""
        return [
            I18nManager.tr("report_col_title"),
            I18nManager.tr("report_col_date"),
            I18nManager.tr("report_col_description"),
            I18nManager.tr("report_col_amount"),
            I18nManager.tr("report_col_status"),
        ]

    def retranslate_ui(self):
        """Write the texts of the active language into the title, the buttons and the table headers."""
        self.title_label.setText(I18nManager.tr("reports"))
        self.subtitle.setText(I18nManager.tr("reports_subtitle"))
        # The label stays short (see CONVENTIONS.md); the detail goes into the tooltip.
        buttons = (
            (self.btn_journal, "full_journal_pdf", "report_desc_journal"),
            (self.btn_annex_8, "annex_8_pdf", "report_desc_annex_8"),
            (self.btn_annex_7, "annex_7_pdf", "report_desc_annex_7"),
            (self.btn_budget, "budget_pdf", "report_desc_budget"),
        )
        for button, text_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(text_key))
            button.setToolTip(I18nManager.tr(tooltip_key))
        self.btn_budget_edit.setText(I18nManager.tr("budget_enter"))
        self.btn_budget_edit.setToolTip(I18nManager.tr("budget_enter_tooltip"))
        self.material_table.setHorizontalHeaderLabels(self._column_titles())

    def _on_cell_double_clicked(self, row, col):
        if not self.reports_data or row < 0 or row >= len(self.reports_data):
            return
        report = self.reports_data[row]
        file_name = report.get("file_name", "")
        if file_name:
            pdf_path = SessionManager.get_path(DOCUMENTS_DIR) / file_name
            if pdf_path.exists():
                PrintManager.preview_pdf(self, str(pdf_path))
            else:
                show_supporting_document(self, file_name)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _load_journal(self) -> list:
        """Return the journal entries of the active session (empty list when there are none)."""
        return read_session_json(JOURNAL_FILE, [])

    def _opening_balances(self) -> tuple:
        """Return the bank and cash balances on 1 January of the active fiscal year."""
        meta = read_session_json(META_FILE, {})
        return to_money(meta.get("initial_bank_balance")), to_money(meta.get("initial_cash_balance"))

    def _file_name(self, key: str) -> str:
        """Return the name of the PDF of a report for the active fiscal year (``<year>-<report>.pdf``)."""
        year = get_organization_metadata().get("year", datetime.date.today().year)
        return f"{year}-{REPORTS[key][0]}.pdf"

    def _key_amount(self, key: str) -> Decimal:
        """
        Compute the key amount shown in the table for a report.

        Args:
            key: Report key, see ``REPORTS``.

        Returns:
            Total income (journal), net result (annex 8), total assets (annex 7) or planned balance (budget).
        """
        if key == "budget":
            amounts = BudgetManager.load_amounts()
            income = sum((value for code, value in amounts.items() if code.startswith("7")), Decimal("0.00"))
            expense = sum((value for code, value in amounts.items() if not code.startswith("7")), Decimal("0.00"))
            return to_money(income - expense)

        journal = self._load_journal()
        if key == "journal":
            return to_money(sum((to_money(entry.get("income")) for entry in journal), Decimal("0.00")))

        initial_bank, initial_cash = self._opening_balances()
        totals = FiscalYearManager.calculate_totals_and_carryover(journal, initial_bank, initial_cash)
        return to_money(totals["net_result"] if key == "annex_8" else totals["total_treasury"])

    def _export_report(self, key, generate):
        """
        Ask where to save a PDF report, generate it, archive a copy in the session and preview it.

        The texts come from the translation keys ``report_action_<key>``, ``report_dialog_<key>``,
        ``report_name_<key>`` and ``report_done_<key>``.

        Args:
            key: Report key, see ``REPORTS``.
            generate: Function taking the target path and returning the path of the generated PDF.
        """
        if not require_fiscal_year(self, I18nManager.tr(f"report_action_{key}")):
            return

        default_name = self._file_name(key)
        target_path = ask_file_path(
            self, I18nManager.tr(f"report_dialog_{key}"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=default_name
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        # The PDF is built in a worker thread so that the interface stays responsive
        self.actions_frame.setEnabled(False)
        run_in_background(
            lambda: generate(target_path),
            lambda out_file: self._finish_export(out_file, key),
            self._fail_export,
        )

    def _finish_export(self, out_file, key):
        """Archive a copy of the generated PDF in the session, refresh the table and preview the report."""
        self.actions_frame.setEnabled(True)
        default_name = self._file_name(key)

        # Copy kept in the .asbel container under the standard name, so that the table can find it
        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        docs_dir.mkdir(parents=True, exist_ok=True)
        archive_path = docs_dir / default_name
        if Path(out_file).resolve() != archive_path.resolve():
            shutil.copy(out_file, archive_path)

        self.refresh_data()
        show_message(
            self,
            I18nManager.tr(f"report_name_{key}"),
            f"<b>{I18nManager.tr(f'report_done_{key}')}</b><br><br><b>{I18nManager.tr('location')}</b><br>{out_file}",
            "success",
        )
        PrintManager.preview_pdf(self, out_file)

    def _fail_export(self, err):
        """Re-enable the actions and report the failure of the generation."""
        self.actions_frame.setEnabled(True)
        show_message(self, I18nManager.tr("error"), I18nManager.tr("report_failed").format(error=err), "error")

    def _journal_pdf_action(self):
        self._export_report(
            "journal",
            lambda path: PdfReportManager.generate_journal_pdf(self._load_journal(), get_organization_metadata(), path),
        )

    def _annex_8_action(self):
        self._export_report(
            "annex_8",
            lambda path: PdfReportManager.generate_annex_8_pdf(self._load_journal(), get_organization_metadata(), path),
        )

    def _annex_7_action(self):
        self._export_report(
            "annex_7",
            lambda path: PdfReportManager.generate_annex_7_pdf(get_organization_metadata(), path, self._load_journal(), *self._opening_balances()),
        )

    def _budget_edit_action(self):
        edit_budget(self)

    def _budget_pdf_action(self):
        amounts = BudgetManager.load_amounts()
        if not amounts:
            show_message(
                self,
                I18nManager.tr("budget_forecast_title"),
                I18nManager.tr("budget_missing").format(button=I18nManager.tr("budget_enter")),
                "info",
            )
            return

        self._export_report(
            "budget",
            lambda path: PdfReportManager.generate_budget_pdf(get_organization_metadata(), path, amounts),
        )

    def refresh_data(self):
        """Rebuild the table of reports (empty when no fiscal year is open)."""
        self.retranslate_ui()

        reports = []
        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        for key, (_name, title_key, description_key) in REPORTS.items():
            file_name = self._file_name(key)
            pdf_path = docs_dir / file_name
            if not pdf_path.is_file():
                continue

            # The report is outdated when the data it is built from changed after its generation
            source_path = SessionManager.get_path(BUDGET_FILE if key == "budget" else JOURNAL_FILE)
            is_current = not source_path.exists() or source_path.stat().st_mtime <= pdf_path.stat().st_mtime
            reports.append(
                {
                    "title": I18nManager.tr(title_key),
                    "date": datetime.date.fromtimestamp(pdf_path.stat().st_mtime).strftime("%Y-%m-%d"),
                    "description": I18nManager.tr(description_key),
                    "amount": float(self._key_amount(key)),
                    "status": "current" if is_current else "outdated",
                    "file_name": file_name,
                }
            )

        self.reports_data = reports

        if reports:
            rows = []
            for report in reports:
                rows.append(
                    [
                        TableManager.format_cell_item(report.get("title", "—")),
                        TableManager.format_cell_item(report.get("date", "—"), align="center"),
                        TableManager.format_cell_item(report.get("description", "—")),
                        TableManager.format_amount_item(report.get("amount", 0)),
                        TableManager.format_status_item(
                            I18nManager.tr(f"report_status_{report['status']}"),
                            status_type="success" if report["status"] == "current" else "warning",
                            align="center",
                        ),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("reports_empty"))
