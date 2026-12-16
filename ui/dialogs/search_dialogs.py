"""
Search dialogs — global search and advanced filters in the journal.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.pdf_report import PdfReportManager
from core.models.journal_entry import ACCOUNT_BANK, ACCOUNT_CASH
from core.utils.filenames import JOURNAL_FILE
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import get_doc_label
from ui.components.material_table import MaterialTable
from ui.dialogs.journal_dialogs import get_document_notice, release_document
from ui.dialogs.messages import ask_confirmation, ask_file_path, show_message
from ui.dialogs.reasons_dialog import load_reasons_categories
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon
from ui.utils.background import run_in_background


def get_account_label(account: str) -> str:
    """
    Return the translated name of a treasury account code.

    Args:
        account: stored code (``ACCOUNT_BANK`` or ``ACCOUNT_CASH``); other values are left as stored.

    Returns:
        The label of the account in the active language.
    """
    keys = {ACCOUNT_BANK: "bank", ACCOUNT_CASH: "cash"}
    key = keys.get(account)
    return I18nManager.tr(key) if key else str(account)


def search_journal(parent_widget, on_updated=None):
    """
    Open the dialog to browse and search the journal.

    Offers instant multi-criteria filtering (keywords, quarters, amounts, reasons and
    categories), a PDF export and the direct editing of entries.

    Args:
        parent_widget: widget the dialog is attached to (it may expose the entry form).
        on_updated: callback called after an entry has been deleted.
    """
    journal_data = read_session_json(JOURNAL_FILE, [])
    if not isinstance(journal_data, list):
        journal_data = []

    reasons = load_reasons_categories()

    dlg = QDialog(parent_widget)
    dlg.setWindowTitle(I18nManager.tr("sr_window"))
    dlg.resize(960, 640)
    dlg.setMinimumHeight(480)
    apply_window_icon(dlg)

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 16, 18, 16)
    main_lay.setSpacing(10)

    hdr = QLabel(I18nManager.tr("sr_header"))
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
    lbl_keyword = QLabel(I18nManager.tr("sr_keyword"))
    txt_keyword = QLineEdit()
    txt_keyword.setPlaceholderText(I18nManager.tr("sr_keyword_hint"))

    lbl_type = QLabel(I18nManager.tr("sr_type"))
    combo_type = QComboBox()
    combo_type.addItems([I18nManager.tr("sr_type_all"), I18nManager.tr("sr_type_income"), I18nManager.tr("sr_type_expense")])

    row_keyword.addWidget(lbl_keyword)
    row_keyword.addWidget(txt_keyword, 2)
    row_keyword.addWidget(lbl_type)
    row_keyword.addWidget(combo_type, 1)
    filter_lay.addLayout(row_keyword)

    # Row 2: period (from / to) and quarter shortcuts
    row_period = QHBoxLayout()
    row_period.setSpacing(8)
    row_period.addWidget(QLabel(I18nManager.tr("sr_from")))
    txt_date_from = QLineEdit()
    txt_date_from.setPlaceholderText(I18nManager.tr("sr_date_hint"))
    txt_date_from.setMaximumWidth(110)
    row_period.addWidget(txt_date_from)

    row_period.addWidget(QLabel(I18nManager.tr("sr_to")))
    txt_date_to = QLineEdit()
    txt_date_to.setPlaceholderText(I18nManager.tr("sr_date_hint"))
    txt_date_to.setMaximumWidth(110)
    row_period.addWidget(txt_date_to)

    btn_q1 = create_button(I18nManager.tr("sr_q1"), role="secondary", icon="calendar")
    btn_q2 = create_button(I18nManager.tr("sr_q2"), role="secondary", icon="calendar")
    btn_q3 = create_button(I18nManager.tr("sr_q3"), role="secondary", icon="calendar")
    btn_q4 = create_button(I18nManager.tr("sr_q4"), role="secondary", icon="calendar")
    btn_all_year = create_button(I18nManager.tr("sr_all_year"), role="secondary", icon="calendar")

    for button in [btn_q1, btn_q2, btn_q3, btn_q4, btn_all_year]:
        row_period.addWidget(button)
    filter_lay.addLayout(row_period)

    # Row 3: amounts, reasons and categories
    row_amount = QHBoxLayout()
    row_amount.setSpacing(8)
    row_amount.addWidget(QLabel(I18nManager.tr("sr_amount_between")))
    txt_amount_min = QLineEdit()
    txt_amount_min.setPlaceholderText(I18nManager.tr("sr_min"))
    txt_amount_min.setMaximumWidth(80)
    row_amount.addWidget(txt_amount_min)

    row_amount.addWidget(QLabel(I18nManager.tr("sr_and")))
    txt_amount_max = QLineEdit()
    txt_amount_max.setPlaceholderText(I18nManager.tr("sr_max"))
    txt_amount_max.setMaximumWidth(80)
    row_amount.addWidget(txt_amount_max)

    row_amount.addWidget(QLabel(I18nManager.tr("sr_reason")))
    combo_reason = QComboBox()
    combo_reason.addItems([I18nManager.tr("sr_all_reasons"), *sorted(reasons.keys())])
    row_amount.addWidget(combo_reason, 1)

    row_amount.addWidget(QLabel(I18nManager.tr("sr_category")))
    combo_category = QComboBox()
    combo_category.addItems([I18nManager.tr("sr_all_categories")])
    row_amount.addWidget(combo_category, 1)
    filter_lay.addLayout(row_amount)

    # Row 4: apply / reset
    row_actions = QHBoxLayout()
    btn_search = create_button(I18nManager.tr("apply"), role="primary", icon="search", tooltip=I18nManager.tr("sr_apply_tooltip"))
    btn_reset = create_button(I18nManager.tr("sr_reset"), role="secondary", icon="refresh", tooltip=I18nManager.tr("sr_reset_tooltip"))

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
    lbl_summary = QLabel(I18nManager.tr("sr_summary_init"))
    summary_lay.addWidget(lbl_summary)
    main_lay.addWidget(summary_frame)

    # Search results table
    results_table = MaterialTable(
        [
            I18nManager.tr("col_number"),
            I18nManager.tr("col_date"),
            I18nManager.tr("col_counterparty"),
            I18nManager.tr("col_reason"),
            I18nManager.tr("col_subcategory"),
            I18nManager.tr("col_income"),
            I18nManager.tr("col_expense"),
            I18nManager.tr("col_account"),
            I18nManager.tr("col_note"),
            I18nManager.tr("col_doc_status"),
        ]
    )
    table_widget = results_table.get_widget(dlg)
    main_lay.addWidget(table_widget, 1)

    filtered = []

    def load_categories():
        selected_reason = combo_reason.currentText()
        combo_category.blockSignals(True)
        combo_category.clear()
        combo_category.addItem(I18nManager.tr("sr_all_categories"))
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
                account_item = TableManager.format_cell_item(get_account_label(entry.get("account", "—")), align="center")
                note_item = TableManager.format_cell_item(entry.get("note", "—") if entry.get("note") else "—")
                doc = entry.get("supporting_doc")
                doc_text = get_doc_label(doc) if doc and str(doc) not in ["—", "-", "None", "null"] else "—"
                doc_item = TableManager.format_cell_item(doc_text, align="center")

                rows.append(
                    [number_item, date_item, counterparty_item, reason_item, category_item, income_item, expense_item, account_item, note_item, doc_item]
                )
            TableManager.populate_table(results_table, rows)
        else:
            TableManager.populate_table(results_table, [], empty_message=I18nManager.tr("sr_empty"))

        net_result = total_income - total_expense
        result_color = "#059669" if net_result >= 0 else "#dc2626"
        result_sign = "+" if net_result > 0 else ""
        income_text = f"+{total_income:,.2f} €".replace(",", "").replace(".", ",")
        expense_text = f"-{total_expense:,.2f} €".replace(",", "").replace(".", ",")
        net_text = f"{result_sign}{net_result:,.2f} €".replace(",", "").replace(".", ",")

        lbl_summary.setText(
            I18nManager.tr("sr_summary").format(
                count=len(filtered),
                income=income_text,
                expense=expense_text,
                color=result_color,
                net=net_text,
            )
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

    btn_edit = create_button(I18nManager.tr("edit_transaction"), role="primary", icon="edit", tooltip=I18nManager.tr("jr_edit_tooltip"))
    btn_delete = create_button(I18nManager.tr("delete_transaction"), role="danger", icon="delete", tooltip=I18nManager.tr("jr_delete_tooltip"))
    btn_export_pdf = create_button(I18nManager.tr("sr_export_pdf"), role="secondary", icon="pdf", tooltip=I18nManager.tr("sr_export_selection"))
    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)

    bottom_lay.addWidget(btn_edit)
    bottom_lay.addWidget(btn_delete)
    bottom_lay.addWidget(btn_export_pdf)
    bottom_lay.addStretch()
    bottom_lay.addWidget(btn_close)
    main_lay.addLayout(bottom_lay)

    def reload_journal():
        """Reload the journal from the session, as a renumbering may have changed it."""
        reloaded = read_session_json(JOURNAL_FILE, [])
        journal_data.clear()
        journal_data.extend(reloaded if isinstance(reloaded, list) else [])

    def edit_selection():
        row = table_widget.currentRow() if table_widget else -1
        if 0 <= row < len(filtered):
            entry = filtered[row]
            # Edit through the parent widget when it exposes the entry form
            if hasattr(parent_widget, "_edit_entry_action"):
                parent_widget._edit_entry_action(item_to_edit=entry)
                reload_journal()
                run_search()

    def delete_selection():
        row = table_widget.currentRow() if table_widget else -1
        if 0 <= row < len(filtered):
            entry = filtered[row]
            confirmation = I18nManager.tr("sr_delete_confirm").format(number=entry.get("number", ""))
            if ask_confirmation(dlg, I18nManager.tr("jr_delete_title"), confirmation + get_document_notice(entry, journal_data)):
                if entry in journal_data:
                    journal_data.remove(entry)
                    release_document(dlg, entry, journal_data)
                    write_session_json(JOURNAL_FILE, journal_data)
                    if callable(on_updated):
                        on_updated()
                    reload_journal()
                    run_search()

    def describe_filters() -> list[tuple[str, str]]:
        """Return the active filters as (label, value) pairs, for the PDF export."""
        active = []
        keyword = txt_keyword.text().strip()
        if keyword:
            active.append((I18nManager.tr("pr_filter_keyword"), keyword))
        if combo_type.currentIndex() > 0:
            active.append((I18nManager.tr("pr_filter_type"), combo_type.currentText()))
        if txt_date_from.text().strip():
            active.append((I18nManager.tr("pr_filter_from"), txt_date_from.text().strip()))
        if txt_date_to.text().strip():
            active.append((I18nManager.tr("pr_filter_to"), txt_date_to.text().strip()))
        if txt_amount_min.text().strip():
            active.append((I18nManager.tr("pr_filter_amount_min"), txt_amount_min.text().strip()))
        if txt_amount_max.text().strip():
            active.append((I18nManager.tr("pr_filter_amount_max"), txt_amount_max.text().strip()))
        if combo_reason.currentIndex() > 0:
            active.append((I18nManager.tr("pr_filter_reason"), combo_reason.currentText()))
        if combo_category.currentIndex() > 0:
            active.append((I18nManager.tr("pr_filter_category"), combo_category.currentText()))
        return active

    def export_pdf():
        if not filtered:
            show_message(dlg, I18nManager.tr("sr_export_title"), I18nManager.tr("sr_export_empty"), "info")
            return

        default_name = f"Rapport_Recherche_Journal_{datetime.date.today().strftime('%Y%m%d')}.pdf"
        path = ask_file_path(dlg, I18nManager.tr("sr_export_selection"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=default_name)
        if not path:
            return

        pdf_path = Path(path)
        if pdf_path.suffix.lower() != ".pdf":
            pdf_path = pdf_path.with_suffix(".pdf")

        # The PDF is built in a worker thread; its inputs are read here, in the interface thread
        entries = list(filtered)
        org_meta = get_organization_metadata()
        active_filters = describe_filters()

        def finish(_result):
            btn_export_pdf.setEnabled(True)
            show_message(dlg, I18nManager.tr("sr_pdf_done_title"), I18nManager.tr("sr_pdf_done").format(path=pdf_path), "success")

        def fail(err):
            btn_export_pdf.setEnabled(True)
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("report_failed").format(error=err), "error")

        btn_export_pdf.setEnabled(False)
        run_in_background(lambda: PdfReportManager.generate_journal_pdf(entries, org_meta, pdf_path, active_filters), finish, fail)

    btn_edit.clicked.connect(edit_selection)
    btn_delete.clicked.connect(delete_selection)
    btn_export_pdf.clicked.connect(export_pdf)

    # Initial search
    run_search()

    dlg.exec()
