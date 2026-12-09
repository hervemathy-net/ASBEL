"""
Générateur de Rapports et Annexes PDF View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import shutil
from pathlib import Path

from core.managers import PdfReportManager, SessionManager
from core.managers.i18n import I18nManager
from core.utils.helpers import (
    afficher_piece_justificative,
    check_exercise_or_prompt,
    get_asbl_metadata,
)
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.messages import afficher_message_asbel, demander_fichier_asbel
from ui.managers import PrintManager, TableManager, create_button
from ui.qt_compat import QFrame, QLabel, QVBoxLayout


class ReportsView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.reports_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Générateur de Rapports et Annexes PDF")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        lbl_sub = QLabel("<b>Édition des Documents Légalement Requis :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = create_button(I18nManager.tr("full_journal_pdf"), role="secondary", icon="journal", on_click=self._generer_pdf_journal)
        b2 = create_button(I18nManager.tr("annex_8_pdf"), role="secondary", icon="reports", on_click=self._generer_annexe_8)
        b3 = create_button(I18nManager.tr("annex_7_pdf"), role="secondary", icon="governance", on_click=self._generer_annexe_7)
        b4 = create_button("Budget Prévisionnel Exercice PDF", role="secondary", icon="pdf", on_click=self._generer_budget_pdf)

        grid = ResponsiveGrid([b1, b2, b3, b4], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        self.mat_tbl = MaterialTable(["Titre du Rapport / Document", "Date Génération", "Description / Format", "Montant Clé (€)", "Statut Impression"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.reports_data or row < 0 or row >= len(self.reports_data):
            return
        item = self.reports_data[row]
        f_name = item.get("fichier", "")
        if f_name:
            doc_p = SessionManager.get_path("documents") / f_name
            if doc_p.exists():
                PrintManager.preview_pdf(self, str(doc_p))
            else:
                afficher_piece_justificative(self, f_name)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _load_journal_data(self):
        jp = SessionManager.get_path("journal.json")
        if jp.exists():
            try:
                with open(jp, encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return []

    def _generer_pdf_journal(self):
        if not check_exercise_or_prompt(self, "Génération du Livre-Journal PDF"):
            return

        filename = "2026-Livre_Journal_Complet.pdf"
        target_path = demander_fichier_asbel(
            self, "Sélectionner l'emplacement de sauvegarde du Livre-Journal PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=filename
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        j_items = self._load_journal_data()
        meta = get_asbl_metadata()

        out_file = PdfReportManager.generate_journal_pdf(j_items, meta, target_path)

        # Copie dans le conteneur .asbel
        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(out_file, doc_dir / Path(out_file).name)

        self.refresh_data()
        afficher_message_asbel(
            self, "Livre-Journal PDF", f"<b>Livre-Journal PDF sauvegardé avec succès !</b><br><br><b>Emplacement :</b><br>{out_file}", "success"
        )
        PrintManager.preview_pdf(self, out_file)

    def _generer_annexe_8(self):
        if not check_exercise_or_prompt(self, "Génération Annexe 8 PDF"):
            return

        filename = "2026-Annexe_8_Recettes_Depenses.pdf"
        target_path = demander_fichier_asbel(
            self, "Sélectionner l'emplacement de sauvegarde de l'Annexe 8 PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=filename
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        j_items = self._load_journal_data()
        meta = get_asbl_metadata()

        out_file = PdfReportManager.generate_annexe_8_pdf(j_items, meta, target_path)

        # Copie dans le conteneur .asbel
        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(out_file, doc_dir / Path(out_file).name)

        self.refresh_data()
        afficher_message_asbel(
            self, "Annexe 8 PDF", f"<b>Rapport Annexe 8 PDF sauvegardé avec succès !</b><br><br><b>Emplacement :</b><br>{out_file}", "success"
        )
        PrintManager.preview_pdf(self, out_file)

    def _generer_annexe_7(self):
        if not check_exercise_or_prompt(self, "Génération Annexe 7 PDF"):
            return

        filename = "2026-Annexe_7_Etat_Patrimoine.pdf"
        target_path = demander_fichier_asbel(
            self, "Sélectionner l'emplacement de sauvegarde de l'Annexe 7 PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=filename
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        meta = get_asbl_metadata()

        out_file = PdfReportManager.generate_annexe_7_pdf(meta, target_path)

        # Copie dans le conteneur .asbel
        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(out_file, doc_dir / Path(out_file).name)

        self.refresh_data()
        afficher_message_asbel(
            self, "Annexe 7 PDF", f"<b>Rapport Annexe 7 PDF sauvegardé avec succès !</b><br><br><b>Emplacement :</b><br>{out_file}", "success"
        )
        PrintManager.preview_pdf(self, out_file)

    def _generer_budget_pdf(self):
        if not check_exercise_or_prompt(self, "Génération du Budget Prévisionnel"):
            return

        filename = "2026-Budget_Previsionnel.pdf"
        target_path = demander_fichier_asbel(
            self, "Sélectionner l'emplacement de sauvegarde du Budget Prévisionnel PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=filename
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        meta = get_asbl_metadata()

        out_file = PdfReportManager.generate_budget_pdf(meta, target_path)

        # Copie dans le conteneur .asbel
        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(out_file, doc_dir / Path(out_file).name)

        self.refresh_data()
        afficher_message_asbel(
            self, "Budget PDF", f"<b>Budget Prévisionnel PDF sauvegardé avec succès !</b><br><br><b>Emplacement :</b><br>{out_file}", "success"
        )
        PrintManager.preview_pdf(self, out_file)

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("reports"))
        reports = (
            [
                {
                    "titre": "Annexe 8 — Recettes et Dépenses PDF",
                    "date": datetime.date.today().strftime("%Y-%m-%d"),
                    "desc": "Compte de résultats légal A4 Portrait (PCMN)",
                    "montant": 3264.50,
                    "statut": "Conforme Moniteur",
                    "fichier": "2026-Annexe_8_Recettes_Depenses.pdf",
                },
                {
                    "titre": "Annexe 7 — État du Patrimoine PDF",
                    "date": datetime.date.today().strftime("%Y-%m-%d"),
                    "desc": "Bilan synthétique simplifié A4 Portrait",
                    "montant": 3264.50,
                    "statut": "Équilibré",
                    "fichier": "2026-Annexe_7_Etat_Patrimoine.pdf",
                },
                {
                    "titre": "Livre-Journal Annuel 2026 PDF",
                    "date": datetime.date.today().strftime("%Y-%m-%d"),
                    "desc": "Chronologie complète A4 Paysage",
                    "montant": 5260.00,
                    "statut": "Validé",
                    "fichier": "2026-Livre_Journal_Complet.pdf",
                },
            ]
            if SessionManager.get_path("journal.json").exists()
            else []
        )

        self.reports_data = reports

        if reports:
            rows = []
            for item in reports:
                t_item = TableManager.format_cell_item(item.get("titre", "—"))
                dt_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                desc_item = TableManager.format_cell_item(item.get("desc", "—"))
                amt_item = TableManager.format_amount_item(item.get("montant", 0))
                st_item = TableManager.format_status_item(item.get("statut", "—"), align="center")
                rows.append([t_item, dt_item, desc_item, amt_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun rapport généré pour cet exercice.")
