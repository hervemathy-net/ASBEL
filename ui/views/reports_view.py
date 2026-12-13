"""
Reports View — ASB€L v0.7.64
Generation of the legally required PDF reports and annexes (journal, annexes 7 and 8, budget).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import shutil
from pathlib import Path

from core.managers.budget import BudgetManager
from core.managers.i18n import I18nManager
from core.managers.pdf_report import PdfReportManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR, JOURNAL_FILE, META_FILE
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


class ReportsView(BaseResponsiveView):
    """List of the generated reports, with the actions generating each PDF report."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.reports_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Générateur de Rapports et Annexes PDF")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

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

        self.mat_tbl = MaterialTable(["Titre du Rapport / Document", "Date Génération", "Description / Format", "Montant Clé (€)", "Statut Impression"])
        table_widget = self.mat_tbl.get_widget(self.container)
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

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _load_journal(self) -> list:
        """Return the journal entries of the active session (empty list when there are none)."""
        return read_session_json(JOURNAL_FILE, [])

    def _opening_balances(self) -> tuple:
        """Return the bank and cash balances on 1 January of the active fiscal year."""
        meta = read_session_json(META_FILE, {})
        return to_money(meta.get("initial_bank_balance")), to_money(meta.get("initial_cash_balance"))

    def _export_report(self, action_title, dialog_title, default_name, generate, message_title, success_text):
        """
        Ask where to save a PDF report, generate it, archive a copy in the session and preview it.

        Args:
            action_title: Action name shown when no fiscal year is open.
            dialog_title: Title of the file picker.
            default_name: Suggested file name.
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

        out_file = generate(target_path)

        # Copy kept in the .asbel container
        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        docs_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(out_file, docs_dir / Path(out_file).name)

        self.refresh_data()
        show_message(self, message_title, f"<b>{success_text}</b><br><br><b>Emplacement :</b><br>{out_file}", "success")
        PrintManager.preview_pdf(self, out_file)

    def _journal_pdf_action(self):
        self._export_report(
            "Génération du Livre-Journal PDF",
            "Sélectionner l'emplacement de sauvegarde du Livre-Journal PDF",
            "2026-Livre_Journal_Complet.pdf",
            lambda path: PdfReportManager.generate_journal_pdf(self._load_journal(), get_organization_metadata(), path),
            "Livre-Journal PDF",
            "Livre-Journal PDF sauvegardé avec succès !",
        )

    def _annex_8_action(self):
        self._export_report(
            "Génération Annexe 8 PDF",
            "Sélectionner l'emplacement de sauvegarde de l'Annexe 8 PDF",
            "2026-Annexe_8_Recettes_Depenses.pdf",
            lambda path: PdfReportManager.generate_annex_8_pdf(self._load_journal(), get_organization_metadata(), path),
            "Annexe 8 PDF",
            "Rapport Annexe 8 PDF sauvegardé avec succès !",
        )

    def _annex_7_action(self):
        self._export_report(
            "Génération Annexe 7 PDF",
            "Sélectionner l'emplacement de sauvegarde de l'Annexe 7 PDF",
            "2026-Annexe_7_Etat_Patrimoine.pdf",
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
            "2026-Budget_Previsionnel.pdf",
            lambda path: PdfReportManager.generate_budget_pdf(get_organization_metadata(), path, amounts),
            "Budget PDF",
            "Budget Prévisionnel PDF sauvegardé avec succès !",
        )

    def refresh_data(self):
        """Rebuild the table of reports (empty when no fiscal year is open)."""
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("reports"))

        today = datetime.date.today().strftime("%Y-%m-%d")
        # Placeholder rows: the amounts are fixed values, not computed from the journal (see PLAN_NETTOYAGE.md, item 5.7).
        reports = (
            [
                {
                    "title": "Annexe 8 — Recettes et Dépenses PDF",
                    "date": today,
                    "description": "Compte de résultats légal A4 Portrait (PCMN)",
                    "amount": 3264.50,
                    "status": "Conforme Moniteur",
                    "file_name": "2026-Annexe_8_Recettes_Depenses.pdf",
                },
                {
                    "title": "Annexe 7 — État du Patrimoine PDF",
                    "date": today,
                    "description": "Bilan synthétique simplifié A4 Portrait",
                    "amount": 3264.50,
                    "status": "Équilibré",
                    "file_name": "2026-Annexe_7_Etat_Patrimoine.pdf",
                },
                {
                    "title": "Livre-Journal Annuel 2026 PDF",
                    "date": today,
                    "description": "Chronologie complète A4 Paysage",
                    "amount": 5260.00,
                    "status": "Validé",
                    "file_name": "2026-Livre_Journal_Complet.pdf",
                },
            ]
            if SessionManager.get_path(JOURNAL_FILE).exists()
            else []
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
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun rapport généré pour cet exercice.")
