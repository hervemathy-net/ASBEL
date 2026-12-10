"""
Bank statement import preset editor (CSV column mapping editor) — ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json
import os
import re

from core.managers.bank_parser import BankParserManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import IMPORT_PRESETS_FILE
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers import DialogManager, TableManager, ThemeManager, create_button
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTableWidgetItem,
    QVBoxLayout,
)

# Name of the generic preset: displayed to the user (hence in French) and used as the default key.
CUSTOM_PRESET_NAME = "Modèle Personnalisé"

DEFAULT_IMPORT_PRESETS = {
    "Beobank CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "double",
        "col_date": 1,
        "col_debit": 3,
        "col_credit": 4,
        "col_counterparty": 5,
        "col_balance": 6,
        "col_reason": 7,
        "col_amount": 0,
    },
    "Belfius CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 2,
        "col_counterparty": 5,
        "col_amount": 11,
        "col_reason": 15,
        "col_debit": 0,
        "col_credit": 0,
        "col_balance": 0,
    },
    "BNP Paribas Fortis CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 2,
        "col_amount": 4,
        "col_counterparty": 9,
        "col_reason": 10,
        "col_debit": 0,
        "col_credit": 0,
        "col_balance": 0,
    },
    "KBC / CBC CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "double",
        "col_date": 6,
        "col_balance": 10,
        "col_credit": 11,
        "col_debit": 12,
        "col_counterparty": 15,
        "col_reason": 18,
        "col_amount": 0,
    },
    "ING Belgique CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 5,
        "col_amount": 7,
        "col_counterparty": 9,
        "col_reason": 11,
        "col_debit": 0,
        "col_credit": 0,
        "col_balance": 0,
    },
    "Argenta CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 2,
        "col_amount": 6,
        "col_counterparty": 10,
        "col_reason": 11,
        "col_debit": 0,
        "col_credit": 0,
        "col_balance": 0,
    },
    CUSTOM_PRESET_NAME: {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "UTF-8",
        "amount_mode": "single",
        "col_date": 1,
        "col_counterparty": 2,
        "col_reason": 3,
        "col_amount": 4,
        "col_debit": 0,
        "col_credit": 0,
        "col_balance": 0,
    },
}


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in import_preset_dialogs.py: {err}")


def load_import_presets() -> dict:
    """
    Load the import presets saved in the session.

    The built-in bank presets always override the saved ones, so that they stay up to date;
    the user-defined presets (including the custom one) are kept as saved.

    Returns:
        A dictionary ``{preset name: column mapping}``.
    """
    path = SessionManager.get_path(IMPORT_PRESETS_FILE)
    if path.exists():
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    for name, preset in DEFAULT_IMPORT_PRESETS.items():
                        if name not in data or name != CUSTOM_PRESET_NAME:
                            data[name] = preset
                    return data
        except Exception as err:
            _log_ignored(err)

    return dict(DEFAULT_IMPORT_PRESETS)


def save_import_presets(presets: dict):
    """Write the import presets in the session directory (failures are logged, never raised)."""
    path = SessionManager.get_path(IMPORT_PRESETS_FILE)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(presets, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)


def normalize_date_str(date_str: str, date_format: str = "JJ/MM/AAAA") -> str:
    """Convert a date written in a common bank format to ``AAAA-MM-JJ`` (returned unchanged when not recognised)."""
    value = str(date_str or "").strip()
    if not value:
        return ""
    if re.match(r"^\d{4}-\d{2}-\d{2}$", value):
        return value
    parts = re.split(r"[/.\\-]", value)
    if len(parts) == 3:
        first, second, third = parts[0].zfill(2), parts[1].zfill(2), parts[2]
        if len(third) == 4 and date_format in ["JJ/MM/AAAA", "JJ-MM-AAAA"]:
            return f"{third}-{second}-{first}"
        elif len(first) == 4:
            return f"{first}-{second}-{third.zfill(2)}"
    return value


def auto_detect_csv_config(filepath: str) -> dict:
    """Detect the CSV layout of a bank statement (see ``BankParserManager.auto_detect_config``)."""
    return BankParserManager.auto_detect_config(filepath)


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

    presets = load_import_presets()
    extracted_entries = []

    dlg = DialogManager.create_dialog(parent_widget, "Modèle et Importation d'Extrait Bancaire (CSV)")

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 18, 18, 18)
    main_lay.setSpacing(12)

    # 1. Header
    hdr = QLabel("<b>Modèle d'Importation et Correspondance des Colonnes (CSV)</b>")
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    sub = QLabel(
        "<i>Choisissez votre banque ou ajustez directement la correspondance des colonnes ci-dessous. L'aperçu du tableau se rafraîchit en temps réel.</i>"
    )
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

    lbl_preset = QLabel("Préréglage Banque :")
    combo_preset = QComboBox()
    combo_preset.addItems(list(presets.keys()))
    combo_preset.setMinimumHeight(34)

    lbl_enc = QLabel("Encodage Fichier :")
    combo_encoding = QComboBox()
    combo_encoding.addItems(["ISO-8859-1 / Latin-1 (Banques belges)", "UTF-8 / UTF-8-SIG", "Windows-1252 / CP1252"])
    combo_encoding.setMinimumHeight(34)

    lbl_path = QLabel("Fichier CSV :")
    txt_file_path = QLineEdit(file_to_import or "")
    txt_file_path.setReadOnly(True)
    txt_file_path.setMinimumHeight(34)
    txt_file_path.setPlaceholderText("Aucun fichier CSV sélectionné...")

    btn_browse_csv = create_button("Parcourir / Changer de fichier...", role="secondary", icon="open")
    btn_browse_csv.setMinimumHeight(34)

    f_file.addWidget(lbl_preset, 0, 0)
    f_file.addWidget(combo_preset, 0, 1)
    f_file.addWidget(lbl_enc, 0, 2)
    f_file.addWidget(combo_encoding, 0, 3)

    f_file.addWidget(lbl_path, 1, 0)
    f_file.addWidget(txt_file_path, 1, 1, 1, 2)
    f_file.addWidget(btn_browse_csv, 1, 3)

    main_lay.addWidget(card_file)

    # 3. CSV STRUCTURE AND COLUMN MAPPING GROUP (everything visible side by side)
    grp_cols = QGroupBox("Correspondance des Colonnes du Fichier (Mise à jour en direct)")
    lay_cols = QGridLayout(grp_cols)
    lay_cols.setContentsMargins(14, 12, 14, 12)
    lay_cols.setVerticalSpacing(10)
    lay_cols.setHorizontalSpacing(20)

    # Left column: general structure of the CSV
    combo_delim = QComboBox()
    combo_delim.addItems(["; (Point-virgule)", ", (Virgule)", "\\t (Tabulation)"])
    combo_delim.setMinimumHeight(32)

    spn_start = QSpinBox()
    spn_start.setRange(1, 50)
    spn_start.setValue(2)
    spn_start.setMinimumHeight(32)

    combo_fmt = QComboBox()
    combo_fmt.addItems(["JJ/MM/AAAA", "AAAA-MM-JJ", "JJ-MM-AAAA"])
    combo_fmt.setMinimumHeight(32)

    combo_mode = QComboBox()
    combo_mode.addItems(["Deux colonnes (Débit / Crédit)", "Colonne unique (Montant signé +/-)"])
    combo_mode.setMinimumHeight(32)

    lay_cols.addWidget(QLabel("Délimiteur CSV :"), 0, 0)
    lay_cols.addWidget(combo_delim, 0, 1)

    lay_cols.addWidget(QLabel("Ligne départ données :"), 1, 0)
    lay_cols.addWidget(spn_start, 1, 1)

    lay_cols.addWidget(QLabel("Format Date :"), 2, 0)
    lay_cols.addWidget(combo_fmt, 2, 1)

    lay_cols.addWidget(QLabel("Structure Montant :"), 3, 0)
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

    lay_cols.addWidget(QLabel("N° Colonne Date :"), 0, 2)
    lay_cols.addWidget(spn_date, 0, 3)

    lay_cols.addWidget(QLabel("N° Colonne Tiers / Nom :"), 1, 2)
    lay_cols.addWidget(spn_counterparty, 1, 3)

    lay_cols.addWidget(QLabel("N° Colonne Motif / Comm. :"), 2, 2)
    lay_cols.addWidget(spn_reason, 2, 3)

    lay_cols.addWidget(QLabel("N° Débit (€) :"), 3, 2)
    lay_cols.addWidget(spn_debit, 3, 3)

    lay_cols.addWidget(QLabel("N° Crédit (€) :"), 4, 2)
    lay_cols.addWidget(spn_credit, 4, 3)

    lay_cols.addWidget(QLabel("N° Montant Unique (€) :"), 5, 2)
    lay_cols.addWidget(spn_amount, 5, 3)

    lay_cols.addWidget(QLabel("N° Solde (€) [0 = Ignoré] :"), 6, 2)
    lay_cols.addWidget(spn_balance, 6, 3)

    main_lay.addWidget(grp_cols)

    # 4. LIVE PREVIEW PANEL
    lbl_prev_status = QLabel("<b>Aperçu dynamique du test d'importation :</b>")
    lbl_prev_status.setObjectName("viewTitle")
    main_lay.addWidget(lbl_prev_status)

    preview_table = MaterialTable(["Date", "Tiers / Nom", "Motif", "Recette (€)", "Dépense (€)", "Solde (€)"])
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
            preview_table.setItem(0, 1, QTableWidgetItem("Aucun fichier CSV sélectionné. Cliquez sur 'Parcourir / Changer de fichier'."))
            preview_table.setItem(0, 2, QTableWidgetItem("—"))
            preview_table.setItem(0, 3, QTableWidgetItem("0,00 €"))
            preview_table.setItem(0, 4, QTableWidgetItem("0,00 €"))
            preview_table.setItem(0, 5, QTableWidgetItem("0,00 €"))
            lbl_prev_status.setText("<i>Aucun fichier d'extrait chargé actuellement.</i>")
            return

        enc_idx = combo_encoding.currentIndex()
        enc_code = "latin1" if enc_idx == 0 else ("utf-8-sig" if enc_idx == 1 else "cp1252")

        delimiter = ";" if combo_delim.currentIndex() == 0 else ("," if combo_delim.currentIndex() == 1 else "\t")
        start_line = spn_start.value()
        fmt_date = combo_fmt.currentText()
        is_double = combo_mode.currentIndex() == 0

        cfg_mapping = {
            "preset": combo_preset.currentText(),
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
                    balance_item = TableManager.format_amount_item(entry.get("balance", 0))
                    rows.append([date_item, counterparty_item, reason_item, income_item, expense_item, balance_item])
                TableManager.populate_table(preview_table, rows)
                lbl_prev_status.setText(
                    f"<b>Aperçu dynamique : <font color='{ThemeManager.get_color_hex('success')}'>{len(extracted_entries)} opération(s) extraite(s)</font></b> de <code>{os.path.basename(file_path)}</code>"
                )
            else:
                TableManager.populate_table(preview_table, [], empty_message="Aucune ligne valide extraite. Vérifiez les numéros de colonnes.")
                lbl_prev_status.setText(f"<font color='{ThemeManager.get_color_hex('warning')}'>Aucune donnée extraite avec les colonnes actuelles.</font>")
        except Exception as err:
            lbl_prev_status.setText(f"<font color='{ThemeManager.get_color_hex('danger')}'>Erreur de lecture : {err}</font>")

    def load_preset_into_form(preset_name):
        cfg = presets.get(preset_name, DEFAULT_IMPORT_PRESETS.get(CUSTOM_PRESET_NAME))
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
        combo_fmt.setCurrentText(cfg.get("date_format", "JJ/MM/AAAA"))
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
    combo_preset.currentTextChanged.connect(load_preset_into_form)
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
        selected_path = ask_file_path(dlg, "Sélectionner un fichier CSV de test", "Fichiers CSV (*.csv *.txt)", mode="open")
        if selected_path and os.path.exists(selected_path):
            current_file[0] = selected_path
            txt_file_path.setText(selected_path)
            auto_cfg = auto_detect_csv_config(selected_path)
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

    def save_preset():
        preset_name = combo_preset.currentText().strip() or CUSTOM_PRESET_NAME
        delimiter = ";" if combo_delim.currentIndex() == 0 else ("," if combo_delim.currentIndex() == 1 else "\t")
        encoding = "ISO-8859-1" if combo_encoding.currentIndex() == 0 else ("UTF-8" if combo_encoding.currentIndex() == 1 else "CP1252")
        presets[preset_name] = {
            "delimiter": delimiter,
            "start_line": spn_start.value(),
            "date_format": combo_fmt.currentText(),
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
        save_import_presets(presets)
        show_message(dlg, "Modèle Enregistré", f"Configuration sauvegardée pour <b>'{preset_name}'</b>!", "success")

    # 5. FIXED FOOTER
    btn_save_preset = QPushButton("Enregistrer ce Modèle")
    btn_save_preset.setObjectName("secondaryBtn")
    icon_btn_save_preset = get_hd_action_icon("save")
    if icon_btn_save_preset:
        btn_save_preset.setIcon(icon_btn_save_preset)
    btn_save_preset.setMinimumHeight(36)
    btn_save_preset.clicked.connect(save_preset)

    btn_import_now = QPushButton("Valider et Importer les données")
    btn_import_now.setObjectName("primaryBtn")
    icon_btn_import_now = get_hd_action_icon("import")
    if icon_btn_import_now:
        btn_import_now.setIcon(icon_btn_import_now)
    btn_import_now.setMinimumHeight(36)

    def validate_and_import():
        if not extracted_entries:
            refresh_live_preview()
        if extracted_entries:
            save_preset()
            dlg.accept()
        else:
            show_message(dlg, "Importation", "Aucune donnée extraite. Veuillez vérifier le fichier et la configuration des colonnes.", "warning")

    btn_import_now.clicked.connect(validate_and_import)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.setMinimumHeight(36)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.setSpacing(10)
    b_lay.addWidget(btn_save_preset)
    b_lay.addWidget(btn_import_now)
    b_lay.addWidget(btn_cancel)
    main_lay.addLayout(b_lay)

    # Initialization
    if file_to_import and os.path.exists(file_to_import):
        current_file[0] = file_to_import
        txt_file_path.setText(file_to_import)
        fn_lower = os.path.basename(file_to_import).lower()
        if "beobank" in fn_lower and "Beobank CSV" in presets:
            combo_preset.setCurrentText("Beobank CSV")
        elif "fortis" in fn_lower or "bnp" in fn_lower:
            combo_preset.setCurrentText("BNP Paribas Fortis CSV")
        elif "belfius" in fn_lower:
            combo_preset.setCurrentText("Belfius CSV")
        elif "kbc" in fn_lower or "cbc" in fn_lower:
            combo_preset.setCurrentText("KBC / CBC CSV")
        elif "ing" in fn_lower:
            combo_preset.setCurrentText("ING Belgique CSV")
        elif "argenta" in fn_lower:
            combo_preset.setCurrentText("Argenta CSV")
        else:
            auto_cfg = auto_detect_csv_config(file_to_import)
            if auto_cfg and auto_cfg.get("preset") in presets:
                combo_preset.setCurrentText(auto_cfg.get("preset"))

    load_preset_into_form(combo_preset.currentText())

    return (extracted_entries if dlg.exec() == QDialog.Accepted else []), (dlg.result() == QDialog.Accepted)
