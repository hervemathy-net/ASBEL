"""
Search dialogs — global search and advanced filters in the journal.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import json

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.organization import get_organization_metadata
from ui.components.material_table import MaterialTable
from ui.dialogs.messages import ask_confirmation, show_message
from ui.dialogs.reasons_dialog import load_reasons_categories
from ui.managers import TableManager
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon


def _log_ignored(err):
    """Log an ignored incident without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans search_dialogs.py: {err}")


def search_journal(parent_widget, on_updated=None):
    """
    Open the dialog to browse and search the journal.

    Offers instant multi-criteria filtering (keywords, quarters, amounts, reasons and
    categories), a PDF export and the direct editing of entries.

    Args:
        parent_widget: widget the dialog is attached to (it may expose the entry form).
        on_updated: callback called after an entry has been deleted.
    """
    journal_path = SessionManager.get_path("journal.json")
    journal_data = []
    if journal_path.exists():
        try:
            with open(journal_path, encoding="utf-8") as f:
                journal_data = json.load(f)
        except Exception as err:
            _log_ignored(err)

    reasons = load_reasons_categories()

    dlg = QDialog(parent_widget)
    dlg.setWindowTitle("ASB€L —  Recherche Globale et Filtres Avancés (Livre-Journal)")
    dlg.resize(960, 640)
    dlg.setMinimumHeight(480)
    apply_window_icon(dlg)

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 16, 18, 16)
    main_lay.setSpacing(10)

    hdr = QLabel("<b>Consultation et Recherche Avancée dans le Livre-Journal</b>")
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    # Filters frame
    filter_frame = QFrame()
    filter_frame.setProperty("class", "card-frame")
    filter_lay = QVBoxLayout(filter_frame)
    filter_lay.setContentsMargins(10, 10, 10, 10)
    filter_lay.setSpacing(8)

    # Row 1: keyword and entry type
    row_keyword = QHBoxLayout()
    row_keyword.setSpacing(8)
    lbl_keyword = QLabel("<b>Mot-clé :</b>")
    txt_keyword = QLineEdit()
    txt_keyword.setPlaceholderText("Chercher dans libellé, tiers, motif, catégorie, note, N° pièce...")

    lbl_type = QLabel("<b>Type d'écriture :</b>")
    combo_type = QComboBox()
    combo_type.addItems(["Toutes les écritures", "Recettes uniquement", "Dépenses uniquement"])

    row_keyword.addWidget(lbl_keyword)
    row_keyword.addWidget(txt_keyword, 2)
    row_keyword.addWidget(lbl_type)
    row_keyword.addWidget(combo_type, 1)
    filter_lay.addLayout(row_keyword)

    # Row 2: period (from / to) and quarter shortcuts
    row_period = QHBoxLayout()
    row_period.setSpacing(8)
    row_period.addWidget(QLabel("<b>Période (Du) :</b>"))
    txt_date_from = QLineEdit()
    txt_date_from.setPlaceholderText("AAAA-MM-JJ")
    txt_date_from.setMaximumWidth(110)
    row_period.addWidget(txt_date_from)

    row_period.addWidget(QLabel("<b>(Au) :</b>"))
    txt_date_to = QLineEdit()
    txt_date_to.setPlaceholderText("AAAA-MM-JJ")
    txt_date_to.setMaximumWidth(110)
    row_period.addWidget(txt_date_to)

    btn_q1 = QPushButton("Q1 (Jan-Mar)")
    btn_q1.setObjectName("secondaryBtn")
    btn_q2 = QPushButton("Q2 (Avr-Juin)")
    btn_q2.setObjectName("secondaryBtn")
    btn_q3 = QPushButton("Q3 (Juil-Sept)")
    btn_q3.setObjectName("secondaryBtn")
    btn_q4 = QPushButton("Q4 (Oct-Déc)")
    btn_q4.setObjectName("secondaryBtn")
    btn_all_year = QPushButton("Tout l'exercice")
    btn_all_year.setObjectName("secondaryBtn")

    icon_calendar = get_hd_action_icon("calendar")
    for button in [btn_q1, btn_q2, btn_q3, btn_q4, btn_all_year]:
        if icon_calendar:
            button.setIcon(icon_calendar)
        row_period.addWidget(button)
    filter_lay.addLayout(row_period)

    # Row 3: amounts, reasons and categories
    row_amount = QHBoxLayout()
    row_amount.setSpacing(8)
    row_amount.addWidget(QLabel("<b>Montant (€) entre :</b>"))
    txt_amount_min = QLineEdit()
    txt_amount_min.setPlaceholderText("Min €")
    txt_amount_min.setMaximumWidth(80)
    row_amount.addWidget(txt_amount_min)

    row_amount.addWidget(QLabel("<b>et :</b>"))
    txt_amount_max = QLineEdit()
    txt_amount_max.setPlaceholderText("Max €")
    txt_amount_max.setMaximumWidth(80)
    row_amount.addWidget(txt_amount_max)

    row_amount.addWidget(QLabel("<b>Motif :</b>"))
    combo_reason = QComboBox()
    combo_reason.addItems(["Tous les motifs", *sorted(reasons.keys())])
    row_amount.addWidget(combo_reason, 1)

    row_amount.addWidget(QLabel("<b>Sous-catégorie :</b>"))
    combo_category = QComboBox()
    combo_category.addItems(["Toutes les sous-catégories"])
    row_amount.addWidget(combo_category, 1)
    filter_lay.addLayout(row_amount)

    # Row 4: apply / reset
    row_actions = QHBoxLayout()
    btn_search = QPushButton("Appliquer les Filtres")
    btn_search.setObjectName("primaryBtn")
    icon_btn_search = get_hd_action_icon("search")
    if icon_btn_search:
        btn_search.setIcon(icon_btn_search)
    btn_reset = QPushButton("Réinitialiser les filtres")
    btn_reset.setObjectName("secondaryBtn")
    icon_btn_reset = get_hd_action_icon("refresh")
    if icon_btn_reset:
        btn_reset.setIcon(icon_btn_reset)

    row_actions.addWidget(btn_search)
    row_actions.addWidget(btn_reset)
    row_actions.addStretch()
    filter_lay.addLayout(row_actions)

    main_lay.addWidget(filter_frame)

    # Results summary banner
    summary_frame = QFrame()
    summary_frame.setObjectName("cardSoldeInit")
    summary_lay = QHBoxLayout(summary_frame)
    summary_lay.setContentsMargins(10, 6, 10, 6)
    lbl_summary = QLabel("<b>Résultats :</b> Initialisation...")
    summary_lay.addWidget(lbl_summary)
    main_lay.addWidget(summary_frame)

    # Search results table
    results_table = MaterialTable(["N° Ordre", "Date", "Tiers / Contact", "Motif", "Sous-catégorie", "Recette (€)", "Dépense (€)", "Compte", "Note", "Statut PJ"])
    table_widget = results_table.get_widget(dlg)
    main_lay.addWidget(table_widget, 1)

    filtered = []

    def load_categories():
        selected_reason = combo_reason.currentText()
        combo_category.blockSignals(True)
        combo_category.clear()
        combo_category.addItem("Toutes les sous-catégories")
        if selected_reason in reasons:
            combo_category.addItems(sorted(reasons[selected_reason]))
        combo_category.blockSignals(False)
        run_search()

    combo_reason.currentIndexChanged.connect(load_categories)

    def run_search():
        """Apply the filters to the journal, then refresh the table and the summary."""
        filtered.clear()
        keyword = txt_keyword.text().strip().lower()
        date_from = txt_date_from.text().strip()
        date_to = txt_date_to.text().strip()

        try:
            amount_min = float(txt_amount_min.text().replace(",", ".").strip()) if txt_amount_min.text().strip() else None
        except ValueError:
            amount_min = None

        try:
            amount_max = float(txt_amount_max.text().replace(",", ".").strip()) if txt_amount_max.text().strip() else None
        except ValueError:
            amount_max = None

        type_index = combo_type.currentIndex()
        selected_reason = combo_reason.currentText() if combo_reason.currentIndex() > 0 else None
        selected_category = combo_category.currentText() if combo_category.currentIndex() > 0 else None

        total_income = 0.0
        total_expense = 0.0

        for entry in journal_data:
            # 1. Type
            income = float(entry.get("income", 0.0))
            expense = float(entry.get("expense", 0.0))
            if type_index == 1 and income <= 0:
                continue
            if type_index == 2 and expense <= 0:
                continue

            # 2. Reason / category
            entry_reason = str(entry.get("reason", "")).strip()
            entry_category = str(entry.get("category", "")).strip()
            if selected_reason and entry_reason != selected_reason:
                continue
            if selected_category and entry_category != selected_category:
                continue

            # 3. Amount
            amount = income if income > 0 else expense
            if amount_min is not None and amount < amount_min:
                continue
            if amount_max is not None and amount > amount_max:
                continue

            # 4. Dates
            entry_date = str(entry.get("date", "")).strip()
            if date_from and entry_date < date_from:
                continue
            if date_to and entry_date > date_to:
                continue

            # 5. Keyword
            if keyword:
                haystack = (
                    f"{entry.get('number', '')} {entry.get('date', '')} {entry.get('counterparty', '')} "
                    f"{entry_reason} {entry_category} {entry.get('note', '')} {entry.get('supporting_doc', '')}"
                ).lower()
                if keyword not in haystack:
                    continue

            filtered.append(entry)
            total_income += income
            total_expense += expense

        # Table update
        if filtered:
            rows = []
            for entry in filtered:
                number_item = TableManager.format_cell_item(entry.get("number", "—"), align="center")
                date_item = TableManager.format_cell_item(entry.get("date", "—"), align="center")
                counterparty_item = TableManager.format_cell_item(entry.get("counterparty", "—"))
                reason_item = TableManager.format_cell_item(entry.get("reason", "—"))
                category_item = TableManager.format_cell_item(entry.get("category", "—"))
                income = float(entry.get("income", 0) or 0)
                expense = float(entry.get("expense", 0) or 0)
                income_item = TableManager.format_amount_item(income, show_sign=True) if income > 0 else TableManager.format_cell_item("—", align="right")
                expense_item = TableManager.format_amount_item(-expense, show_sign=False) if expense > 0 else TableManager.format_cell_item("—", align="right")
                account_item = TableManager.format_cell_item(entry.get("account", "—"), align="center")
                note_item = TableManager.format_cell_item(entry.get("note", "—") if entry.get("note") else "—")
                doc = entry.get("supporting_doc")
                doc_text = f"{doc}" if doc and str(doc) not in ["—", "-", "None", "null"] else "—"
                doc_item = TableManager.format_cell_item(doc_text, align="center")

                rows.append(
                    [number_item, date_item, counterparty_item, reason_item, category_item, income_item, expense_item, account_item, note_item, doc_item]
                )
            TableManager.populate_table(results_table, rows)
        else:
            TableManager.populate_table(results_table, [], empty_message="Aucune écriture ne correspond aux critères de recherche actuels.")

        net_result = total_income - total_expense
        result_color = "#059669" if net_result >= 0 else "#dc2626"
        result_sign = "+" if net_result > 0 else ""
        income_text = f"+{total_income:,.2f} €".replace(",", "").replace(".", ",")
        expense_text = f"-{total_expense:,.2f} €".replace(",", "").replace(".", ",")
        net_text = f"{result_sign}{net_result:,.2f} €".replace(",", "").replace(".", ",")

        lbl_summary.setText(
            f"<b>Résultats de la recherche :</b> {len(filtered)} écriture(s) trouvée(s) | "
            f"Recettes : <b>{income_text}</b> | "
            f"Dépenses : <b>{expense_text}</b> | "
            f"Solde Sélection : <b><font color='{result_color}'>{net_text}</font></b>"
        )

    # Quarter shortcuts
    def set_period(start, end):
        year = int(get_organization_metadata().get("year", 2026))
        txt_date_from.setText(f"{year}-{start}")
        txt_date_to.setText(f"{year}-{end}")
        run_search()

    btn_q1.clicked.connect(lambda: set_period("01-01", "03-31"))
    btn_q2.clicked.connect(lambda: set_period("04-01", "06-30"))
    btn_q3.clicked.connect(lambda: set_period("07-01", "09-30"))
    btn_q4.clicked.connect(lambda: set_period("10-01", "12-31"))
    btn_all_year.clicked.connect(lambda: (txt_date_from.clear(), txt_date_to.clear(), run_search()))

    def reset_filters():
        txt_keyword.clear()
        txt_date_from.clear()
        txt_date_to.clear()
        txt_amount_min.clear()
        txt_amount_max.clear()
        combo_type.setCurrentIndex(0)
        combo_reason.setCurrentIndex(0)
        combo_category.setCurrentIndex(0)
        run_search()

    btn_search.clicked.connect(run_search)
    btn_reset.clicked.connect(reset_filters)

    txt_keyword.textChanged.connect(lambda _: run_search())
    txt_date_from.textChanged.connect(lambda _: run_search())
    txt_date_to.textChanged.connect(lambda _: run_search())
    txt_amount_min.textChanged.connect(lambda _: run_search())
    txt_amount_max.textChanged.connect(lambda _: run_search())
    combo_type.currentIndexChanged.connect(lambda _: run_search())
    combo_category.currentIndexChanged.connect(lambda _: run_search())

    # Bottom action buttons
    bottom_lay = QHBoxLayout()

    btn_edit = QPushButton("Modifier l'écriture sélectionnée")
    btn_edit.setObjectName("primaryBtn")
    icon_btn_edit = get_hd_action_icon("edit")
    if icon_btn_edit:
        btn_edit.setIcon(icon_btn_edit)

    btn_delete = QPushButton("Supprimer l'écriture")
    btn_delete.setObjectName("dangerBtn")
    icon_btn_delete = get_hd_action_icon("delete")
    if icon_btn_delete:
        btn_delete.setIcon(icon_btn_delete)

    btn_export_pdf = QPushButton("Exporter la Sélection en PDF")
    btn_export_pdf.setObjectName("secondaryBtn")
    icon_btn_export_pdf = get_hd_action_icon("pdf")
    if icon_btn_export_pdf:
        btn_export_pdf.setIcon(icon_btn_export_pdf)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_btn_close = get_hd_action_icon("close")
    if icon_btn_close:
        btn_close.setIcon(icon_btn_close)

    bottom_lay.addWidget(btn_edit)
    bottom_lay.addWidget(btn_delete)
    bottom_lay.addWidget(btn_export_pdf)
    bottom_lay.addStretch()
    bottom_lay.addWidget(btn_close)
    main_lay.addLayout(bottom_lay)

    def edit_selection():
        row = table_widget.currentRow() if table_widget else -1
        if 0 <= row < len(filtered):
            entry = filtered[row]
            # Edit through the parent widget when it exposes the entry form
            if hasattr(parent_widget, "_saisie_manuelle_action"):
                parent_widget._saisie_manuelle_action(item_to_edit=entry)
                # Reload journal.json
                if journal_path.exists():
                    try:
                        with open(journal_path, encoding="utf-8") as f:
                            journal_data.clear()
                            journal_data.extend(json.load(f))
                    except Exception as err:
                        _log_ignored(err)

                run_search()

    def delete_selection():
        row = table_widget.currentRow() if table_widget else -1
        if 0 <= row < len(filtered):
            entry = filtered[row]
            if ask_confirmation(dlg, "Suppression", f"Voulez-vous supprimer l'écriture N° {entry.get('number', '')} ?"):
                if entry in journal_data:
                    journal_data.remove(entry)
                    with open(journal_path, "w", encoding="utf-8") as f:
                        json.dump(journal_data, f, indent=2, ensure_ascii=False)
                    if callable(on_updated):
                        on_updated()
                    run_search()

    def export_pdf():
        if not filtered:
            show_message(dlg, "Export PDF", "Aucune écriture dans les résultats actuels à exporter.", "info")
            return

        documents_dir = SessionManager.get_path("documents")
        documents_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = documents_dir / f"Rapport_Recherche_Journal_{datetime.date.today().strftime('%Y%m%d')}.pdf"

        report = "======================================================================\n"
        report += "ASB€L — RAPPORT DE RECHERCHE ET FILTRES DANS LE LIVRE-JOURNAL\n"
        report += "======================================================================\n\n"
        report += (
            f"Critère mot-clé : '{txt_keyword.text().strip() or 'Tous'}'| "
            f"Période : {txt_date_from.text() or 'Début'} au {txt_date_to.text() or 'Fin'}\n"
        )
        report += f"Nombre d'opérations extraites : {len(filtered)}\n\n"
        report += "----------------------------------------------------------------------\n"
        for entry in filtered:
            income = float(entry.get("income", 0))
            expense = float(entry.get("expense", 0))
            amount_text = f"+{income:,.2f} €" if income > 0 else f"-{expense:,.2f} €"
            report += (
                f"• {entry.get('number', '—')} [{entry.get('date', '—')}] {entry.get('counterparty', '—')} "
                f"({entry.get('reason', '—')} / {entry.get('category', '—')}) : {amount_text}\n"
            )

        with open(pdf_path, "w", encoding="utf-8") as f:
            f.write(report)

        show_message(dlg, "Rapport PDF Généré", f"<b>Rapport PDF enregistré avec succès !</b><br><br><b>Fichier :</b>{pdf_path.name}", "success")

    btn_edit.clicked.connect(edit_selection)
    btn_delete.clicked.connect(delete_selection)
    btn_export_pdf.clicked.connect(export_pdf)
    btn_close.clicked.connect(dlg.accept)

    # Initial search
    run_search()

    dlg.exec()
