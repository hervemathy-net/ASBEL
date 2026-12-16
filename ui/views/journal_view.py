"""
Journal View — ASB€L
Journal with a responsive action grid, quick filter, opening balance banner,
yearly summary banner and automatic duplicate filtering on import.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
from decimal import Decimal

from core.managers.i18n import I18nManager
from core.managers.journal_numbering import renumber_entries
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR, JOURNAL_FILE, META_FILE
from core.utils.formatters import format_euro, has_balance_gap
from core.utils.money import to_money
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import copy_document, get_doc_label
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_supporting_document
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.import_preset_dialogs import check_bank_balance, edit_import_preset, import_statement_file
from ui.dialogs.journal_dialogs import attach_missing_docs, edit_journal_entry, edit_opening_balances
from ui.dialogs.messages import (
    ask_confirmation,
    ask_file_path,
    handle_import_duplicates,
    show_message,
)
from ui.dialogs.reasons_dialog import edit_reasons_categories_dialog
from ui.dialogs.search_dialogs import get_account_label, search_journal
from ui.managers.factory import create_button
from ui.managers.icons import get_hd_action_icon
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QSizePolicy,
    Qt,
    QVBoxLayout,
)


class JournalView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_data = []
        self.shown_entries = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        # 1. Responsive action grid
        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        self.operations_label = QLabel()
        act_layout.addWidget(self.operations_label)

        self.entry_button = create_button(I18nManager.tr("entry_cash_bank"), role="secondary", icon="cash", on_click=lambda: self._edit_entry_action())
        self.import_button = create_button(I18nManager.tr("import_statement"), role="secondary", icon="import", on_click=self._import_statement_action)
        self.presets_button = create_button(I18nManager.tr("import_presets"), role="secondary", icon="settings", on_click=self._edit_presets_action)
        self.reasons_button = create_button(I18nManager.tr("motifs_and_categories"), role="secondary", icon="edit", on_click=self._edit_reasons_action)
        self.search_button = create_button(I18nManager.tr("search_and_filters"), role="secondary", icon="search", on_click=self._search_action)
        self.missing_button = create_button(I18nManager.tr("missing_vouchers"), role="secondary", icon="refresh", on_click=self._missing_docs_action)
        self.renumber_button = create_button(
            I18nManager.tr("renumber_journal"),
            role="secondary",
            icon="refresh",
            on_click=lambda: self._renumber_journal(interactive=True),
        )
        self.edit_button = create_button(I18nManager.tr("edit_transaction"), role="secondary", icon="edit", on_click=self._edit_selected_action)
        self.delete_button = create_button(I18nManager.tr("delete_transaction"), role="secondary", icon="delete", on_click=self._delete_selected_action)
        # Menus grouping the less frequent actions: (label key, tooltip key, icon, callback)
        self.menu_actions = []
        self.checks_button = create_button(
            I18nManager.tr("jr_menu_checks"), role="secondary", icon="check", tooltip=I18nManager.tr("jr_menu_checks_tooltip")
        )
        self.checks_button.setMenu(
            self._build_menu(
                self.checks_button,
                (
                    ("jr_next_gap", "jr_next_gap_tooltip", "search", self._select_next_gap),
                    ("jr_review", "jr_review_tooltip", "check", self._mark_reviewed_action),
                    ("missing_vouchers", "jr_missing_tooltip", "refresh", self._missing_docs_action),
                ),
            )
        )
        self.tools_button = create_button(
            I18nManager.tr("jr_menu_tools"), role="secondary", icon="settings", tooltip=I18nManager.tr("jr_menu_tools_tooltip")
        )
        self.tools_button.setMenu(
            self._build_menu(
                self.tools_button,
                (
                    ("import_presets", None, "settings", self._edit_presets_action),
                    ("motifs_and_categories", None, "edit", self._edit_reasons_action),
                    ("renumber_journal", "jr_renumber_tooltip", "refresh", lambda: self._renumber_journal(interactive=True)),
                    ("jr_opening_edit", "jr_opening_edit_tooltip", "calendar", self._edit_opening_action),
                ),
            )
        )
        buttons = [
            self.entry_button,
            self.import_button,
            self.search_button,
            self.edit_button,
            self.delete_button,
            self.checks_button,
            self.tools_button,
        ]
        act_layout.addWidget(ResponsiveGrid(buttons, act_frame))
        self.content_layout.addWidget(act_frame)

        # 2. Quick filter bar above the table
        search_frame = QFrame()
        search_frame.setProperty("class", "card-frame")
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(10, 6, 10, 6)

        self.txt_quick_search = QLineEdit()
        self.txt_quick_search.setPlaceholderText(I18nManager.tr("quick_search_placeholder"))
        self.txt_quick_search.setMinimumHeight(34)
        self.txt_quick_search.textChanged.connect(self._filter_quick_search)
        search_layout.addWidget(self.txt_quick_search)
        self.content_layout.addWidget(search_frame)

        # 3. Header banner: opening balance on 01/01
        self.card_opening = QFrame()
        self.card_opening.setObjectName("cardSoldeInit")
        self.card_opening.setMinimumWidth(0)
        opening_layout = QHBoxLayout(self.card_opening)
        opening_layout.setContentsMargins(10, 6, 10, 6)
        self.lbl_opening = QLabel()
        self.lbl_opening.setWordWrap(True)
        self.lbl_opening.setMinimumWidth(0)

        if hasattr(QSizePolicy, "Expanding") and hasattr(QSizePolicy, "Preferred"):
            self.lbl_opening.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        opening_layout.addWidget(self.lbl_opening)
        self.content_layout.addWidget(self.card_opening)

        # 4. Main table of the journal entries
        self.material_table = MaterialTable(self._get_headers())
        self.material_table.set_file_drop_callback(self._on_files_dropped)
        tbl_w = self.material_table.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        tbl_w.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        tbl_w.customContextMenuRequested.connect(self._show_context_menu)
        self.content_layout.addWidget(tbl_w)

        # 5. Footer banner: fiscal year summary
        self.card_summary = QFrame()
        self.card_summary.setObjectName("cardBilan")
        self.card_summary.setMinimumWidth(0)
        summary_layout = QHBoxLayout(self.card_summary)
        summary_layout.setContentsMargins(10, 6, 10, 6)
        self.lbl_summary = QLabel()
        self.lbl_summary.setWordWrap(True)
        self.lbl_summary.setMinimumWidth(0)
        if hasattr(QSizePolicy, "Expanding") and hasattr(QSizePolicy, "Preferred"):
            self.lbl_summary.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        summary_layout.addWidget(self.lbl_summary)
        self.content_layout.addWidget(self.card_summary)

        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the journal table."""
        keys = (
            "col_date",
            "col_counterparty",
            "col_reason",
            "col_subcategory",
            "col_income",
            "col_expense",
            "col_account",
            "col_note",
            "col_doc_status",
        )
        return [I18nManager.tr(key) for key in keys]

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("journal"))
        self.operations_label.setText(f"<b>{I18nManager.tr('journal_operations')}</b>")
        self.txt_quick_search.setPlaceholderText(I18nManager.tr("quick_search_placeholder"))

        buttons = (
            (self.entry_button, "entry_cash_bank", None),
            (self.import_button, "import_statement", "dash_import_tooltip"),
            (self.search_button, "search_and_filters", None),
            (self.edit_button, "edit_transaction", "jr_edit_tooltip"),
            (self.delete_button, "delete_transaction", "jr_delete_tooltip"),
            (self.checks_button, "jr_menu_checks", "jr_menu_checks_tooltip"),
            (self.tools_button, "jr_menu_tools", "jr_menu_tools_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            if tooltip_key:
                button.setToolTip(I18nManager.tr(tooltip_key))

        for action, label_key, tooltip_key in self.menu_actions:
            action.setText(I18nManager.tr(label_key))
            if tooltip_key:
                action.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _filter_quick_search(self, text):
        keyword = str(text or "").strip().lower()
        if not keyword:
            self.refresh_data_with_list(self.journal_data)
            return

        fields = ("number", "date", "counterparty", "reason", "category", "income", "expense", "note", "supporting_doc")
        filtered = [entry for entry in self.journal_data if keyword in " ".join(str(entry.get(field, "")) for field in fields).lower()]

        self.refresh_data_with_list(filtered)

    def _on_cell_double_clicked(self, row, col):
        if row < 0 or row >= len(self.shown_entries):
            return
        entry = self.shown_entries[row]
        doc_name = entry.get("supporting_doc")
        if col == 8 and doc_name and str(doc_name) not in ["—", "-", "None", "null"]:
            show_supporting_document(self, str(doc_name))
        else:
            self._edit_entry_action(item_to_edit=entry)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _edit_selected_action(self):
        entries = self.shown_entries
        if not entries:
            show_message(self, I18nManager.tr("jr_edit_title"), I18nManager.tr("jr_none_to_edit"), "info")
            return
        if hasattr(self, "material_table") and self.material_table:
            table = self.material_table.get_widget(self.container)
            current_row = table.currentRow() if hasattr(table, "currentRow") else -1
            if 0 <= current_row < len(entries):
                self._edit_entry_action(item_to_edit=entries[current_row])
                return
        show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("jr_select_to_edit"), "info")

    def _delete_selected_action(self):
        entries = self.shown_entries
        if not entries:
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("jr_none_to_delete"), "info")
            return
        if hasattr(self, "material_table") and self.material_table:
            table = self.material_table.get_widget(self.container)
            current_row = table.currentRow() if hasattr(table, "currentRow") else -1
            if 0 <= current_row < len(entries):
                entry = entries[current_row]
                if ask_confirmation(
                    self,
                    I18nManager.tr("jr_delete_confirm_title"),
                    I18nManager.tr("jr_delete_confirm").format(
                        counterparty=entry.get("counterparty", "—"),
                        reason=entry.get("reason", "—"),
                        date=entry.get("date", "—"),
                    ),
                ):
                    if entry in self.journal_data:
                        self.journal_data.remove(entry)
                    self._renumber_journal(interactive=False)
                    self.refresh_data()
                    show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("jr_deleted"), "success")
                return
        show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("jr_select_to_delete"), "info")

    def _edit_presets_action(self):
        if not require_fiscal_year(self, I18nManager.tr("jr_presets_title")):
            return
        entries, accepted = edit_import_preset(self)
        if accepted and entries:
            new_entries = handle_import_duplicates(self, self.journal_data, entries)
            if new_entries:
                check_bank_balance(self, new_entries, self.journal_data)
                self.journal_data.extend(new_entries)
                self._renumber_journal(interactive=False)
                self.refresh_data()
                show_message(
                    self,
                    I18nManager.tr("jr_import_ok_title"),
                    I18nManager.tr("jr_presets_done").format(count=len(new_entries)),
                    "success",
                )

    def _edit_reasons_action(self):
        if not require_fiscal_year(self, I18nManager.tr("jr_reasons_title")):
            return
        if edit_reasons_categories_dialog(self):
            self.refresh_data()

    def _search_action(self):
        if not require_fiscal_year(self, I18nManager.tr("jr_search_title")):
            return
        search_journal(self, on_updated=self._apply_search_changes)
        self.refresh_data()

    def _apply_search_changes(self):
        """Reload the journal saved by the search dialog, then renumber it as after a deletion."""
        self.refresh_data()
        self._renumber_journal(interactive=False)

    def _edit_entry_action(self, item_to_edit=None):
        if not require_fiscal_year(self, I18nManager.tr("jr_entry_title")):
            return
        edit_journal_entry(
            self,
            self.journal_data,
            item_to_edit=item_to_edit,
            on_updated=lambda: (self._renumber_journal(interactive=False), self.refresh_data()),
        )

    def _import_statement_action(self):
        if not require_fiscal_year(self, I18nManager.tr("dash_import_title")):
            return

        path = ask_file_path(self, I18nManager.tr("dash_import_dialog"), I18nManager.tr("dash_import_filter"), mode="open")
        if path and os.path.exists(path):
            if path.lower().endswith((".csv", ".txt")):
                entries, accepted = import_statement_file(self, path)
                if accepted and entries:
                    new_entries = handle_import_duplicates(self, self.journal_data, entries)
                    if new_entries:
                        check_bank_balance(self, new_entries, self.journal_data)
                        self.journal_data.extend(new_entries)
                        self._renumber_journal(interactive=False)
                        self.refresh_data()
                        show_message(
                            self,
                            I18nManager.tr("dash_import_title"),
                            I18nManager.tr("dash_import_done").format(count=len(new_entries)),
                            "success",
                        )
            else:
                show_message(self, I18nManager.tr("dash_import_title"), I18nManager.tr("dash_import_unsupported"), "warning")

    def _select_next_gap(self):
        """Select the next entry flagged with a balance gap, after the current row and wrapping around."""
        flagged = [index for index, entry in enumerate(self.shown_entries) if has_balance_gap(entry)]
        if not flagged:
            show_message(self, I18nManager.tr("jr_next_gap"), I18nManager.tr("jr_gap_none"), "info")
            return
        current = self.material_table.currentRow()
        row = next((index for index in flagged if index > current), flagged[0])
        self.material_table.setCurrentCell(row, 0)
        self.material_table.selectRow(row)
        self.material_table.scrollToItem(self.material_table.item(row, 0))

    def _mark_reviewed_action(self):
        """Remove the balance gap mark of the selected entry, once the user has checked it."""
        if not require_fiscal_year(self, I18nManager.tr("jr_review_action")):
            return
        row = self.material_table.currentRow()
        if not 0 <= row < len(self.shown_entries):
            show_message(self, I18nManager.tr("jr_review"), I18nManager.tr("jr_select_to_review"), "info")
            return
        entry = self.shown_entries[row]
        if not has_balance_gap(entry):
            show_message(self, I18nManager.tr("jr_review"), I18nManager.tr("jr_review_none"), "info")
            return
        entry["balance_gap"] = 0.0
        self._save_journal()
        self.refresh_data()

    @staticmethod
    def _add_menu_action(menu, label_key: str, icon_name: str, callback, tooltip_key: str | None = None):
        """Add an entry to a menu: translated label, vector icon, optional tooltip and callback."""
        text = I18nManager.tr(label_key)
        icon = get_hd_action_icon(icon_name)
        action = menu.addAction(icon, text) if icon else menu.addAction(text)
        if tooltip_key:
            action.setToolTip(I18nManager.tr(tooltip_key))
        action.triggered.connect(lambda _checked=False: callback())
        return action

    def _build_menu(self, button, entries):
        """
        Build the drop-down menu of a toolbar button.

        Args:
            button: Button the menu is attached to.
            entries: Tuples ``(label key, tooltip key or None, icon name, callback)``.

        Returns:
            The menu. Its actions are remembered to follow the language changes.
        """
        menu = QMenu(button)
        menu.setToolTipsVisible(True)
        for label_key, tooltip_key, icon_name, callback in entries:
            action = self._add_menu_action(menu, label_key, icon_name, callback, tooltip_key)
            self.menu_actions.append((action, label_key, tooltip_key))
        return menu

    def _show_context_menu(self, position):
        """Show the actions available on the entry under the mouse pointer (right click)."""
        table = self.material_table
        row = table.rowAt(position.y())
        if not 0 <= row < len(self.shown_entries):
            return
        table.setCurrentCell(row, 0)
        table.selectRow(row)
        entry = self.shown_entries[row]

        menu = QMenu(table)
        self._add_menu_action(menu, "edit_transaction", "edit", self._edit_selected_action)
        self._add_menu_action(menu, "delete_transaction", "delete", self._delete_selected_action)
        self._add_menu_action(menu, "attach_doc", "open", lambda: self._attach_document_action(entry))
        if has_balance_gap(entry):
            self._add_menu_action(menu, "jr_review", "check", self._mark_reviewed_action)
        menu.exec(table.viewport().mapToGlobal(position))

    def _edit_opening_action(self):
        edit_opening_balances(self, on_updated=self.refresh_data)

    def _attach_document_action(self, entry):
        """Let the user pick a file and attach it to an entry as its supporting document."""
        if not require_fiscal_year(self, I18nManager.tr("md_action")):
            return
        source = ask_file_path(self, I18nManager.tr("jr_form_pick_doc"), I18nManager.tr("jr_form_doc_filter"), mode="open")
        if source and os.path.exists(source):
            self._attach_file(entry, source)

    def _attach_file(self, entry, path):
        """Copy a file into the documents of the fiscal year and attach it to an entry."""
        try:
            entry["supporting_doc"] = copy_document(
                path, entry.get("number", ""), entry.get("counterparty", ""), SessionManager.get_path(DOCUMENTS_DIR)
            )
        except OSError as err:
            show_message(
                self,
                I18nManager.tr("jr_attach_fail_title"),
                I18nManager.tr("jr_attach_fail").format(error=err),
                "warning",
            )
            return
        self._save_journal()
        self.refresh_data()
        show_message(
            self,
            I18nManager.tr("jr_attached_title"),
            I18nManager.tr("jr_attached").format(name=get_doc_label(entry["supporting_doc"])),
            "success",
        )

    def _missing_docs_action(self):
        attach_missing_docs(self, self.journal_data, on_updated=self._save_journal)
        self.refresh_data()

    def _renumber_journal(self, interactive=True):
        if not self.journal_data and interactive:
            show_message(self, I18nManager.tr("jr_renumber_title"), I18nManager.tr("jr_journal_empty"), "info")
            return

        year = read_session_json(META_FILE, {}).get("year", 2026)
        renumber_entries(self.journal_data, SessionManager.get_path(DOCUMENTS_DIR))

        self._save_journal()
        self.refresh_data()

        if interactive:
            show_message(
                self,
                I18nManager.tr("jr_renumber_done_title"),
                I18nManager.tr("jr_renumber_done").format(count=len(self.journal_data), year=year),
                "success",
            )

    def _save_journal(self):
        write_session_json(JOURNAL_FILE, self.journal_data)

    def refresh_data(self):
        self.retranslate_ui()
        journal = read_session_json(JOURNAL_FILE, [])
        self.journal_data = journal if isinstance(journal, list) else []

        if self.txt_quick_search and self.txt_quick_search.text().strip():
            self._filter_quick_search(self.txt_quick_search.text())
        else:
            self.refresh_data_with_list(self.journal_data)

    def refresh_data_with_list(self, entries):
        self.shown_entries = list(entries)
        if entries:
            rows = []
            for entry in entries:
                date_item = TableManager.format_cell_item(entry.get("date", "—"), align="center")
                counterparty_item = TableManager.format_cell_item(entry.get("counterparty", "—"))
                reason_item = TableManager.format_cell_item(entry.get("reason", "—"))
                category_item = TableManager.format_cell_item(entry.get("category", "—"))
                income = to_money(entry.get("income"))
                expense = to_money(entry.get("expense"))
                income_item = (
                    TableManager.format_amount_item(float(income), show_sign=True) if income > 0 else TableManager.format_cell_item("—", align="right")
                )
                expense_item = (
                    TableManager.format_amount_item(float(-expense), show_sign=False) if expense > 0 else TableManager.format_cell_item("—", align="right")
                )
                account_item = TableManager.format_cell_item(get_account_label(entry.get("account", "—")), align="center")
                note_item = TableManager.format_cell_item(entry.get("note", "—") if entry.get("note") else "—")
                doc_name = entry.get("supporting_doc")
                doc_text = get_doc_label(doc_name) if doc_name and str(doc_name) not in ["—", "-", "None", "null"] else "—"
                doc_item = TableManager.format_cell_item(doc_text, align="center")

                row = [date_item, counterparty_item, reason_item, category_item, income_item, expense_item, account_item, note_item, doc_item]
                if has_balance_gap(entry):
                    gap_text = format_euro(to_money(entry.get("balance_gap")), show_sign=True)
                    TableManager.mark_row(row, I18nManager.tr("jr_gap_tooltip").format(gap=gap_text))
                rows.append(row)
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("jr_empty_table"))

        # Opening balance
        meta = read_session_json(META_FILE, {})
        year = meta.get("year", 2026)
        opening_bank = to_money(meta.get("initial_bank_balance"))
        opening_cash = to_money(meta.get("initial_cash_balance"))
        opening_total = opening_bank + opening_cash

        if hasattr(self, "lbl_opening") and self.lbl_opening:
            opening_title = I18nManager.tr("jr_opening_title").format(year=year)
            bank_label = I18nManager.tr("bank")
            cash_label = I18nManager.tr("cash")
            total_label = I18nManager.tr("jr_opening_total")
            self.lbl_opening.setText(
                f"<b>{opening_title}</b> "
                f"{bank_label} = <b>{format_euro(opening_bank)}</b>&nbsp;|&nbsp; "
                f"{cash_label} = <b>{format_euro(opening_cash)}</b>&nbsp;|&nbsp; "
                f"<b>{total_label} = "
                f"<font color='{ThemeManager.get_color_hex('success')}'>{format_euro(opening_total)}</font></b>"
            )

        # Summary
        total_income = sum((to_money(entry.get("income")) for entry in entries), Decimal("0.00"))
        total_expense = sum((to_money(entry.get("expense")) for entry in entries), Decimal("0.00"))
        net_result = total_income - total_expense
        final_balance = opening_total + net_result

        success_color = ThemeManager.get_color_hex("success")
        danger_color = ThemeManager.get_color_hex("danger")
        separator_color = ThemeManager.get_color_hex("subtext")
        result_color = success_color if net_result >= 0 else danger_color
        result_text = f"+{format_euro(net_result)}" if net_result >= 0 else format_euro(net_result)
        separator = f"&nbsp; <font color='{separator_color}'>|</font>&nbsp; "

        if hasattr(self, "lbl_summary") and self.lbl_summary:
            entries_label = I18nManager.tr("jr_sum_entries")
            income_label = I18nManager.tr("jr_sum_income")
            expense_label = I18nManager.tr("jr_sum_expense")
            result_label = I18nManager.tr("jr_sum_result")
            final_label = I18nManager.tr("jr_sum_final")
            self.lbl_summary.setText(
                f"<span style='white-space: nowrap;'><b>{entries_label}</b> {len(entries)}</span>{separator}"
                f"<span style='white-space: nowrap;'>{income_label} "
                f"<b><font color='{success_color}'>+{format_euro(total_income)}</font></b></span>{separator}"
                f"<span style='white-space: nowrap;'>{expense_label} "
                f"<b><font color='{danger_color}'>-{format_euro(total_expense)}</font></b></span>{separator}"
                f"<span style='white-space: nowrap;'>{result_label} "
                f"<b><font color='{result_color}'>{result_text}</font></b></span>{separator}"
                f"<span style='white-space: nowrap;'>{final_label} <b>{format_euro(final_balance)}</b></span>"
            )

    def _on_files_dropped(self, file_paths, row=-1, col=-1):
        if not require_fiscal_year(self, I18nManager.tr("jr_drop_title")):
            return
        entries = self.shown_entries
        if row >= 0 and row < len(entries):
            for path in file_paths:
                if os.path.exists(path) and os.path.isfile(path):
                    self._attach_file(entries[row], path)
                    break
        else:
            if file_paths:
                first_path = file_paths[0]
                if first_path.lower().endswith((".csv", ".txt")):
                    self._import_statement_action()
                else:
                    self._edit_entry_action()
