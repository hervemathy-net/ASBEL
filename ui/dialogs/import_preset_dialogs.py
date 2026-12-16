"""
Bank statement import preset editor (CSV column mapping editor) — ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import html
import os
from decimal import Decimal

from core.managers.bank_parser import (
    CUSTOM_PRESET,
    DATE_FORMAT_DMY_DASH,
    DATE_FORMAT_DMY_SLASH,
    DATE_FORMAT_YMD_DASH,
    BankParserManager,
)
from core.managers.fiscal_year import FiscalYearManager
from core.managers.i18n import I18nManager
from core.models.journal_entry import JournalEntry
from core.utils.filenames import META_FILE
from core.utils.formatters import format_euro, has_balance_gap
from core.utils.money import to_money
from core.utils.session_files import read_session_json
from ui.dialogs.messages import ask_confirmation, ask_file_path, ask_text, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QTableWidgetItem,
)


# Choices of the confirmation shown when the layout of a statement is recognised
CHOICE_IMPORT = "import"
CHOICE_CHECK = "check"


def _ask_detected_import(parent_widget, file_path: str, preset_code: str, count: int) -> str | None:
    """
    Ask what to do with a statement whose layout matches a built-in preset.

    Args:
        parent_widget: Parent widget of the dialog.
        file_path: CSV file recognised.
        preset_code: Code of the recognised preset.
        count: Number of operations found in the file.

    Returns:
        ``CHOICE_IMPORT`` to import right away, ``CHOICE_CHECK`` to review the preset, None when cancelled.
    """
    title = I18nManager.tr("ip_confirm_title")
    dlg = DialogManager.create_dialog(parent_widget, title, min_width=460)
    lay = DialogManager.setup_header(dlg, title)

    lbl_text = QLabel(
        I18nManager.tr("ip_confirm_text").format(
            file=os.path.basename(file_path),
            preset=BankParserManager.get_preset_label(preset_code),
            count=count,
        )
    )
    lbl_text.setWordWrap(True)
    lay.addWidget(lbl_text)

    choice = []

    def pick(code):
        choice.append(code)
        dlg.accept()

    btn_import = create_button(
        I18nManager.tr("import"),
        role="primary",
        icon="import",
        tooltip=I18nManager.tr("ip_confirm_import_tooltip"),
        on_click=lambda: pick(CHOICE_IMPORT),
    )
    btn_check = create_button(
        I18nManager.tr("ip_confirm_check"),
        role="secondary",
        icon="settings",
        tooltip=I18nManager.tr("ip_confirm_check_tooltip"),
        on_click=lambda: pick(CHOICE_CHECK),
    )
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.setSpacing(10)
    b_lay.setContentsMargins(18, 6, 18, 18)
    b_lay.addWidget(btn_import)
    b_lay.addWidget(btn_check)
    b_lay.addWidget(btn_cancel)
    dlg.layout().addLayout(b_lay)

    dlg.exec()
    return choice[0] if choice else None


# Maximum number of lines listed in the warning about the balance gaps
MAX_LISTED_GAPS = 8


def _confirm_balance_gaps(parent_widget, entries: list[dict]) -> bool:
    """
    Warn about the lines of a statement whose balance does not follow the previous line.

    Args:
        parent_widget: Parent widget of the dialog.
        entries: Entries extracted from the statement (dictionaries).

    Returns:
        True when there is no gap, or when the user accepts to import anyway.
    """
    flagged = [entry for entry in entries if has_balance_gap(entry)]
    if not flagged:
        return True
    lines = [
        I18nManager.tr("ip_gap_line").format(
            date=html.escape(str(entry.get("date", "—"))),
            counterparty=html.escape(str(entry.get("counterparty", "—"))),
            gap=format_euro(to_money(entry.get("balance_gap")), show_sign=True),
        )
        for entry in flagged[:MAX_LISTED_GAPS]
    ]
    if len(flagged) > MAX_LISTED_GAPS:
        lines.append(I18nManager.tr("ip_gap_more").format(count=len(flagged) - MAX_LISTED_GAPS))
    return ask_confirmation(
        parent_widget,
        I18nManager.tr("ip_gap_title"),
        I18nManager.tr("ip_gap_text").format(count=len(flagged), lines="<br>".join(lines)),
    )


def check_bank_balance(parent_widget, imported: list[dict], journal_data: list[dict]):
    """
    Compare the closing balance of an imported statement with the bank balance computed from the journal.

    The gap that the breaks inside the statement do not explain is the opening gap: the statement does not
    start from the balance of the journal. The oldest imported line is then flagged with it (``balance_gap``),
    so that it is shown in red in the journal. Nothing is shown when the statement has no balance, when it
    ends outside the fiscal year, or when there is no opening gap.

    Args:
        parent_widget: Parent widget of the dialog.
        imported: Entries about to be added to the journal (dictionaries), modified in place.
        journal_data: Entries already in the journal, without the imported ones.
    """
    entries = [JournalEntry.from_dict(entry) for entry in imported]
    closing = BankParserManager.get_closing_balance(entries)
    if closing is None:
        return
    closing_date, statement_balance = closing
    meta = read_session_json(META_FILE, {})
    if closing_date[:4] != str(meta.get("year", "")):
        return
    computed = FiscalYearManager.get_bank_balance([*journal_data, *imported], to_money(meta.get("initial_bank_balance")), closing_date)
    gap = statement_balance - computed
    opening_gap = gap - sum((entry.balance_gap for entry in entries), Decimal("0.00"))
    if opening_gap == 0:
        return
    first_index = BankParserManager.get_opening_index(entries)
    imported[first_index]["balance_gap"] = float(opening_gap)
    show_message(
        parent_widget,
        I18nManager.tr("ip_balance_title"),
        I18nManager.tr("ip_balance_text").format(
            date=closing_date,
            statement=format_euro(statement_balance),
            computed=format_euro(computed),
            gap=format_euro(gap, show_sign=True),
        ),
        "warning",
    )


def import_statement_file(parent_widget, file_path: str) -> tuple[list[dict], bool]:
    """
    Read a bank statement and ask how to import it when its layout is recognised.

    The preset editor opens when the layout is not recognised, when the file cannot be read, or when
    the user chooses to review the preset.

    Args:
        parent_widget: Parent widget of the dialog.
        file_path: CSV file to import.

    Returns:
        A tuple ``(extracted entries as dictionaries, accepted)``.
    """
    known = BankParserManager.parse_known_file(file_path)
    if known:
        preset_code, entries = known
        choice = _ask_detected_import(parent_widget, file_path, preset_code, len(entries))
        if choice is None:
            return [], False
        if choice == CHOICE_IMPORT:
            extracted = [entry.to_dict() for entry in entries]
            return (extracted, True) if _confirm_balance_gaps(parent_widget, extracted) else ([], False)
    return edit_import_preset(parent_widget, file_to_import=file_path)


def edit_import_preset(parent_widget, file_to_import=None) -> tuple[list[dict], bool]:
    """
    Wizard and editor of a bank CSV import preset.

    Everything lives in a single window with an instant live preview: all the column options
    are visible and can be adjusted on the fly.

    Args:
        parent_widget: Parent widget of the dialog.
        file_to_import: CSV file to preview and import (optional, can be chosen in the dialog).

    Returns:
        A tuple ``(extracted entries as dictionaries, accepted)``; the list is empty when the dialog is cancelled.
    """
    from ui.components.material_table import MaterialTable

    presets = BankParserManager.load_import_presets()
    extracted_entries = []

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("ip_dialog"))

    main_lay = DialogManager.setup_scroll(dlg)

    # 1. Header
    hdr = QLabel(I18nManager.tr("ip_header"))
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("ip_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_lay.addWidget(sub)

    # 2. BANK AND FILE CARD (clear, airy form on 2 rows)
    card_file = QFrame()
    card_file.setProperty("class", "card-frame")
    f_file = QGridLayout(card_file)
    f_file.setContentsMargins(14, 12, 14, 12)
    f_file.setVerticalSpacing(10)
    f_file.setHorizontalSpacing(14)

    lbl_preset = QLabel(I18nManager.tr("ip_preset"))
    combo_preset = QComboBox()
    # The stored value is the preset code, only the displayed label is translated
    for preset_code in presets:
        combo_preset.addItem(BankParserManager.get_preset_label(preset_code), preset_code)
    combo_preset.setMinimumHeight(34)

    lbl_enc = QLabel(I18nManager.tr("ip_encoding"))
    combo_encoding = QComboBox()
    combo_encoding.addItems([I18nManager.tr("ip_enc_latin1"), "UTF-8 / UTF-8-SIG", "Windows-1252 / CP1252"])
    combo_encoding.setMinimumHeight(34)

    lbl_path = QLabel(I18nManager.tr("ip_file"))
    txt_file_path = QLineEdit(file_to_import or "")
    txt_file_path.setReadOnly(True)
    txt_file_path.setMinimumHeight(34)
    txt_file_path.setPlaceholderText(I18nManager.tr("ip_no_file_hint"))

    btn_browse_csv = create_button(I18nManager.tr("ip_browse"), role="secondary", icon="open", tooltip=I18nManager.tr("ip_browse_tooltip"))
    btn_browse_csv.setMinimumHeight(34)

    btn_new_preset = create_button(
        I18nManager.tr("ip_new_preset"), role="secondary", icon="edit", tooltip=I18nManager.tr("ip_new_preset_tooltip")
    )
    btn_delete_preset = create_button(
        I18nManager.tr("ip_delete_preset"), role="secondary", icon="delete", tooltip=I18nManager.tr("ip_delete_preset_tooltip")
    )

    f_file.addWidget(lbl_preset, 0, 0)
    f_file.addWidget(combo_preset, 0, 1)
    f_file.addWidget(lbl_enc, 0, 2)
    f_file.addWidget(combo_encoding, 0, 3)

    f_file.addWidget(lbl_path, 1, 0)
    f_file.addWidget(txt_file_path, 1, 1, 1, 2)
    f_file.addWidget(btn_browse_csv, 1, 3)

    preset_buttons = QHBoxLayout()
    preset_buttons.setSpacing(10)
    preset_buttons.addWidget(btn_new_preset)
    preset_buttons.addWidget(btn_delete_preset)
    preset_buttons.addStretch()
    f_file.addLayout(preset_buttons, 2, 1, 1, 3)

    main_lay.addWidget(card_file)

    # 3. CSV STRUCTURE AND COLUMN MAPPING GROUP (everything visible side by side)
    grp_cols = QGroupBox(I18nManager.tr("ip_group_columns"))
    lay_cols = QGridLayout(grp_cols)
    lay_cols.setContentsMargins(14, 12, 14, 12)
    lay_cols.setVerticalSpacing(10)
    lay_cols.setHorizontalSpacing(20)

    # Left column: general structure of the CSV
    combo_delim = QComboBox()
    combo_delim.addItems([I18nManager.tr("ip_delim_semicolon"), I18nManager.tr("ip_delim_comma"), I18nManager.tr("ip_delim_tab")])
    combo_delim.setMinimumHeight(32)

    spn_start = QSpinBox()
    spn_start.setRange(1, 50)
    spn_start.setValue(2)
    spn_start.setMinimumHeight(32)

    combo_fmt = QComboBox()
    # The stored value is the language-independent code (preset ``date_format``), only the displayed label is translated
    combo_fmt.addItem(I18nManager.tr("ip_fmt_dmy_slash"), DATE_FORMAT_DMY_SLASH)
    combo_fmt.addItem(I18nManager.tr("ip_fmt_ymd_dash"), DATE_FORMAT_YMD_DASH)
    combo_fmt.addItem(I18nManager.tr("ip_fmt_dmy_dash"), DATE_FORMAT_DMY_DASH)
    combo_fmt.setMinimumHeight(32)

    combo_mode = QComboBox()
    combo_mode.addItems([I18nManager.tr("ip_mode_double"), I18nManager.tr("ip_mode_single")])
    combo_mode.setMinimumHeight(32)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_delimiter")), 0, 0)
    lay_cols.addWidget(combo_delim, 0, 1)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_start_line")), 1, 0)
    lay_cols.addWidget(spn_start, 1, 1)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_date_format")), 2, 0)
    lay_cols.addWidget(combo_fmt, 2, 1)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_amount_mode")), 3, 0)
    lay_cols.addWidget(combo_mode, 3, 1)

    # Right column: numbers of the columns in the CSV (1-based)
    spn_date = QSpinBox()
    spn_date.setRange(1, 40)
    spn_date.setValue(1)
    spn_date.setMinimumHeight(32)

    spn_counterparty = QSpinBox()
    spn_counterparty.setRange(1, 40)
    spn_counterparty.setValue(2)
    spn_counterparty.setMinimumHeight(32)

    spn_reason = QSpinBox()
    spn_reason.setRange(1, 40)
    spn_reason.setValue(3)
    spn_reason.setMinimumHeight(32)

    spn_debit = QSpinBox()
    spn_debit.setRange(0, 40)
    spn_debit.setValue(3)
    spn_debit.setMinimumHeight(32)

    spn_credit = QSpinBox()
    spn_credit.setRange(0, 40)
    spn_credit.setValue(4)
    spn_credit.setMinimumHeight(32)

    spn_amount = QSpinBox()
    spn_amount.setRange(0, 40)
    spn_amount.setValue(4)
    spn_amount.setMinimumHeight(32)

    spn_balance = QSpinBox()
    spn_balance.setRange(0, 40)
    spn_balance.setValue(0)
    spn_balance.setMinimumHeight(32)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_date")), 0, 2)
    lay_cols.addWidget(spn_date, 0, 3)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_counterparty")), 1, 2)
    lay_cols.addWidget(spn_counterparty, 1, 3)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_reason")), 2, 2)
    lay_cols.addWidget(spn_reason, 2, 3)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_debit")), 3, 2)
    lay_cols.addWidget(spn_debit, 3, 3)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_credit")), 4, 2)
    lay_cols.addWidget(spn_credit, 4, 3)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_amount")), 5, 2)
    lay_cols.addWidget(spn_amount, 5, 3)

    lay_cols.addWidget(QLabel(I18nManager.tr("ip_col_balance")), 6, 2)
    lay_cols.addWidget(spn_balance, 6, 3)

    main_lay.addWidget(grp_cols)

    # 4. LIVE PREVIEW PANEL
    lbl_prev_status = QLabel(I18nManager.tr("ip_preview_title"))
    lbl_prev_status.setObjectName("viewTitle")
    main_lay.addWidget(lbl_prev_status)

    preview_table = MaterialTable(
        [
            I18nManager.tr("col_date"),
            I18nManager.tr("col_counterparty"),
            I18nManager.tr("col_reason"),
            I18nManager.tr("col_income"),
            I18nManager.tr("col_expense"),
            I18nManager.tr("col_balance"),
        ]
    )
    preview_widget = preview_table.get_widget(dlg)
    preview_widget.setMinimumHeight(180)
    main_lay.addWidget(preview_widget, 1)

    current_file = [file_to_import]

    def on_mode_changed():
        is_double = combo_mode.currentIndex() == 0
        spn_debit.setEnabled(is_double)
        spn_credit.setEnabled(is_double)
        spn_amount.setEnabled(not is_double)
        refresh_live_preview()

    def refresh_live_preview():
        """Parse the selected CSV file with the current column mapping and refresh the preview table."""
        file_path = current_file[0]
        extracted_entries.clear()

        if not file_path or not os.path.exists(file_path):
            preview_table.setRowCount(1)
            preview_table.setItem(0, 0, QTableWidgetItem("—"))
            preview_table.setItem(0, 1, QTableWidgetItem(I18nManager.tr("ip_no_file_row").format(button=I18nManager.tr("ip_browse"))))
            preview_table.setItem(0, 2, QTableWidgetItem("—"))
            preview_table.setItem(0, 3, QTableWidgetItem("0,00 €"))
            preview_table.setItem(0, 4, QTableWidgetItem("0,00 €"))
            preview_table.setItem(0, 5, QTableWidgetItem("0,00 €"))
            lbl_prev_status.setText(I18nManager.tr("ip_no_file_status"))
            return

        enc_idx = combo_encoding.currentIndex()
        enc_code = "latin1" if enc_idx == 0 else ("utf-8-sig" if enc_idx == 1 else "cp1252")

        delimiter = ";" if combo_delim.currentIndex() == 0 else ("," if combo_delim.currentIndex() == 1 else "\t")
        start_line = spn_start.value()
        fmt_date = combo_fmt.currentData()
        is_double = combo_mode.currentIndex() == 0

        cfg_mapping = {
            "preset": combo_preset.currentData(),
            "delimiter": delimiter,
            "start_line": start_line,
            "date_format": fmt_date,
            "encoding": enc_code,
            "amount_mode": "double" if is_double else "single",
            "col_date": spn_date.value(),
            "col_counterparty": spn_counterparty.value(),
            "col_reason": spn_reason.value(),
            "col_debit": spn_debit.value(),
            "col_credit": spn_credit.value(),
            "col_amount": spn_amount.value(),
            "col_balance": max(0, spn_balance.value()),
        }

        try:
            entries = BankParserManager.parse_file(file_path, cfg_mapping)
            extracted_entries.extend(entry.to_dict() for entry in entries)

            if extracted_entries:
                rows = []
                for entry in extracted_entries:
                    date_item = TableManager.format_cell_item(entry.get("date"), align="center")
                    counterparty_item = TableManager.format_cell_item(entry.get("counterparty"))
                    reason_item = TableManager.format_cell_item(entry.get("reason"))
                    income_item = TableManager.format_amount_item(entry.get("income", 0))
                    expense_item = TableManager.format_amount_item(entry.get("expense", 0))
                    if entry.get("balance") is None:
                        balance_item = TableManager.format_cell_item("—", align="right")
                    else:
                        balance_item = TableManager.format_amount_item(entry["balance"])
                    row = [date_item, counterparty_item, reason_item, income_item, expense_item, balance_item]
                    if has_balance_gap(entry):
                        gap_text = format_euro(to_money(entry.get("balance_gap")), show_sign=True)
                        TableManager.mark_row(row, I18nManager.tr("jr_gap_tooltip").format(gap=gap_text))
                    rows.append(row)
                TableManager.populate_table(preview_table, rows)
                lbl_prev_status.setText(
                    I18nManager.tr("ip_preview_done").format(
                        color=ThemeManager.get_color_hex("success"),
                        count=len(extracted_entries),
                        file=os.path.basename(file_path),
                    )
                )
            else:
                TableManager.populate_table(preview_table, [], empty_message=I18nManager.tr("ip_no_valid_rows"))
                lbl_prev_status.setText(I18nManager.tr("ip_no_data").format(color=ThemeManager.get_color_hex("warning")))
        except Exception as err:
            lbl_prev_status.setText(I18nManager.tr("ip_read_error").format(color=ThemeManager.get_color_hex("danger"), error=err))

    def load_preset_into_form(preset_code):
        cfg = presets.get(preset_code, BankParserManager.DEFAULT_IMPORT_PRESETS.get(CUSTOM_PRESET))
        if not cfg:
            return

        delimiter = cfg.get("delimiter", ";")
        combo_delim.blockSignals(True)
        combo_delim.setCurrentIndex(0 if delimiter == ";" else (1 if delimiter == "," else 2))
        combo_delim.blockSignals(False)

        spn_start.blockSignals(True)
        spn_start.setValue(cfg.get("start_line", 2))
        spn_start.blockSignals(False)

        combo_fmt.blockSignals(True)
        fmt_index = combo_fmt.findData(cfg.get("date_format", DATE_FORMAT_DMY_SLASH))
        if fmt_index >= 0:
            combo_fmt.setCurrentIndex(fmt_index)
        combo_fmt.blockSignals(False)

        enc_cfg = cfg.get("encoding", "ISO-8859-1")
        combo_encoding.blockSignals(True)
        if "ISO" in enc_cfg or "latin" in enc_cfg.lower():
            combo_encoding.setCurrentIndex(0)
        elif "UTF" in enc_cfg:
            combo_encoding.setCurrentIndex(1)
        else:
            combo_encoding.setCurrentIndex(2)
        combo_encoding.blockSignals(False)

        is_double = cfg.get("amount_mode") == "double"
        combo_mode.blockSignals(True)
        combo_mode.setCurrentIndex(0 if is_double else 1)
        combo_mode.blockSignals(False)

        for spn, key in [
            (spn_date, "col_date"),
            (spn_counterparty, "col_counterparty"),
            (spn_reason, "col_reason"),
            (spn_debit, "col_debit"),
            (spn_credit, "col_credit"),
            (spn_amount, "col_amount"),
            (spn_balance, "col_balance"),
        ]:
            spn.blockSignals(True)
            spn.setValue(cfg.get(key, 0))
            spn.blockSignals(False)

        on_mode_changed()

    # Direct live connections
    combo_preset.currentIndexChanged.connect(lambda _: load_preset_into_form(combo_preset.currentData()))
    combo_encoding.currentIndexChanged.connect(lambda _: refresh_live_preview())
    combo_delim.currentIndexChanged.connect(lambda _: refresh_live_preview())
    spn_start.valueChanged.connect(lambda _: refresh_live_preview())
    spn_date.valueChanged.connect(lambda _: refresh_live_preview())
    spn_counterparty.valueChanged.connect(lambda _: refresh_live_preview())
    spn_reason.valueChanged.connect(lambda _: refresh_live_preview())
    combo_mode.currentIndexChanged.connect(lambda _: on_mode_changed())
    spn_debit.valueChanged.connect(lambda _: refresh_live_preview())
    spn_credit.valueChanged.connect(lambda _: refresh_live_preview())
    spn_amount.valueChanged.connect(lambda _: refresh_live_preview())
    spn_balance.valueChanged.connect(lambda _: refresh_live_preview())
    combo_fmt.currentIndexChanged.connect(lambda _: refresh_live_preview())

    def browse_file():
        selected_path = ask_file_path(dlg, I18nManager.tr("ip_pick_csv"), I18nManager.tr("ip_csv_filter"), mode="open")
        if selected_path and os.path.exists(selected_path):
            current_file[0] = selected_path
            txt_file_path.setText(selected_path)
            user_match = BankParserManager.find_user_preset(selected_path)
            if user_match:
                select_preset(user_match[0])
                load_preset_into_form(user_match[0])
                return
            auto_cfg = BankParserManager.auto_detect_config(selected_path)
            if auto_cfg:
                delimiter = auto_cfg.get("delimiter", ";")
                combo_delim.setCurrentIndex(0 if delimiter == ";" else (1 if delimiter == "," else 2))
                spn_start.setValue(auto_cfg.get("start_line", 2))
                spn_date.setValue(auto_cfg.get("col_date", 1))
                spn_counterparty.setValue(auto_cfg.get("col_counterparty", 2))
                spn_reason.setValue(auto_cfg.get("col_reason", 3))
                combo_mode.setCurrentIndex(0 if auto_cfg.get("amount_mode") == "double" else 1)
                spn_debit.setValue(auto_cfg.get("col_debit", 3))
                spn_credit.setValue(auto_cfg.get("col_credit", 4))
                spn_amount.setValue(auto_cfg.get("col_amount", 5))
                spn_balance.setValue(auto_cfg.get("col_balance", 6))
            on_mode_changed()

    btn_browse_csv.clicked.connect(browse_file)

    def read_form() -> dict:
        """Return the settings shown in the form, with the header row of the loaded file."""
        delimiter = ";" if combo_delim.currentIndex() == 0 else ("," if combo_delim.currentIndex() == 1 else "\t")
        encoding = "ISO-8859-1" if combo_encoding.currentIndex() == 0 else ("UTF-8" if combo_encoding.currentIndex() == 1 else "CP1252")
        settings = {
            "delimiter": delimiter,
            "start_line": spn_start.value(),
            "date_format": combo_fmt.currentData(),
            "encoding": encoding,
            "amount_mode": "double" if combo_mode.currentIndex() == 0 else "single",
            "col_date": spn_date.value(),
            "col_counterparty": spn_counterparty.value(),
            "col_reason": spn_reason.value(),
            "col_debit": spn_debit.value(),
            "col_credit": spn_credit.value(),
            "col_amount": spn_amount.value(),
            "col_balance": spn_balance.value(),
        }
        header = BankParserManager.read_header(current_file[0], settings)
        if header:
            settings["header"] = header
        return settings

    def save_preset():
        preset_code = combo_preset.currentData() or CUSTOM_PRESET
        presets[preset_code] = read_form()
        BankParserManager.save_import_presets(presets)
        show_message(dlg, I18nManager.tr("ip_saved_title"), I18nManager.tr("ip_saved").format(name=BankParserManager.get_preset_label(preset_code)), "success")

    def update_delete_button():
        """Only the presets created by the user can be deleted."""
        btn_delete_preset.setEnabled(not BankParserManager.is_builtin_preset(combo_preset.currentData()))

    def new_preset():
        name, accepted = ask_text(dlg, I18nManager.tr("ip_new_title"), I18nManager.tr("ip_new_prompt"))
        if not accepted:
            return
        error_key = BankParserManager.validate_preset_name(name, presets)
        if error_key:
            show_message(dlg, I18nManager.tr("ip_name_invalid_title"), I18nManager.tr(error_key), "warning")
            return
        presets[name] = read_form()
        BankParserManager.save_import_presets(presets)
        combo_preset.blockSignals(True)
        combo_preset.addItem(name, name)
        combo_preset.setCurrentIndex(combo_preset.count() - 1)
        combo_preset.blockSignals(False)
        update_delete_button()
        show_message(dlg, I18nManager.tr("ip_saved_title"), I18nManager.tr("ip_saved").format(name=name), "success")

    def delete_preset():
        code = combo_preset.currentData()
        if BankParserManager.is_builtin_preset(code):
            return
        if not ask_confirmation(dlg, I18nManager.tr("ip_delete_title"), I18nManager.tr("ip_delete_confirm").format(name=code)):
            return
        presets.pop(code, None)
        BankParserManager.save_import_presets(presets)
        # Removing the current item selects another one, which reloads the form and the button state
        combo_preset.removeItem(combo_preset.currentIndex())

    btn_new_preset.clicked.connect(new_preset)
    btn_delete_preset.clicked.connect(delete_preset)
    combo_preset.currentIndexChanged.connect(lambda _: update_delete_button())
    update_delete_button()

    # 5. FIXED FOOTER
    btn_save_preset = create_button(
        I18nManager.tr("ip_save_preset"), role="secondary", icon="save", tooltip=I18nManager.tr("ip_save_preset_tooltip"), on_click=save_preset
    )
    btn_save_preset.setMinimumHeight(36)

    btn_import_now = create_button(I18nManager.tr("import"), role="primary", icon="import", tooltip=I18nManager.tr("ip_import_tooltip"))
    btn_import_now.setMinimumHeight(36)

    def validate_and_import():
        if not extracted_entries:
            refresh_live_preview()
        if extracted_entries:
            if not _confirm_balance_gaps(dlg, extracted_entries):
                return
            save_preset()
            dlg.accept()
        else:
            show_message(dlg, I18nManager.tr("ip_import_title"), I18nManager.tr("ip_import_empty"), "warning")

    btn_import_now.clicked.connect(validate_and_import)

    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)
    btn_cancel.setMinimumHeight(36)

    b_lay = QHBoxLayout()
    b_lay.setSpacing(10)
    b_lay.addWidget(btn_save_preset)
    b_lay.addWidget(btn_import_now)
    b_lay.addWidget(btn_cancel)
    # The buttons stay below the scroll area, always visible
    b_lay.setContentsMargins(18, 6, 18, 18)
    dlg.layout().addLayout(b_lay)

    def select_preset(code):
        """Select a preset in the combo box when it exists."""
        index = combo_preset.findData(code)
        if index >= 0:
            combo_preset.setCurrentIndex(index)

    # Initialization
    if file_to_import and os.path.exists(file_to_import):
        current_file[0] = file_to_import
        txt_file_path.setText(file_to_import)
        fn_lower = os.path.basename(file_to_import).lower()
        user_match = BankParserManager.find_user_preset(file_to_import)
        if user_match:
            select_preset(user_match[0])
        elif "beobank" in fn_lower:
            select_preset("beobank")
        elif "fortis" in fn_lower or "bnp" in fn_lower:
            select_preset("bnp_paribas_fortis")
        elif "belfius" in fn_lower:
            select_preset("belfius")
        elif "kbc" in fn_lower or "cbc" in fn_lower:
            select_preset("kbc_cbc")
        elif "ing" in fn_lower:
            select_preset("ing_belgium")
        elif "argenta" in fn_lower:
            select_preset("argenta")
        else:
            auto_cfg = BankParserManager.auto_detect_config(file_to_import)
            if auto_cfg:
                select_preset(auto_cfg.get("preset"))

    load_preset_into_form(combo_preset.currentData())

    return (extracted_entries if dlg.exec() == QDialog.Accepted else []), (dlg.result() == QDialog.Accepted)
