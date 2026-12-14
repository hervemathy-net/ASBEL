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

# Reports of the table: key -> (file name without year and extension, title, description)
REPORTS = {
    "annex_8": ("Annexe_8_Recettes_Depenses", "Annexe 8 — Recettes et Dépenses PDF", "Compte de résultats légal A4 Portrait (PCMN)"),
    "annex_7": ("Annexe_7_Etat_Patrimoine", "Annexe 7 — État du Patrimoine PDF", "Bilan synthétique simplifié A4 Portrait"),
    "journal": ("Livre_Journal_Complet", "Livre-Journal Annuel PDF", "Chronologie complète A4 Paysage"),
    "budget": ("Budget_Previsionnel", "Budget Prévisionnel PDF", "Recettes et dépenses prévues par compte A4 Portrait"),
}


class ReportsView(BaseResponsiveView):
    """List of the generated reports, with the actions generating each PDF report."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.reports_data = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel("Générateur de Rapports et Annexes PDF")
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        subtitle = QLabel("<b>Édition des Documents Légalement Requis :</b>")
        actions_layout.addWidget(subtitle)

        btn_journal = create_button(I18nManager.tr("full_journal_pdf"), role="secondary", icon="journal", on_click=self._journal_pdf_action)
        btn_annex_8 = create_button(I18nManager.tr("annex_8_pdf"), role="secondary", icon="reports", on_click=self._annex_8_action)
        btn_annex_7 = create_button(I18nManager.tr("annex_7_pdf"), role="secondary", icon="governance", on_click=self._annex_7_action)
        btn_budget_edit = create_button("Saisir le Budget Prévisionnel", role="secondary", icon="cash", on_click=self._budget_edit_action)
        btn_budget = create_button("Budget Prévisionnel Exercice PDF", role="secondary", icon="pdf", on_click=self._budget_pdf_action)

        grid = ResponsiveGrid([btn_journal, btn_annex_8, btn_annex_7, btn_budget_edit, btn_budget], actions_frame)
        actions_layout.addWidget(grid)
        self.content_layout.addWidget(actions_frame)
        self.actions_frame = actions_frame

        self.material_table = MaterialTable(["Titre du Rapport / Document", "Date Génération", "Description / Format", "Montant Clé (€)", "Statut Impression"])
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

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

    def _export_report(self, action_title, dialog_title, default_name, generate, message_title, success_text):
        """
        Ask where to save a PDF report, generate it, archive a copy in the session and preview it.

        Args:
            action_title: Action name shown when no fiscal year is open.
            dialog_title: Title of the file picker.
            default_name: Suggested file name, also the name of the copy archived in the session.
            generate: Function taking the target path and returning the path of the generated PDF.
            message_title: Title of the confirmation message.
            success_text: Sentence announcing the success, shown in bold.
        """
        if not require_fiscal_year(self, action_title):
            return

        target_path = ask_file_path(self, dialog_title, "Fichiers PDF (*.pdf)", mode="save", default_name=default_name)
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        # The PDF is built in a worker thread so that the interface stays responsive
        self.actions_frame.setEnabled(False)
        run_in_background(
            lambda: generate(target_path),
            lambda out_file: self._finish_export(out_file, default_name, message_title, success_text),
            self._fail_export,
        )

    def _finish_export(self, out_file, default_name, message_title, success_text):
        """Archive a copy of the generated PDF in the session, refresh the table and preview the report."""
        self.actions_frame.setEnabled(True)

        # Copy kept in the .asbel container under the standard name, so that the table can find it
        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        docs_dir.mkdir(parents=True, exist_ok=True)
        archive_path = docs_dir / default_name
        if Path(out_file).resolve() != archive_path.resolve():
            shutil.copy(out_file, archive_path)

        self.refresh_data()
        show_message(self, message_title, f"<b>{success_text}</b><br><br><b>Emplacement :</b><br>{out_file}", "success")
        PrintManager.preview_pdf(self, out_file)

    def _fail_export(self, err):
        """Re-enable the actions and report the failure of the generation."""
        self.actions_frame.setEnabled(True)
        show_message(self, "Erreur", f"Impossible de générer le PDF : {err}", "error")

    def _journal_pdf_action(self):
        self._export_report(
            "Génération du Livre-Journal PDF",
            "Sélectionner l'emplacement de sauvegarde du Livre-Journal PDF",
            self._file_name("journal"),
            lambda path: PdfReportManager.generate_journal_pdf(self._load_journal(), get_organization_metadata(), path),
            "Livre-Journal PDF",
            "Livre-Journal PDF sauvegardé avec succès !",
        )

    def _annex_8_action(self):
        self._export_report(
            "Génération Annexe 8 PDF",
            "Sélectionner l'emplacement de sauvegarde de l'Annexe 8 PDF",
            self._file_name("annex_8"),
            lambda path: PdfReportManager.generate_annex_8_pdf(self._load_journal(), get_organization_metadata(), path),
            "Annexe 8 PDF",
            "Rapport Annexe 8 PDF sauvegardé avec succès !",
        )

    def _annex_7_action(self):
        self._export_report(
            "Génération Annexe 7 PDF",
            "Sélectionner l'emplacement de sauvegarde de l'Annexe 7 PDF",
            self._file_name("annex_7"),
            lambda path: PdfReportManager.generate_annex_7_pdf(get_organization_metadata(), path, self._load_journal(), *self._opening_balances()),
            "Annexe 7 PDF",
            "Rapport Annexe 7 PDF sauvegardé avec succès !",
        )

    def _budget_edit_action(self):
        edit_budget(self)

    def _budget_pdf_action(self):
        amounts = BudgetManager.load_amounts()
        if not amounts:
            show_message(self, "Budget Prévisionnel", "Aucun budget prévisionnel n'est saisi pour cet exercice. Utilisez « Saisir le Budget Prévisionnel ».", "info")
            return

        self._export_report(
            "Génération du Budget Prévisionnel",
            "Sélectionner l'emplacement de sauvegarde du Budget Prévisionnel PDF",
            self._file_name("budget"),
            lambda path: PdfReportManager.generate_budget_pdf(get_organization_metadata(), path, amounts),
            "Budget PDF",
            "Budget Prévisionnel PDF sauvegardé avec succès !",
        )

    def refresh_data(self):
        """Rebuild the table of reports (empty when no fiscal year is open)."""
        if hasattr(self, "title_label") and self.title_label:
            self.title_label.setText(I18nManager.tr("reports"))

        reports = []
        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        for key, (_name, title, description) in REPORTS.items():
            file_name = self._file_name(key)
            pdf_path = docs_dir / file_name
            if not pdf_path.is_file():
                continue

            # The report is outdated when the data it is built from changed after its generation
            source_path = SessionManager.get_path(BUDGET_FILE if key == "budget" else JOURNAL_FILE)
            is_current = not source_path.exists() or source_path.stat().st_mtime <= pdf_path.stat().st_mtime
            reports.append(
                {
                    "title": title,
                    "date": datetime.date.fromtimestamp(pdf_path.stat().st_mtime).strftime("%Y-%m-%d"),
                    "description": description,
                    "amount": float(self._key_amount(key)),
                    "status": "À jour" if is_current else "À régénérer",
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
                        TableManager.format_status_item(report.get("status", "—"), align="center"),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message="Aucun rapport généré pour cet exercice.")
