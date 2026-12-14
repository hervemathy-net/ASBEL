"""
Dashboard View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os

from core.managers.fiscal_year import FiscalYearManager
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


class DashboardView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_data = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        # KPI row
        success_color = ThemeManager.get_color_hex("success")
        self.card_bank = StatCard(
            I18nManager.tr("bank_account"), "0,00 €", I18nManager.tr("dash_no_year_loaded"), "building", success_color
        )
        self.card_cash = StatCard(
            I18nManager.tr("cash_account"), "0,00 €", I18nManager.tr("dash_initial_count"), "banknote", success_color
        )
        self.card_total = StatCard(
            I18nManager.tr("total_treasury"),
            "0,00 €",
            I18nManager.tr("dash_year_balance"),
            "pie-chart",
            ThemeManager.get_color_hex("info"),
        )
        self.card_deadline = StatCard(
            I18nManager.tr("next_deadline"),
            "—",
            I18nManager.tr("dash_no_year_open"),
            "calendar",
            ThemeManager.get_color_hex("warning"),
        )

        self.kpi_grid = ResponsiveGrid([self.card_bank, self.card_cash, self.card_total, self.card_deadline], self.container)
        self.content_layout.addWidget(self.kpi_grid)

        # Quick actions row
        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        self.quick_actions_label = QLabel()
        act_layout.addWidget(self.quick_actions_label)

        self.import_button = create_button(
            I18nManager.tr("import_statement"), role="secondary", icon="import", on_click=self._on_import
        )
        self.counter_button = create_button(
            I18nManager.tr("nav_counter"), role="secondary", icon="counter", on_click=self._on_counter
        )
        self.campaigns_button = create_button(
            I18nManager.tr("nav_campaigns"), role="secondary", icon="campaign", on_click=self._on_campaigns
        )
        self.calendar_button = create_button(
            I18nManager.tr("calendar"), role="secondary", icon="calendar", on_click=lambda: show_deadlines_calendar(self)
        )
        buttons = [self.import_button, self.counter_button, self.campaigns_button, self.calendar_button]
        act_layout.addWidget(ResponsiveGrid(buttons, act_frame))
        self.content_layout.addWidget(act_frame)

        # Recent entries table
        self.recent_label = QLabel()
        self.content_layout.addWidget(self.recent_label)

        self.material_table = MaterialTable(self._get_headers())
        tbl_w = self.material_table.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the recent entries table."""
        keys = ("col_date", "col_counterparty", "col_reason", "col_subcategory", "col_amount", "col_note", "col_doc_status")
        return [I18nManager.tr(key) for key in keys]

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("dashboard"))
        self.quick_actions_label.setText(f"<b>{I18nManager.tr('quick_actions')}</b>")
        self.recent_label.setText(f"<b>{I18nManager.tr('recent_transactions')}</b>")

        self.card_bank.update_card(title=I18nManager.tr("bank_account"))
        self.card_cash.update_card(title=I18nManager.tr("cash_account"))
        self.card_total.update_card(title=I18nManager.tr("total_treasury"))
        self.card_deadline.update_card(title=I18nManager.tr("next_deadline"))

        buttons = (
            (self.import_button, "import_statement", "dash_import_tooltip"),
            (self.counter_button, "nav_counter", "counter"),
            (self.campaigns_button, "nav_campaigns", "campaigns"),
            (self.calendar_button, "calendar", "legal_calendar"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            button.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _on_cell_double_clicked(self, row, col):
        if not self.journal_data or row < 0 or row >= len(self.journal_data):
            return
        entry = self.journal_data[row]
        doc_name = entry.get("supporting_doc")
        if col == 6 and doc_name and str(doc_name) not in ["—", "-", "None", "null"]:
            show_supporting_document(self, str(doc_name))
        else:
            show_entry_details(self, entry, sheet_type="entry")

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def refresh_data(self):
        self.retranslate_ui()
        journal = read_session_json(JOURNAL_FILE, [])
        meta = read_session_json(META_FILE, {})

        has_fiscal_year = SessionManager.get_path(META_FILE).exists() or SessionManager.get_path(JOURNAL_FILE).exists()
        self.journal_data = journal

        if has_fiscal_year:
            totals = FiscalYearManager.calculate_totals_and_carryover(
                journal, to_money(meta.get("initial_bank_balance")), to_money(meta.get("initial_cash_balance"))
            )

            self.card_bank.update_card(
                format_euro(totals["final_bank"]),
                I18nManager.tr("dash_bank_detail").format(initial=format_euro(totals["initial_bank"]), count=len(journal)),
            )
            self.card_cash.update_card(
                format_euro(totals["final_cash"]),
                I18nManager.tr("dash_cash_detail").format(initial=format_euro(totals["initial_cash"])),
            )
            self.card_total.update_card(
                format_euro(totals["total_treasury"]),
                I18nManager.tr("dash_net_result").format(result=format_euro(totals["net_result"], show_sign=True)),
            )

            year = int(meta.get("year", 2026))
            deadlines = LegalCalendarManager.get_summary(year)
            if deadlines["has_overdue"]:
                self.card_deadline.update_card(
                    deadlines["next_date"],
                    I18nManager.tr("dash_overdue").format(count=deadlines["overdue_count"], title=deadlines["next_title"]),
                )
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
                TableManager.populate_table(self.material_table, rows)
            else:
                TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("dash_empty_open"))
        else:
            self.card_bank.update_card("0,00 €", I18nManager.tr("dash_no_year_loaded"))
            self.card_cash.update_card("0,00 €", I18nManager.tr("dash_initial_count"))
            self.card_total.update_card("0,00 €", I18nManager.tr("dash_year_balance"))
            self.card_deadline.update_card("—", I18nManager.tr("dash_no_year_open"))
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("dash_empty_closed"))

    def _on_import(self):
        if not require_fiscal_year(self, I18nManager.tr("dash_import_title")):
            return

        path = ask_file_path(
            self, I18nManager.tr("dash_import_dialog"), I18nManager.tr("dash_import_filter"), mode="open"
        )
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
                            self,
                            I18nManager.tr("dash_import_title"),
                            I18nManager.tr("dash_import_done").format(count=len(new_entries)),
                            "success",
                        )
            else:
                show_message(self, I18nManager.tr("dash_import_title"), I18nManager.tr("dash_import_unsupported"), "warning")

    def _on_counter(self):
        if hasattr(self.window(), "display_module"):
            self.window().display_module("counter")

    def _on_campaigns(self):
        if hasattr(self.window(), "display_module"):
            self.window().display_module("campaigns")
