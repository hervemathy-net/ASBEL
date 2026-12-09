from core.managers.i18n import I18nManager
from ui.managers import ThemeManager
from ui.managers import DialogManager
from ui.managers import TableManager
from ui.managers import create_button
"""
Éditeur de Modèles d'Importation Bancaire (CSV Column Mapping Editor) — ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, csv, re
from pathlib import Path
from ui.qt_compat import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QGridLayout, QLabel, QLineEdit, QGroupBox,
    QComboBox, QSpinBox, QPushButton, QTableWidgetItem, QWidget, QScrollArea, QFrame, Qt
)
from core.storage.session import SessionManager
from core.managers.bank_parser import BankParserManager
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from ui.dialogs.messages import afficher_message_asbel, demander_fichier_asbel

DEFAULT_IMPORT_MODELS = {
    "Beobank CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "double",
        "col_date": 1,
        "col_debit": 3,
        "col_credit": 4,
        "col_tiers": 5,
        "col_solde": 6,
        "col_motif": 7,
        "col_amount": 0
    },
    "Belfius CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 2,
        "col_tiers": 5,
        "col_amount": 11,
        "col_motif": 15,
        "col_debit": 0,
        "col_credit": 0,
        "col_solde": 0
    },
    "BNP Paribas Fortis CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 2,
        "col_amount": 4,
        "col_tiers": 9,
        "col_motif": 10,
        "col_debit": 0,
        "col_credit": 0,
        "col_solde": 0
    },
    "KBC / CBC CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "double",
        "col_date": 6,
        "col_solde": 10,
        "col_credit": 11,
        "col_debit": 12,
        "col_tiers": 15,
        "col_motif": 18,
        "col_amount": 0
    },
    "ING Belgique CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 5,
        "col_amount": 7,
        "col_tiers": 9,
        "col_motif": 11,
        "col_debit": 0,
        "col_credit": 0,
        "col_solde": 0
    },
    "Argenta CSV": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "ISO-8859-1",
        "amount_mode": "single",
        "col_date": 2,
        "col_amount": 6,
        "col_tiers": 10,
        "col_motif": 11,
        "col_debit": 0,
        "col_credit": 0,
        "col_solde": 0
    },
    "Modèle Personnalisé": {
        "delimiter": ";",
        "start_line": 2,
        "date_format": "JJ/MM/AAAA",
        "encoding": "UTF-8",
        "amount_mode": "single",
        "col_date": 1,
        "col_tiers": 2,
        "col_motif": 3,
        "col_amount": 4,
        "col_debit": 0,
        "col_credit": 0,
        "col_solde": 0
    }
}

def charger_modeles_importation() ->dict:
    p = SessionManager.get_path("import_models.json")
    if p.exists():
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    for k, v in DEFAULT_IMPORT_MODELS.items():
                        if k not in data or k in ["Beobank CSV", "Belfius CSV", "BNP Paribas Fortis CSV", "ING Belgique CSV", "KBC / CBC CSV", "Argenta CSV"]:
                            data[k] = v
                    return data
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans import_model_dialog.py: {err}")

            except Exception:

                pass
    return dict(DEFAULT_IMPORT_MODELS)

def sauvegarder_modeles_importation(models_dict: dict):
    p = SessionManager.get_path("import_models.json")
    try:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(models_dict, f, indent=2, ensure_ascii=False)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans import_model_dialog.py: {err}")

        except Exception:

            pass

def normaliser_date_str(d_str: str, fmt: str = "JJ/MM/AAAA") ->str:
    d = str(d_str or "").strip()
    if not d:
        return ""
    if re.match(r'^\d{4}-\d{2}-\d{2}$', d):
        return d
    parts = re.split(r'[/.\\-]', d)
    if len(parts) == 3:
        p0, p1, p2 = parts[0].zfill(2), parts[1].zfill(2), parts[2]
        if len(p2) == 4 and fmt in ["JJ/MM/AAAA", "JJ-MM-AAAA"]:
            return f"{p2}-{p1}-{p0}"
        elif len(p0) == 4:
            return f"{p0}-{p1}-{p2.zfill(2)}"
    return d

def auto_detect_csv_config(filepath: str) -> dict:
    return BankParserManager.auto_detect_config(filepath)


def editer_modele_importation_dialog(parent_widget, file_to_import=None) ->tuple[list[dict], bool]:
    """
    Assistant et éditeur de modèle d'importation CSV bancaire.
    Interface 100% intégrée sur une seule fenêtre avec aperçu dynamique instantané.
    Toutes les options de colonnes sont directement visibles et ajustables en direct.
    """
    from ui.components.material_table import MaterialTable

    models = charger_modeles_importation()
    extracted_ops = []

    dlg = DialogManager.create_dialog(parent_widget, "Modèle et Importation d'Extrait Bancaire (CSV)")

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 18, 18, 18)
    main_lay.setSpacing(12)

    # 1. En-tête
    hdr = QLabel("<b>️ Modèle d'Importation et Correspondance des Colonnes (CSV)</b>")
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    sub = QLabel("<i>Choisissez votre banque ou ajustez directement la correspondance des colonnes ci-dessous. L'aperçu du tableau se rafraîchit en temps réel.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_lay.addWidget(sub)

    # 2. CARTE BANQUE ET FICHIER (Formulaire clair et aéré sur 2 lignes)
    card_file = QFrame()
    card_file.setProperty("class", "card-frame")
    f_file = QGridLayout(card_file)
    f_file.setContentsMargins(14, 12, 14, 12)
    f_file.setVerticalSpacing(10)
    f_file.setHorizontalSpacing(14)

    lbl_preset = QLabel("Préréglage Banque :")
    combo_preset = QComboBox()
    combo_preset.addItems(list(models.keys()))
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

    # 3. GROUPE CONFIGURATION DE STRUCTURE ET MAPPING DES COLONNES (Visibilité directe côte-à-côte)
    grp_cols = QGroupBox("️ Correspondance des Colonnes du Fichier (Mise à jour en direct)")
    lay_cols = QGridLayout(grp_cols)
    lay_cols.setContentsMargins(14, 12, 14, 12)
    lay_cols.setVerticalSpacing(10)
    lay_cols.setHorizontalSpacing(20)

    # Colonne Gauche : Structure générale du CSV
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

    # Colonne Droite : Numéros des colonnes dans le CSV (1-indexed)
    spn_date = QSpinBox()
    spn_date.setRange(1, 40)
    spn_date.setValue(1)
    spn_date.setMinimumHeight(32)

    spn_tiers = QSpinBox()
    spn_tiers.setRange(1, 40)
    spn_tiers.setValue(2)
    spn_tiers.setMinimumHeight(32)

    spn_motif = QSpinBox()
    spn_motif.setRange(1, 40)
    spn_motif.setValue(3)
    spn_motif.setMinimumHeight(32)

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

    spn_solde = QSpinBox()
    spn_solde.setRange(0, 40)
    spn_solde.setValue(0)
    spn_solde.setMinimumHeight(32)

    lay_cols.addWidget(QLabel("N° Colonne Date :"), 0, 2)
    lay_cols.addWidget(spn_date, 0, 3)

    lay_cols.addWidget(QLabel("N° Colonne Tiers / Nom :"), 1, 2)
    lay_cols.addWidget(spn_tiers, 1, 3)

    lay_cols.addWidget(QLabel("N° Colonne Motif / Comm. :"), 2, 2)
    lay_cols.addWidget(spn_motif, 2, 3)

    lay_cols.addWidget(QLabel("N° Débit (€) :"), 3, 2)
    lay_cols.addWidget(spn_debit, 3, 3)

    lay_cols.addWidget(QLabel("N° Crédit (€) :"), 4, 2)
    lay_cols.addWidget(spn_credit, 4, 3)

    lay_cols.addWidget(QLabel("N° Montant Unique (€) :"), 5, 2)
    lay_cols.addWidget(spn_amount, 5, 3)

    lay_cols.addWidget(QLabel("N° Solde (€) [0 = Ignoré] :"), 6, 2)
    lay_cols.addWidget(spn_solde, 6, 3)

    main_lay.addWidget(grp_cols)

    # 4. PANNEAU APERÇU DYNAMIQUE
    lbl_prev_status = QLabel("<b>Aperçu dynamique du test d'importation :</b>")
    lbl_prev_status.setObjectName("viewTitle")
    main_lay.addWidget(lbl_prev_status)

    tbl_prev = MaterialTable(["Date", "Tiers / Nom", "Motif", "Recette (€)", "Dépense (€)", "Solde (€)"])
    tbl_w = tbl_prev.get_widget(dlg)
    tbl_w.setMinimumHeight(180)
    main_lay.addWidget(tbl_w, 1)

    cur_file = [file_to_import]

    def on_mode_changed():
        is_double = (combo_mode.currentIndex() == 0)
        spn_debit.setEnabled(is_double)
        spn_credit.setEnabled(is_double)
        spn_amount.setEnabled(not is_double)
        rafraichir_apercu_en_direct()

    def rafraichir_apercu_en_direct():
        """Ajuste et rafraîchit dynamiquement l'aperçu du fichier CSV en temps réel."""
        f_path = cur_file[0]
        extracted_ops.clear()

        if not f_path or not os.path.exists(f_path):
            tbl_prev.setRowCount(1)
            tbl_prev.setItem(0, 0, QTableWidgetItem("—"))
            tbl_prev.setItem(0, 1, QTableWidgetItem("Aucun fichier CSV sélectionné. Cliquez sur 'Parcourir / Changer de fichier'."))
            tbl_prev.setItem(0, 2, QTableWidgetItem("—"))
            tbl_prev.setItem(0, 3, QTableWidgetItem("0,00 €"))
            tbl_prev.setItem(0, 4, QTableWidgetItem("0,00 €"))
            tbl_prev.setItem(0, 5, QTableWidgetItem("0,00 €"))
            lbl_prev_status.setText("<i>Aucun fichier d'extrait chargé actuellement.</i>")
            return

        enc_idx = combo_encoding.currentIndex()
        enc_code = "latin1" if enc_idx == 0 else ("utf-8-sig" if enc_idx == 1 else "cp1252")

        d_str = ";" if combo_delim.currentIndex() == 0 else ("," if combo_delim.currentIndex() == 1 else "	")
        start_line = spn_start.value()
        fmt_date = combo_fmt.currentText()
        is_double = (combo_mode.currentIndex() == 0)

        cfg_mapping = {
            "preset": combo_preset.currentText(),
            "delimiter": d_str,
            "start_line": start_line,
            "date_format": fmt_date,
            "encoding": enc_code,
            "amount_mode": "double" if is_double else "single",
            "col_date": spn_date.value(),
            "col_tiers": spn_tiers.value(),
            "col_motif": spn_motif.value(),
            "col_debit": spn_debit.value(),
            "col_credit": spn_credit.value(),
            "col_amount": spn_amount.value(),
            "col_solde": spn_solde.value() if spn_solde.value() > 0 else 0
        }

        try:
            ecritures = BankParserManager.parse_file(f_path, cfg_mapping)
            for e in ecritures:
                extracted_ops.append(e.to_dict())

            if extracted_ops:
                rows = []
                for op in extracted_ops:
                    dt_item = TableManager.format_cell_item(op.get("date"), align="center")
                    t_item = TableManager.format_cell_item(op.get("tiers"))
                    m_item = TableManager.format_cell_item(op.get("motif"))
                    rec_item = TableManager.format_amount_item(op.get("recette", 0))
                    dep_item = TableManager.format_amount_item(op.get("depense", 0))
                    sol_item = TableManager.format_amount_item(op.get("solde", 0))
                    rows.append([dt_item, t_item, m_item, rec_item, dep_item, sol_item])
                TableManager.populate_table(tbl_prev, rows)
                lbl_prev_status.setText(f"<b>Aperçu dynamique : <font color='{ThemeManager.get_color_hex('success')}'>{len(extracted_ops)} opération(s) extraite(s)</font></b> de <code>{os.path.basename(f_path)}</code>")
            else:
                TableManager.populate_table(tbl_prev, [], empty_message="Aucune ligne valide extraite. Vérifiez les numéros de colonnes.")
                lbl_prev_status.setText(f"⚠️ <font color='{ThemeManager.get_color_hex('warning')}'>Aucune donnée extraite avec les colonnes actuelles.</font>")
        except Exception as err:
            lbl_prev_status.setText(f"<font color='{ThemeManager.get_color_hex('danger')}'>Erreur de lecture : {err}</font>")

    def charger_preset_UI(preset_name):
        cfg = models.get(preset_name, DEFAULT_IMPORT_MODELS.get("Modèle Personnalisé"))
        if not cfg:
            return
        
        d_val = cfg.get("delimiter", ";")
        combo_delim.blockSignals(True)
        combo_delim.setCurrentIndex(0 if d_val == ";"else (1 if d_val == ","else 2))
        combo_delim.blockSignals(False)

        spn_start.blockSignals(True)
        spn_start.setValue(cfg.get("start_line", 2))
        spn_start.blockSignals(False)

        combo_fmt.blockSignals(True)
        combo_fmt.setCurrentText(cfg.get("date_format", "JJ/MM/AAAA"))
        combo_fmt.blockSignals(False)

        enc_cfg = cfg.get("encoding", "ISO-8859-1")
        combo_encoding.blockSignals(True)
        if "ISO"in enc_cfg or "latin"in enc_cfg.lower():
            combo_encoding.setCurrentIndex(0)
        elif "UTF"in enc_cfg:
            combo_encoding.setCurrentIndex(1)
        else:
            combo_encoding.setCurrentIndex(2)
        combo_encoding.blockSignals(False)

        is_double = cfg.get("amount_mode") == "double"
        combo_mode.blockSignals(True)
        combo_mode.setCurrentIndex(0 if is_double else 1)
        combo_mode.blockSignals(False)

        for spn, key in [
            (spn_date, "col_date"), (spn_tiers, "col_tiers"), (spn_motif, "col_motif"),
            (spn_debit, "col_debit"), (spn_credit, "col_credit"),
            (spn_amount, "col_amount"), (spn_solde, "col_solde")
        ]:
            spn.blockSignals(True)
            spn.setValue(cfg.get(key, 0))
            spn.blockSignals(False)

        on_mode_changed()

    # Connexions directes en temps réel
    combo_preset.currentTextChanged.connect(charger_preset_UI)
    combo_encoding.currentIndexChanged.connect(lambda _: rafraichir_apercu_en_direct())
    combo_delim.currentIndexChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_start.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_date.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_tiers.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_motif.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    combo_mode.currentIndexChanged.connect(lambda _: on_mode_changed())
    spn_debit.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_credit.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_amount.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    spn_solde.valueChanged.connect(lambda _: rafraichir_apercu_en_direct())
    combo_fmt.currentIndexChanged.connect(lambda _: rafraichir_apercu_en_direct())

    def parcourir_fichier():
        sel = demander_fichier_asbel(dlg, "Sélectionner un fichier CSV de test", "Fichiers CSV (*.csv *.txt)", mode="open")
        if sel and os.path.exists(sel):
            cur_file[0] = sel
            txt_file_path.setText(sel)
            auto_cfg = auto_detect_csv_config(sel)
            if auto_cfg:
                d_val = auto_cfg.get("delimiter", ";")
                combo_delim.setCurrentIndex(0 if d_val == ";"else (1 if d_val == ","else 2))
                spn_start.setValue(auto_cfg.get("start_line", 2))
                spn_date.setValue(auto_cfg.get("col_date", 1))
                spn_tiers.setValue(auto_cfg.get("col_tiers", 2))
                spn_motif.setValue(auto_cfg.get("col_motif", 3))
                combo_mode.setCurrentIndex(0 if auto_cfg.get("amount_mode") == "double"else 1)
                spn_debit.setValue(auto_cfg.get("col_debit", 3))
                spn_credit.setValue(auto_cfg.get("col_credit", 4))
                spn_amount.setValue(auto_cfg.get("col_amount", 5))
                spn_solde.setValue(auto_cfg.get("col_solde", 6))
            on_mode_changed()

    btn_browse_csv.clicked.connect(parcourir_fichier)

    def enregistrer_modele():
        m_name = combo_preset.currentText().strip() or "Modèle Personnalisé"
        d_val = ";"if combo_delim.currentIndex() == 0 else (","if combo_delim.currentIndex() == 1 else "\t")
        enc_sel = "ISO-8859-1"if combo_encoding.currentIndex() == 0 else ("UTF-8"if combo_encoding.currentIndex() == 1 else "CP1252")
        models[m_name] = {
            "delimiter": d_val,
            "start_line": spn_start.value(),
            "date_format": combo_fmt.currentText(),
            "encoding": enc_sel,
            "amount_mode": "double"if combo_mode.currentIndex() == 0 else "single",
            "col_date": spn_date.value(),
            "col_tiers": spn_tiers.value(),
            "col_motif": spn_motif.value(),
            "col_debit": spn_debit.value(),
            "col_credit": spn_credit.value(),
            "col_amount": spn_amount.value(),
            "col_solde": spn_solde.value()
        }
        sauvegarder_modeles_importation(models)
        afficher_message_asbel(dlg, "Modèle Enregistré", f"Configuration sauvegardée pour <b>'{m_name}'</b>!", "success")

    # 5. PIED DE PAGE FIXE
    btn_save_mod = QPushButton("Enregistrer ce Modèle")
    btn_save_mod.setObjectName("secondaryBtn")
    icon_btn_save_mod = get_hd_action_icon("save")
    if icon_btn_save_mod: btn_save_mod.setIcon(icon_btn_save_mod)
    btn_save_mod.setMinimumHeight(36)
    btn_save_mod.clicked.connect(enregistrer_modele)

    btn_import_now = QPushButton("Valider et Importer les données")
    btn_import_now.setObjectName("primaryBtn")
    icon_btn_import_now = get_hd_action_icon("import")
    if icon_btn_import_now: btn_import_now.setIcon(icon_btn_import_now)
    btn_import_now.setMinimumHeight(36)

    def valider_et_importer():
        if not extracted_ops:
            rafraichir_apercu_en_direct()
        if extracted_ops:
            enregistrer_modele()
            dlg.accept()
        else:
            afficher_message_asbel(dlg, "Importation", "️ Aucune donnée extraite. Veuillez vérifier le fichier et la configuration des colonnes.", "warning")

    btn_import_now.clicked.connect(valider_et_importer)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel: btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.setMinimumHeight(36)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.setSpacing(10)
    b_lay.addWidget(btn_save_mod)
    b_lay.addWidget(btn_import_now)
    b_lay.addWidget(btn_cancel)
    main_lay.addLayout(b_lay)

    # Initialisation
    if file_to_import and os.path.exists(file_to_import):
        cur_file[0] = file_to_import
        txt_file_path.setText(file_to_import)
        fn_lower = os.path.basename(file_to_import).lower()
        if "beobank"in fn_lower and "Beobank CSV"in models:
            combo_preset.setCurrentText("Beobank CSV")
        elif "fortis"in fn_lower or "bnp"in fn_lower:
            combo_preset.setCurrentText("BNP Paribas Fortis CSV")
        elif "belfius"in fn_lower:
            combo_preset.setCurrentText("Belfius CSV")
        elif "kbc"in fn_lower or "cbc"in fn_lower:
            combo_preset.setCurrentText("KBC / CBC CSV")
        elif "ing"in fn_lower:
            combo_preset.setCurrentText("ING Belgique CSV")
        elif "argenta"in fn_lower:
            combo_preset.setCurrentText("Argenta CSV")
        else:
            auto_cfg = auto_detect_csv_config(file_to_import)
            if auto_cfg and auto_cfg.get("preset") in models:
                combo_preset.setCurrentText(auto_cfg.get("preset"))

    charger_preset_UI(combo_preset.currentText())

    return (extracted_ops if dlg.exec() == QDialog.Accepted else []), (dlg.result() == QDialog.Accepted)

editer_configuration_avancee_dialog = editer_modele_importation_dialog
