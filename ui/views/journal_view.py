"""
Journal View — ASB€L v0.7.64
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
from core.utils.formatters import format_euro
from core.utils.money import to_money
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import copy_document
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_supporting_document
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.import_preset_dialogs import edit_import_preset
from ui.dialogs.journal_dialogs import edit_journal_entry
from ui.dialogs.messages import (
    ask_confirmation,
    ask_file_path,
    handle_import_duplicates,
    show_message,
)
from ui.dialogs.reasons_dialog import edit_reasons_categories_dialog
from ui.dialogs.search_dialogs import search_journal
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSizePolicy,
    QVBoxLayout,
)


class JournalView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_data = []
        self.filtered_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Livre-Journal des Recettes et Dépenses")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        # 1. Responsive action grid
        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_layout = QVBoxLayout(act_frame)

        act_layout.addWidget(QLabel("<b>Encodage et Opérations du Journal :</b>"))

        buttons = [
            create_button("Saisie Caisse / Banque", role="secondary", icon="cash", on_click=lambda: self._edit_entry_action()),
            create_button("Importer Extrait (CSV)", role="secondary", icon="import", on_click=self._import_statement_action),
            create_button("Modèles d'Importation", role="secondary", icon="settings", on_click=self._edit_presets_action),
            create_button("Motifs et Catégories", role="secondary", icon="edit", on_click=self._edit_reasons_action),
            create_button("Recherche et Filtres", role="secondary", icon="search", on_click=self._search_action),
            create_button("Suivi Pièces Manquantes", role="secondary", icon="refresh", on_click=self._missing_docs_action),
            create_button("Renuméroter le Journal", role="secondary", icon="refresh", on_click=lambda: self._renumber_journal(interactive=True)),
            create_button("Modifier une écriture", role="secondary", icon="edit", on_click=self._edit_selected_action),
            create_button("Supprimer une écriture", role="secondary", icon="delete", on_click=self._delete_selected_action),
        ]
        act_layout.addWidget(ResponsiveGrid(buttons, act_frame))
        self.content_layout.addWidget(act_frame)

        # 2. Quick filter bar above the table
        search_frame = QFrame()
        search_frame.setProperty("class", "card-frame")
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(10, 6, 10, 6)

        self.txt_quick_search = QLineEdit()
        self.txt_quick_search.setPlaceholderText("Filtrer rapidement le journal par tiers, motif, montant, note...")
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
        self.mat_tbl = MaterialTable(
            ["N° Ordre", "Date", "Tiers / Contact", "Motif", "Sous-catégorie", "Recette (€)", "Dépense (€)", "Compte", "Note", "Statut PJ"]
        )
        self.mat_tbl.set_file_drop_callback(self._on_files_dropped)
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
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

    def _filter_quick_search(self, text):
        keyword = str(text or "").strip().lower()
        if not keyword:
            self.filtered_data = []
            self.refresh_data_with_list(self.journal_data)
            return

        fields = ("number", "date", "counterparty", "reason", "category", "income", "expense", "note", "supporting_doc")
        filtered = [entry for entry in self.journal_data if keyword in " ".join(str(entry.get(field, "")) for field in fields).lower()]

        self.filtered_data = filtered
        self.refresh_data_with_list(filtered)

    def _on_cell_double_clicked(self, row, col):
        entries = self.filtered_data if self.filtered_data else self.journal_data
        if not entries or row < 0 or row >= len(entries):
            return
        entry = entries[row]
        doc_name = entry.get("supporting_doc")
        if col == 9 and doc_name and str(doc_name) not in ["—", "-", "None", "null"]:
            show_supporting_document(self, str(doc_name))
        else:
            self._edit_entry_action(item_to_edit=entry)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _edit_selected_action(self):
        entries = self.filtered_data if self.filtered_data else self.journal_data
        if not entries:
            show_message(self, "Modification", "Aucune écriture à modifier dans le journal.", "info")
            return
        if hasattr(self, "mat_tbl") and self.mat_tbl:
            table = self.mat_tbl.get_widget(self.container)
            current_row = table.currentRow() if hasattr(table, "currentRow") else -1
            if 0 <= current_row < len(entries):
                self._edit_entry_action(item_to_edit=entries[current_row])
                return
        show_message(self, "Sélection requise", "Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de modifier.", "info")

    def _delete_selected_action(self):
        entries = self.filtered_data if self.filtered_data else self.journal_data
        if not entries:
            show_message(self, "Suppression", "Aucune écriture à supprimer dans le journal.", "info")
            return
        if hasattr(self, "mat_tbl") and self.mat_tbl:
            table = self.mat_tbl.get_widget(self.container)
            current_row = table.currentRow() if hasattr(table, "currentRow") else -1
            if 0 <= current_row < len(entries):
                entry = entries[current_row]
                if ask_confirmation(
                    self,
                    "Supprimer l'écriture",
                    f"Voulez-vous vraiment supprimer l'écriture '{entry.get('counterparty', '—')} - {entry.get('reason', '—')}' du {entry.get('date', '—')} ?",
                ):
                    if entry in self.journal_data:
                        self.journal_data.remove(entry)
                    if entry in self.filtered_data:
                        self.filtered_data.remove(entry)
                    self._renumber_journal(interactive=False)
                    self.refresh_data()
                    show_message(self, "Suppression", "L'écriture a été supprimée du Livre-Journal.", "success")
                return
        show_message(self, "Sélection requise", "Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de supprimer.", "info")

    def _edit_presets_action(self):
        if not require_fiscal_year(self, "Édition des modèles d'importation"):
            return
        entries, accepted = edit_import_preset(self)
        if accepted and entries:
            new_entries = handle_import_duplicates(self, self.journal_data, entries)
            if new_entries:
                self.journal_data.extend(new_entries)
                self._renumber_journal(interactive=False)
                self.refresh_data()
                show_message(self, "Import Réussi", f"<b>{len(new_entries)} écriture(s) importée(s)</b> dans le Livre-Journal !", "success")

    def _edit_reasons_action(self):
        if not require_fiscal_year(self, "Gestion des motifs et catégories"):
            return
        if edit_reasons_categories_dialog(self):
            self.refresh_data()

    def _search_action(self):
        if not require_fiscal_year(self, "Recherche et filtres dans le journal"):
            return
        search_journal(self, on_updated=self._apply_search_changes)
        self.refresh_data()

    def _apply_search_changes(self):
        """Reload the journal saved by the search dialog, then renumber it as after a deletion."""
        self.refresh_data()
        self._renumber_journal(interactive=False)

    def _edit_entry_action(self, item_to_edit=None):
        if not require_fiscal_year(self, "Encodage du Livre-Journal"):
            return
        edit_journal_entry(
            self,
            self.journal_data,
            item_to_edit=item_to_edit,
            on_updated=lambda: (self._renumber_journal(interactive=False), self.refresh_data()),
        )

    def _import_statement_action(self):
        if not require_fiscal_year(self, "Import d'extrait de compte"):
            return

        path = ask_file_path(self, "Importer Extrait Bancaire (CSV)", "Fichiers Extrait (*.csv *.txt)", mode="open")
        if path and os.path.exists(path):
            if path.lower().endswith((".csv", ".txt")):
                entries, accepted = edit_import_preset(self, file_to_import=path)
                if accepted and entries:
                    new_entries = handle_import_duplicates(self, self.journal_data, entries)
                    if new_entries:
                        self.journal_data.extend(new_entries)
                        self._renumber_journal(interactive=False)
                        self.refresh_data()
                        show_message(
                            self, "Import Extrait CSV", f"<b>{len(new_entries)} opération(s) importée(s)</b> dans le Livre-Journal !", "success"
                        )
            else:
                show_message(self, "Import Extrait", "Format non pris en charge : seuls les fichiers CSV et TXT peuvent être importés.", "warning")

    def _missing_docs_action(self):
        missing = [entry for entry in self.journal_data if not entry.get("supporting_doc") or str(entry.get("supporting_doc")) in ["—", "-", "None", "null"]]
        if not missing:
            show_message(
                self, "Pièces Justificatives", "<b>Toutes les écritures du journal possèdent une pièce justificative rattachée !</b>", "success"
            )
            return

        message = f"<b>{len(missing)} écriture(s) sans pièce justificative rattachée :</b><br><br>"
        for entry in missing[:8]:
            amount = to_money(entry.get("income")) or to_money(entry.get("expense"))
            message += f"• <b>{entry.get('date', '—')} :</b> {entry.get('counterparty', '—')} ({entry.get('reason', '—')}) — {format_euro(amount)}<br>"
        if len(missing) > 8:
            message += f"<br><i>... et {len(missing) - 8} autre(s) écriture(s).</i>"

        show_message(self, "Suivi Pièces Manquantes", message, "warning")

    def _renumber_journal(self, interactive=True):
        if not self.journal_data:
            if interactive:
                show_message(self, "Renumérotation", "Le Livre-Journal est vide.", "info")
            return

        year = read_session_json(META_FILE, {}).get("year", 2026)
        renumber_entries(self.journal_data, year, SessionManager.get_path(DOCUMENTS_DIR))

        self._save_journal()
        self.refresh_data()

        if interactive:
            show_message(
                self,
                "Renumérotation Chronologique",
                f"<b>{len(self.journal_data)} écriture(s) renumérotée(s)</b> par ordre chronologique pour l'exercice {year} !",
                "success",
            )

    def _save_journal(self):
        write_session_json(JOURNAL_FILE, self.journal_data)

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("journal"))
        journal = read_session_json(JOURNAL_FILE, [])
        self.journal_data = journal if isinstance(journal, list) else []

        if self.txt_quick_search and self.txt_quick_search.text().strip():
            self._filter_quick_search(self.txt_quick_search.text())
        else:
            self.refresh_data_with_list(self.journal_data)

    def refresh_data_with_list(self, entries):
        if entries:
            rows = []
            for entry in entries:
                number_item = TableManager.format_cell_item(entry.get("number", "—"), align="center")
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
                account_item = TableManager.format_cell_item(entry.get("account", "—"), align="center")
                note_item = TableManager.format_cell_item(entry.get("note", "—") if entry.get("note") else "—")
                doc_name = entry.get("supporting_doc")
                doc_text = f"{doc_name}" if doc_name and str(doc_name) not in ["—", "-", "None", "null"] else "—"
                doc_item = TableManager.format_cell_item(doc_text, align="center")

                rows.append([number_item, date_item, counterparty_item, reason_item, category_item, income_item, expense_item, account_item, note_item, doc_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucune écriture enregistrée dans cet exercice.")

        # Opening balance
        meta = read_session_json(META_FILE, {})
        year = meta.get("year", 2026)
        opening_bank = to_money(meta.get("initial_bank_balance"))
        opening_cash = to_money(meta.get("initial_cash_balance"))
        opening_total = opening_bank + opening_cash

        if hasattr(self, "lbl_opening") and self.lbl_opening:
            self.lbl_opening.setText(
                f"<b>Solde de Départ au 01/01/{year} :</b> "
                f"Compte Banque = <b>{format_euro(opening_bank)}</b>&nbsp;|&nbsp; "
                f"Caisse Espèces = <b>{format_euro(opening_cash)}</b>&nbsp;|&nbsp; "
                f"<b>Trésorerie Initiale Totale = <font color='{ThemeManager.get_color_hex('success')}'>{format_euro(opening_total)}</font></b>"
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
            self.lbl_summary.setText(
                f"<span style='white-space: nowrap;'><b>Écritures :</b> {len(entries)}</span>{separator}"
                f"<span style='white-space: nowrap;'>Recettes : <b><font color='{success_color}'>+{format_euro(total_income)}</font></b></span>{separator}"
                f"<span style='white-space: nowrap;'>Dépenses : <b><font color='{danger_color}'>-{format_euro(total_expense)}</font></b></span>{separator}"
                f"<span style='white-space: nowrap;'>Résultat Net : <b><font color='{result_color}'>{result_text}</font></b></span>{separator}"
                f"<span style='white-space: nowrap;'>Trésorerie Finale au 31/12 : <b>{format_euro(final_balance)}</b></span>"
            )

    def _on_files_dropped(self, file_paths, row=-1, col=-1):
        if not require_fiscal_year(self, "Ajout de pièce par glisser-déposer"):
            return
        entries = self.filtered_data if self.filtered_data else self.journal_data
        if row >= 0 and row < len(entries):
            entry = entries[row]
            for path in file_paths:
                if os.path.exists(path) and os.path.isfile(path):
                    try:
                        entry["supporting_doc"] = copy_document(
                            path, entry.get("number", ""), entry.get("counterparty", ""), SessionManager.get_path(DOCUMENTS_DIR)
                        )
                    except OSError as err:
                        show_message(self, "Pièce non attachée", f"La pièce justificative n'a pas pu être copiée : {err}", "warning")
                        break
                    self._save_journal()
                    self.refresh_data()
                    show_message(self, "Pièce Attachée", f"Pièce justificative <b>{entry['supporting_doc']}</b> rattachée à l'écriture !", "success")
                    break
        else:
            if file_paths:
                first_path = file_paths[0]
                if first_path.lower().endswith((".csv", ".txt")):
                    self._import_statement_action()
                else:
                    self._edit_entry_action()
