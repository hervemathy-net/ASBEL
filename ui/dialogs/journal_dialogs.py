"""
Journal dialogs — dialog to add or edit an entry of the journal.
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import html
import os
from decimal import Decimal

from core.managers.i18n import I18nManager
from core.managers.journal_numbering import renumber_entries
from core.managers.pcmn import PCMNManager
from core.managers.session import SessionManager
from core.models.journal_entry import ACCOUNT_BANK, ACCOUNT_CASH, JournalEntry
from core.utils.entry_ids import next_entry_id
from core.utils.filenames import DOCUMENTS_DIR, META_FILE
from core.utils.formatters import format_euro
from core.utils.money import to_money
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import copy_document, delete_document, get_doc_label, has_supporting_doc, is_doc_shared, is_managed_name
from ui.components.material_table import MaterialTable
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_confirmation, ask_file_path, show_message
from ui.dialogs.reasons_dialog import add_or_update_reason_category, load_reasons_categories
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.form import FormManager
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon


def is_doc_matching(name: str, keyword: str) -> bool:
    """
    Tell whether a document file name matches a filter typed by the user.

    The filter can be the document number (``3`` or ``003``, or the beginning of a number) or a
    part of the name.

    Args:
        name: File name of the document (``003_Proximus.pdf``).
        keyword: Text typed in the filter field.

    Returns:
        True when the document must be shown.
    """
    keyword = keyword.strip().lower()
    if not keyword:
        return True
    if is_managed_name(name):
        label = get_doc_label(name)
        if keyword.isdigit() and int(label) == int(keyword):
            return True
        if label.startswith(keyword):
            return True
        text = name.split("_", 1)[1].lower()
    else:
        text = name.lower()
    return keyword in text


def pick_existing_document(parent_widget) -> str | None:
    """
    Let the user pick a supporting document already archived in the fiscal year.

    Args:
        parent_widget: widget the dialog is attached to.

    Returns:
        The file name of the chosen document, or None when nothing was chosen.
    """
    docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
    names = sorted(path.name for path in docs_dir.iterdir() if path.is_file()) if docs_dir.is_dir() else []
    if not names:
        show_message(parent_widget, I18nManager.tr("pd_dialog"), I18nManager.tr("pd_none"), "info")
        return None

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("pd_dialog"))
    dlg.setWindowTitle(I18nManager.tr("pd_dialog"))
    dlg.resize(560, 460)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("pd_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    txt_filter = QLineEdit()
    txt_filter.setPlaceholderText(I18nManager.tr("pd_filter_hint"))
    txt_filter.setClearButtonEnabled(True)
    lay.addWidget(txt_filter)

    table = MaterialTable([I18nManager.tr("pd_col_number"), I18nManager.tr("da_col_file")])
    lay.addWidget(table.get_widget(dlg), 1)

    shown = []
    chosen = {"name": None}

    def refresh():
        shown[:] = [name for name in names if is_doc_matching(name, txt_filter.text())]
        if not shown:
            TableManager.populate_table(table, [], empty_message=I18nManager.tr("pd_no_match"))
            return
        rows = []
        for name in shown:
            number = get_doc_label(name) if is_managed_name(name) else "—"
            rows.append([TableManager.format_cell_item(number, align="center"), TableManager.format_cell_item(name)])
        TableManager.populate_table(table, rows)

    def choose(row):
        if not 0 <= row < len(shown):
            show_message(dlg, I18nManager.tr("jr_select_title"), I18nManager.tr("md_select"), "info")
            return
        chosen["name"] = shown[row]
        dlg.accept()

    def choose_on_enter():
        choose(0 if len(shown) == 1 else table.currentRow())

    txt_filter.textChanged.connect(lambda _: refresh())
    txt_filter.returnPressed.connect(choose_on_enter)
    table.cellDoubleClicked.connect(lambda row, _col: choose(row))

    btn_choose = create_button(
        I18nManager.tr("pd_choose"),
        role="primary",
        icon="open",
        tooltip=I18nManager.tr("pd_choose_tooltip"),
        on_click=lambda: choose(table.currentRow()),
    )
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_choose, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    refresh()
    txt_filter.setFocus()
    dlg.exec()
    return chosen["name"]


def edit_journal_entry(parent_widget, journal_data: list, item_to_edit: dict | None = None, on_updated=None):
    """
    Add an entry to the journal, or edit an existing one.

    Args:
        parent_widget: widget the dialog is attached to.
        journal_data: list of entry dictionaries, modified in place.
        item_to_edit: the entry to edit, or None to add a new one.
        on_updated: callback called once the journal has been modified.
    """
    is_edit = item_to_edit is not None
    if not require_fiscal_year(parent_widget, I18nManager.tr("jr_entry_title")):
        return

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("jr_form_dialog"))
    dlg.setWindowTitle(I18nManager.tr("jr_form_title_edit" if is_edit else "jr_form_title_new"))
    dlg.resize(540, 500)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("jr_form_header_edit" if is_edit else "jr_form_header_new"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    default_date = str(item_to_edit.get("date", datetime.date.today().strftime("%Y-%m-%d"))) if is_edit else datetime.date.today().strftime("%Y-%m-%d")
    txt_date = QLineEdit(default_date)

    txt_counterparty = QLineEdit(str(item_to_edit.get("counterparty", "")) if is_edit else "")
    txt_counterparty.setPlaceholderText(I18nManager.tr("jr_form_counterparty_hint"))

    reasons = load_reasons_categories()
    all_reasons = sorted(reasons.keys())

    combo_reason = QComboBox()
    combo_reason.setEditable(True)
    combo_reason.addItems(all_reasons)

    combo_category = QComboBox()
    combo_category.setEditable(True)

    def update_categories():
        known_categories = reasons.get(combo_reason.currentText().strip(), [])
        current_category = combo_category.currentText().strip()

        combo_category.blockSignals(True)
        combo_category.clear()
        if known_categories:
            combo_category.addItems(sorted(known_categories))
        if current_category:
            combo_category.setEditText(current_category)
        combo_category.blockSignals(False)

    combo_reason.currentTextChanged.connect(lambda _: update_categories())
    combo_reason.editTextChanged.connect(lambda _: update_categories())

    if is_edit:
        combo_reason.setEditText(str(item_to_edit.get("reason", "")))
        update_categories()
        initial_category = str(item_to_edit.get("category", ""))
        if initial_category:
            combo_category.setEditText(initial_category)
    elif all_reasons:
        combo_reason.setCurrentIndex(0)
        update_categories()

    combo_type = QComboBox()
    combo_type.addItems([I18nManager.tr("income"), I18nManager.tr("expense")])
    if is_edit and float(item_to_edit.get("expense", 0)) > 0:
        combo_type.setCurrentIndex(1)

    combo_pcmn = QComboBox()
    for code in sorted(PCMNManager.load_accounts()):
        combo_pcmn.addItem(PCMNManager.get_account_label(code), code)

    def select_pcmn_code(code):
        for index in range(combo_pcmn.count()):
            if combo_pcmn.itemData(index) == code:
                combo_pcmn.setCurrentIndex(index)
                break

    def update_pcmn_code():
        code = PCMNManager.detect_pcmn_code(
            combo_reason.currentText().strip(),
            combo_category.currentText().strip(),
            is_income=combo_type.currentIndex() == 0,
        )
        select_pcmn_code(code)

    combo_reason.currentTextChanged.connect(lambda _: update_pcmn_code())
    combo_type.currentIndexChanged.connect(lambda _: update_pcmn_code())

    initial_pcmn = str(item_to_edit.get("pcmn_code", "")) if is_edit else ""
    if initial_pcmn:
        select_pcmn_code(initial_pcmn)
    else:
        update_pcmn_code()

    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.01, 1000000.0)
    initial_amount = (float(item_to_edit.get("income", 0)) or float(item_to_edit.get("expense", 0))) if is_edit else 50.0
    spn_amount.setValue(initial_amount)
    spn_amount.setSuffix("€")

    combo_account = QComboBox()
    combo_account.addItem(I18nManager.tr("bank"), ACCOUNT_BANK)
    combo_account.addItem(I18nManager.tr("cash"), ACCOUNT_CASH)
    if is_edit and item_to_edit.get("account") == ACCOUNT_CASH:
        combo_account.setCurrentIndex(1)

    txt_note = QLineEdit(str(item_to_edit.get("note", "")) if is_edit else "")
    txt_supporting_doc = QLineEdit(get_doc_label(item_to_edit.get("supporting_doc", "")) if is_edit else "")
    txt_supporting_doc.setReadOnly(True)

    btn_browse_doc = create_button(I18nManager.tr("attach_doc"), role="secondary", icon="open")

    # "source": file to copy on save; "existing": name of a document already archived (no copy)
    pending_doc = {"source": None, "existing": None}

    def browse_document():
        source = ask_file_path(dlg, I18nManager.tr("jr_form_pick_doc"), I18nManager.tr("jr_form_doc_filter"), mode="open")
        if source and os.path.exists(source):
            # The file is copied and renamed on save, once the order number of the entry is known
            pending_doc["source"] = source
            pending_doc["existing"] = None
            txt_supporting_doc.setText(os.path.basename(source))

    btn_browse_doc.clicked.connect(browse_document)

    def use_existing_document():
        name = pick_existing_document(dlg)
        if name:
            pending_doc["source"] = None
            pending_doc["existing"] = name
            txt_supporting_doc.setText(get_doc_label(name))

    btn_existing_doc = create_button(
        I18nManager.tr("pd_button"),
        role="secondary",
        icon="open",
        tooltip=I18nManager.tr("pd_button_tooltip"),
        on_click=use_existing_document,
    )

    lbl_date_feedback = QLabel()
    lbl_date_feedback.setObjectName("subText")
    lbl_amount_feedback = QLabel()
    lbl_amount_feedback.setObjectName("subText")

    FormManager.validate_date_field(txt_date, lbl_date_feedback, required=True)
    FormManager.validate_amount_field(spn_amount, lbl_amount_feedback, min_amount=0.01, required=True)

    f_lay.addRow(I18nManager.tr("jr_form_date"), txt_date)
    f_lay.addRow("", lbl_date_feedback)
    f_lay.addRow(I18nManager.tr("jr_form_counterparty"), txt_counterparty)
    f_lay.addRow(I18nManager.tr("jr_form_reason"), combo_reason)
    f_lay.addRow(I18nManager.tr("jr_form_category"), combo_category)
    f_lay.addRow(I18nManager.tr("jr_form_type"), combo_type)
    f_lay.addRow(I18nManager.tr("jr_form_amount"), spn_amount)
    f_lay.addRow("", lbl_amount_feedback)
    f_lay.addRow(I18nManager.tr("jr_form_pcmn"), combo_pcmn)
    f_lay.addRow(I18nManager.tr("jr_form_account"), combo_account)
    f_lay.addRow(I18nManager.tr("jr_form_note"), txt_note)
    f_lay.addRow(I18nManager.tr("jr_form_doc"), txt_supporting_doc)
    doc_buttons = QHBoxLayout()
    doc_buttons.addWidget(btn_browse_doc)
    doc_buttons.addWidget(btn_existing_doc)
    f_lay.addRow("", doc_buttons)

    lay.addLayout(f_lay)

    def save_entry():
        amount_value = spn_amount.value()
        is_income = combo_type.currentIndex() == 0
        reason = combo_reason.currentText().strip() or I18nManager.tr("jr_default_reason")
        category = combo_category.currentText().strip() or I18nManager.tr("jr_default_category")

        add_or_update_reason_category(reason, category)

        amount = Decimal(str(amount_value)).quantize(Decimal("0.01"))
        previous_doc = str(item_to_edit.get("supporting_doc") or "—") if is_edit else "—"
        supporting_doc = pending_doc["existing"] or previous_doc
        journal_entry = JournalEntry(
            entry_id=(item_to_edit.get("entry_id") if is_edit else None) or next_entry_id(journal_data),
            date=txt_date.text().strip(),
            counterparty=txt_counterparty.text().strip() or I18nManager.tr("jr_default_counterparty"),
            reason=reason,
            category=category,
            pcmn_code=combo_pcmn.currentData() or "610000",
            income=amount if is_income else Decimal("0.00"),
            expense=Decimal("0.00") if is_income else amount,
            account=combo_account.currentData(),
            note=txt_note.text().strip(),
            supporting_doc=supporting_doc,
            number=str(item_to_edit.get("number", "")) if is_edit else "",
            balance=item_to_edit.get("balance") if is_edit else None,
            balance_gap=item_to_edit.get("balance_gap") if is_edit else 0,
        )
        entry = journal_entry.to_dict()

        if is_edit and item_to_edit in journal_data:
            journal_data[journal_data.index(item_to_edit)] = entry
        else:
            journal_data.append(entry)

        if pending_doc["source"]:
            # Number the entries first, so that the document is named after its final number
            documents_dir = SessionManager.get_path(DOCUMENTS_DIR)
            renumber_entries(journal_data, documents_dir)
            try:
                entry["supporting_doc"] = copy_document(pending_doc["source"], entry["number"], entry["counterparty"], documents_dir)
            except OSError as err:
                show_message(dlg, I18nManager.tr("jr_attach_fail_title"), I18nManager.tr("jr_attach_fail").format(error=err), "warning")

        if on_updated:
            on_updated()
        amount_text = f"{amount_value:.2f}".replace(".", ",")
        show_message(
            dlg,
            I18nManager.tr("jr_form_saved_title"),
            I18nManager.tr("jr_form_saved").format(amount=amount_text),
            "success",
        )
        dlg.accept()

    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=save_entry)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def edit_opening_balances(parent_widget, on_updated=None):
    """
    Edit the bank and cash balances on 1 January of the active fiscal year.

    The operation is sensitive (the balances feed the annexes and the check of the bank statements):
    it is refused on a frozen fiscal year and needs a confirmation before the balances can be typed.

    Args:
        parent_widget: widget the dialog is attached to.
        on_updated: callback called once the balances have been saved.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("jr_opening_action")):
        return
    if not ask_confirmation(parent_widget, I18nManager.tr("jr_opening_edit_title"), I18nManager.tr("jr_opening_warning")):
        return

    meta = read_session_json(META_FILE, {})

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("jr_opening_edit_title"))
    dlg.setWindowTitle(I18nManager.tr("jr_opening_edit_title"))
    dlg.resize(460, 220)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>{I18nManager.tr('jr_opening_edit_title')}</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    def make_spin(key: str) -> QDoubleSpinBox:
        spin = QDoubleSpinBox()
        spin.setRange(-1000000000.0, 1000000000.0)
        spin.setDecimals(2)
        spin.setSuffix("€")
        spin.setValue(float(to_money(meta.get(key))))
        return spin

    spn_bank = make_spin("initial_bank_balance")
    spn_cash = make_spin("initial_cash_balance")

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)
    f_lay.addRow(I18nManager.tr("fw_field_bank"), spn_bank)
    f_lay.addRow(I18nManager.tr("fw_field_cash"), spn_cash)
    lay.addLayout(f_lay)

    def save_balances():
        meta["initial_bank_balance"] = float(to_money(spn_bank.value()))
        meta["initial_cash_balance"] = float(to_money(spn_cash.value()))
        if not write_session_json(META_FILE, meta):
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("jr_opening_failed"), "error")
            return
        if on_updated:
            on_updated()
        show_message(dlg, I18nManager.tr("jr_opening_edit_title"), I18nManager.tr("jr_opening_saved"), "success")
        dlg.accept()

    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=save_balances)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def is_doc_missing(entry: dict) -> bool:
    """Return True when a journal entry has no supporting document attached."""
    return not has_supporting_doc(entry)


def get_document_notice(entry: dict, entries: list) -> str:
    """
    Build the text added to the confirmation of the deletion of an entry, about its supporting document.

    Args:
        entry: Entry about to be deleted.
        entries: Entries of the journal (including this one).

    Returns:
        An HTML fragment saying that the document is deleted too, or kept because another entry uses it
        (empty string when the entry has no document).
    """
    if not has_supporting_doc(entry):
        return ""
    key = "jr_delete_doc_shared" if is_doc_shared(entry, entries) else "jr_delete_doc_removed"
    return "<br><br>" + I18nManager.tr(key).format(name=html.escape(str(entry["supporting_doc"])))


def release_document(parent_widget, entry: dict, entries: list):
    """
    Delete the supporting document of an entry that has just been removed from the journal.

    The document is kept when another entry still uses it. A failure is reported to the user.

    Args:
        parent_widget: widget the message is attached to.
        entry: Entry that has been removed.
        entries: Entries remaining in the journal.
    """
    if not has_supporting_doc(entry) or is_doc_shared(entry, entries):
        return
    name = str(entry["supporting_doc"])
    if not delete_document(name, SessionManager.get_path(DOCUMENTS_DIR)):
        show_message(
            parent_widget,
            I18nManager.tr("error"),
            I18nManager.tr("jr_delete_doc_failed").format(name=html.escape(name)),
            "warning",
        )


def attach_missing_docs(parent_widget, journal_data: list, on_updated=None):
    """
    Show the entries without supporting document and let the user attach one to each.

    A document is attached to the selected entry (button or double-click), or by dropping
    a file onto its row.

    Args:
        parent_widget: widget the dialog is attached to.
        journal_data: list of entry dictionaries, modified in place.
        on_updated: callback called after each document attached (to save the journal).
    """
    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("missing_vouchers"))
    dlg.setWindowTitle(I18nManager.tr("missing_vouchers"))
    dlg.resize(760, 480)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("md_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_hint = QLabel(I18nManager.tr("md_hint"))
    lbl_hint.setWordWrap(True)
    lay.addWidget(lbl_hint)

    lbl_count = QLabel()
    lay.addWidget(lbl_count)

    headers = [I18nManager.tr(key) for key in ("col_date", "col_counterparty", "col_reason", "col_amount")]
    table = MaterialTable(headers)
    lay.addWidget(table.get_widget(dlg), 1)

    missing = []

    def refresh():
        missing[:] = [entry for entry in journal_data if is_doc_missing(entry)]
        if not missing:
            lbl_count.setText(I18nManager.tr("jr_vouchers_all"))
            TableManager.populate_table(table, [], empty_message=I18nManager.tr("jr_vouchers_all"))
            return
        lbl_count.setText(I18nManager.tr("jr_vouchers_missing").format(count=len(missing)))
        rows = []
        for entry in missing:
            amount = to_money(entry.get("income")) or to_money(entry.get("expense"))
            rows.append(
                [
                    TableManager.format_cell_item(entry.get("date", "—"), align="center"),
                    TableManager.format_cell_item(entry.get("counterparty", "—")),
                    TableManager.format_cell_item(entry.get("reason", "—")),
                    TableManager.format_cell_item(format_euro(amount), align="right"),
                ]
            )
        TableManager.populate_table(table, rows)

    def attach(entry, source):
        if not require_fiscal_year(dlg, I18nManager.tr("md_action")):
            return
        try:
            entry["supporting_doc"] = copy_document(
                source, entry.get("number", ""), entry.get("counterparty", ""), SessionManager.get_path(DOCUMENTS_DIR)
            )
        except OSError as err:
            show_message(dlg, I18nManager.tr("jr_attach_fail_title"), I18nManager.tr("jr_attach_fail").format(error=err), "warning")
            return
        if on_updated:
            on_updated()
        refresh()

    def pick_document(row):
        if not 0 <= row < len(missing):
            show_message(dlg, I18nManager.tr("jr_select_title"), I18nManager.tr("md_select"), "info")
            return
        source = ask_file_path(dlg, I18nManager.tr("jr_form_pick_doc"), I18nManager.tr("jr_form_doc_filter"), mode="open")
        if source and os.path.exists(source):
            attach(missing[row], source)

    def on_files_dropped(file_paths, row=-1, col=-1):
        if not 0 <= row < len(missing):
            return
        for path in file_paths:
            if os.path.isfile(path):
                attach(missing[row], path)
                break

    table.set_file_drop_callback(on_files_dropped)
    table.cellDoubleClicked.connect(lambda row, _col: pick_document(row))

    btn_attach = create_button(
        I18nManager.tr("md_attach"),
        role="primary",
        icon="open",
        tooltip=I18nManager.tr("md_attach_tooltip"),
        on_click=lambda: pick_document(table.currentRow()),
    )
    def link_existing(row):
        if not 0 <= row < len(missing):
            show_message(dlg, I18nManager.tr("jr_select_title"), I18nManager.tr("md_select"), "info")
            return
        if not require_fiscal_year(dlg, I18nManager.tr("md_action")):
            return
        name = pick_existing_document(dlg)
        if not name:
            return
        missing[row]["supporting_doc"] = name
        if on_updated:
            on_updated()
        refresh()

    btn_existing = create_button(
        I18nManager.tr("pd_button"),
        role="secondary",
        icon="open",
        tooltip=I18nManager.tr("pd_button_tooltip"),
        on_click=lambda: link_existing(table.currentRow()),
    )
    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_attach, 2)
    btn_lay.addWidget(btn_existing, 2)
    btn_lay.addWidget(btn_close, 1)
    lay.addLayout(btn_lay)

    refresh()
    dlg.exec()
