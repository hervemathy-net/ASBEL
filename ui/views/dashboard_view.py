"""
Dashboard View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
from decimal import Decimal

from core.managers.i18n import I18nManager
from core.managers.journal_numbering import renumber_entries
from core.managers.legal_calendar import LegalCalendarManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR, JOURNAL_FILE, META_FILE
from core.utils.formatters import format_euro
from core.utils.money import to_money
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.components.stat_card import StatCard
from ui.dialogs.detail_dialogs import show_entry_details, show_supporting_document
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.import_preset_dialogs import edit_import_preset
from ui.dialogs.legal_dialogs import show_deadlines_calendar
from ui.dialogs.messages import (
    ask_file_path,
    handle_import_duplicates,
    show_message,
)
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import QFrame, QLabel, QVBoxLayout


def _is_cash_entry(entry: dict) -> bool:
    """Tell whether a journal entry was paid in cash rather than through the bank account."""
    mode = str(entry.get("mode", ""))
    return "Espèces" in mode or "Cash" in mode


def _net_amount(entry: dict) -> Decimal:
    """Return the income minus the expense of a journal entry."""
    return to_money(entry.get("income")) - to_money(entry.get("expense"))


class DashboardView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Tableau de Bord Général")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        # KPI row
        success_color = ThemeManager.get_color_hex("success")
        self.card_bank = StatCard("Compte Bancaire (Banque)", "0,00 €", "Aucun extrait chargé", "building", success_color)
        self.card_cash = StatCard("Caisse Espèces", "0,00 €", "Comptage initial", "banknote", success_color)
        self.card_total = StatCard("Trésorerie Totale", "0,00 €", "Solde d'exercice", "pie-chart", ThemeManager.get_color_hex("info"))
        self.card_deadline = StatCard(
            "Prochaine Échéance", "—", "Aucun exercice ouvert", "calendar", ThemeManager.get_color_hex("warning")
        )

        self.kpi_grid = ResponsiveGrid([self.card_bank, self.card_cash, self.card_total, self.card_deadline], self.container)
        self.content_layout.addWidget(self.kpi_grid)

        # Quick actions row
        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        act_layout.addWidget(QLabel("<b>Actions Rapides :</b>"))

        buttons = [
            create_button(I18nManager.tr("import_statement"), role="secondary", icon="import", on_click=self._on_import),
            create_button(I18nManager.tr("counter"), role="secondary", icon="counter", on_click=self._on_counter),
            create_button(I18nManager.tr("campaigns"), role="secondary", icon="campaign", on_click=self._on_campaigns),
            create_button(I18nManager.tr("calendar"), role="secondary", icon="calendar", on_click=lambda: show_deadlines_calendar(self)),
        ]
        act_layout.addWidget(ResponsiveGrid(buttons, act_frame))
        self.content_layout.addWidget(act_frame)

        # Recent entries table
        self.content_layout.addWidget(QLabel("<b>Dernières Écritures du Livre-Journal :</b>"))

        self.mat_tbl = MaterialTable(["Date", "Tiers / Contact", "Motif", "Sous-catégorie", "Montant (€)", "Note", "Statut PJ"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.journal_data or row < 0 or row >= len(self.journal_data):
            return
        entry = self.journal_data[row]
        doc_name = entry.get("supporting_doc")
        if col == 6 and doc_name and str(doc_name) not in ["—", "-", "None", "null"]:
            show_supporting_document(self, str(doc_name))
        else:
            show_entry_details(self, entry, sheet_type="entry")

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("dashboard"))
        journal = read_session_json(JOURNAL_FILE, [])
        meta = read_session_json(META_FILE, {})

        has_fiscal_year = SessionManager.get_path(META_FILE).exists() or SessionManager.get_path(JOURNAL_FILE).exists()
        self.journal_data = journal

        if has_fiscal_year:
            zero = Decimal("0.00")
            opening_bank = to_money(meta.get("initial_bank_balance"))
            opening_cash = to_money(meta.get("initial_cash_balance"))

            net_result = sum((_net_amount(entry) for entry in journal), zero)
            bank_movements = sum((_net_amount(entry) for entry in journal if not _is_cash_entry(entry)), zero)
            cash_movements = sum((_net_amount(entry) for entry in journal if _is_cash_entry(entry)), zero)

            bank_balance = opening_bank + bank_movements
            cash_balance = opening_cash + cash_movements
            total_balance = bank_balance + cash_balance

            self.card_bank.update_card(format_euro(bank_balance), f"Initial: {format_euro(opening_bank)} | {len(journal)} ops")
            self.card_cash.update_card(format_euro(cash_balance), f"Initial: {format_euro(opening_cash)} | Caisse arrêtée")
            self.card_total.update_card(format_euro(total_balance), f"Résultat net exercice: {format_euro(net_result, show_sign=True)}")

            year = int(meta.get("year", 2026))
            deadlines = LegalCalendarManager.get_summary(year)
            if deadlines["has_overdue"]:
                self.card_deadline.update_card(deadlines["next_date"], f"RETARD ({deadlines['overdue_count']}): {deadlines['next_title']}")
            else:
                self.card_deadline.update_card(deadlines["next_date"], deadlines["next_title"])

            if journal:
                rows = []
                for entry in journal:
                    date_item = TableManager.format_cell_item(entry.get("date", "—"), align="center")
                    counterparty_item = TableManager.format_cell_item(entry.get("counterparty", "—"))
                    reason_item = TableManager.format_cell_item(entry.get("reason", "—"))
                    category_item = TableManager.format_cell_item(entry.get("category", "—"))
                    income = to_money(entry.get("income"))
                    expense = to_money(entry.get("expense"))
                    amount = income if income > 0 else -expense
                    amount_item = TableManager.format_amount_item(amount, show_sign=True)
                    note_item = TableManager.format_cell_item(entry.get("note", "—") if entry.get("note") else "—")
                    doc_name = entry.get("supporting_doc")
                    doc_text = f"{doc_name}" if doc_name and str(doc_name) not in ["—", "-", "None", "null"] else "—"
                    doc_item = TableManager.format_cell_item(doc_text, align="center")
                    rows.append([date_item, counterparty_item, reason_item, category_item, amount_item, note_item, doc_item])
                TableManager.populate_table(self.mat_tbl, rows)
            else:
                TableManager.populate_table(self.mat_tbl, [], empty_message="Exercice ouvert, aucune écriture enregistrée pour le moment.")
        else:
            self.card_bank.update_card("0,00 €", "Aucun exercice chargé")
            self.card_cash.update_card("0,00 €", "Comptage initial")
            self.card_total.update_card("0,00 €", "Solde d'exercice")
            self.card_deadline.update_card("—", "Aucun exercice ouvert")
            TableManager.populate_table(
                self.mat_tbl, [], empty_message="Aucune écriture enregistrée dans cet exercice. Ouvrez un exercice .asbel ou créez-en un nouveau."
            )

    def _on_import(self):
        if not require_fiscal_year(self, "Import d'extrait bancaire"):
            return

        path = ask_file_path(self, "Importer Extrait Bancaire (CSV)", "Extraits Bancaires (*.csv *.txt)", mode="open")
        if path and os.path.exists(path):
            if path.lower().endswith((".csv", ".txt")):
                entries, accepted = edit_import_preset(self, file_to_import=path)
                if accepted and entries:
                    journal = read_session_json(JOURNAL_FILE, [])
                    new_entries = handle_import_duplicates(self, journal, entries)
                    if new_entries:
                        journal.extend(new_entries)
                        year = read_session_json(META_FILE, {}).get("year", 2026)
                        renumber_entries(journal, year, SessionManager.get_path(DOCUMENTS_DIR))
                        write_session_json(JOURNAL_FILE, journal)
                        self.refresh_data()
                        show_message(
                            self, "Import Extrait CSV", f"<b>{len(new_entries)} opération(s) importée(s)</b> dans le Livre-Journal !", "success"
                        )
            else:
                show_message(self, "Import Extrait", "Format non pris en charge : seuls les fichiers CSV et TXT peuvent être importés.", "warning")

    def _on_counter(self):
        if hasattr(self.window(), "display_module"):
            self.window().display_module("counter")

    def _on_campaigns(self):
        if hasattr(self.window(), "display_module"):
            self.window().display_module("campaigns")
