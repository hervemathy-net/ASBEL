"""
Fiscal year wizard — Step-by-step creation / resumption of a fiscal year (.asbel container)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json
import os
import shutil
import tempfile
import zipfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from core.managers.container import AsbelContainerManager
from core.managers.fiscal_year import FiscalYearManager
from core.managers.i18n import I18nManager
from core.managers.legal_calendar import LegalCalendarManager
from core.managers.session import SessionManager
from core.utils.filenames import (
    DEADLINES_FILE,
    DOCUMENTS_DIR,
    GOVERNANCE_FILE,
    IMPORT_MODELS_FILE,
    JOURNAL_FILE,
    MEMBERS_FILE,
    META_FILE,
    REASONS_CATEGORIES_FILE,
    SATELLITES_FILE,
)
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers import DialogManager, create_button
from ui.qt_compat import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import get_hd_action_icon

_NO_FISCAL_YEAR = "Aucun exercice actuellement ouvert"


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in fiscal_year_wizard.py: {err}")


def _copy_if_exists(src: Path, dst: Path) -> bool:
    """Copy a file when it exists. Return True when the copy succeeded."""
    try:
        if Path(src).exists():
            shutil.copy(src, dst)
            return True
    except Exception as err:
        _log_ignored(err)
    return False


def _read_json(path: Path, default):
    """Read a JSON file; return ``default`` when it is missing or unreadable."""
    try:
        if Path(path).exists():
            with open(path, encoding="utf-8") as f:
                return json.load(f)
    except Exception as err:
        _log_ignored(err)
    return default


def _to_money(value) -> Decimal:
    """Convert a value to ``Decimal`` quantized to 2 decimals (0.00 when empty)."""
    return Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def require_fiscal_year(widget, action_title: str = "cette action", allow_frozen: bool = False) -> bool:
    """
    Check that a fiscal year (.asbel) is open and, unless allowed, that it is not frozen.

    When no fiscal year is open, a dialog offers to open an existing one or to create a new one.
    When the fiscal year is frozen, an explanatory message is shown.

    Args:
        widget: Any widget; its window must expose ``active_asbel_file`` and ``fiscal_year_frozen``.
        action_title: Name of the blocked action, used in the messages.
        allow_frozen: True for the read-only actions that remain possible on a frozen fiscal year.

    Returns:
        True when the action can go on, False when it is blocked.
    """
    main_win = widget.window()
    has_fiscal_year = getattr(main_win, "active_asbel_file", None) is not None
    if not has_fiscal_year:
        dlg = DialogManager.create_dialog(widget, "Exercice Comptable Requis")

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        hdr = QLabel("<b>Aucun exercice comptable ouvert</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        msg = QLabel(
            f"L'action <b>'{action_title}'</b> nécessite un exercice comptable actif (.asbel).<br><br>"
            f"Voulez-vous ouvrir un exercice existant ou en créer un nouveau ?"
        )
        msg.setWordWrap(True)
        lay.addWidget(msg)

        choice = [None]

        # The callbacks must exist BEFORE the buttons using them are created.
        def on_open():
            choice[0] = "open"
            dlg.accept()

        def on_new():
            choice[0] = "new"
            dlg.accept()

        btn_lay = QHBoxLayout()
        btn_open = create_button(f"{I18nManager.tr('open')} (.asbel)", role="primary", icon="open", on_click=on_open)
        btn_new = create_button(f"{I18nManager.tr('new')} (.asbel)", role="primary", icon="new", on_click=on_new)
        btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

        btn_lay.addWidget(btn_open)
        btn_lay.addWidget(btn_new)
        btn_lay.addWidget(btn_cancel)
        lay.addLayout(btn_lay)

        dlg.exec()

        if choice[0] == "open":
            if hasattr(main_win, "open_fiscal_year"):
                main_win.open_fiscal_year()
        elif choice[0] == "new":
            new_fiscal_year_wizard(widget)
        return False

    # Frozen state check
    is_frozen = getattr(main_win, "fiscal_year_frozen", False)
    if is_frozen and not allow_frozen:
        show_message(
            widget,
            "Exercice Gelé",
            f"<b>L'exercice comptable est actuellement GELÉ (lecture seule).</b><br><br>"
            f"L'action <b>'{action_title}'</b> est bloquée pour préserver l'intégrité de cet exercice clôturé.<br><br>"
            f"Pour effectuer cette modification, veuillez d'abord dégeler l'exercice via le bouton <b>'Gelé / Dégelé'</b> dans la barre supérieure.",
            "warning",
        )
        return False

    return True


def new_fiscal_year_wizard(parent_widget):
    """
    Step-by-step wizard creating a new fiscal year container (.asbel).

    The user picks the year, then either starts from scratch (with the opening balances at 1 January)
    or resumes a previous fiscal year: identity, treasury carry-over, members, governance, import
    models, reasons and the annex documents ticked one by one.

    Args:
        parent_widget: Parent widget; its window receives the new fiscal year (``active_asbel_file``,
            ``active_year``) and is refreshed.
    """
    main_win = parent_widget.window()
    active_asbel = getattr(main_win, "active_asbel_file", None)
    current_year = getattr(main_win, "active_year", 2026)
    default_new_year = int(current_year or 2026) + 1

    dlg = DialogManager.create_dialog(parent_widget, "Assistant de Création d'un Nouvel Exercice")

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(16, 16, 16, 16)
    main_lay.setSpacing(10)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(0, 0, 0, 0)
    s_lay.setSpacing(14)

    hdr = QLabel("<b>Assistant de Création d'un Nouvel Exercice (.asbel)</b>")
    hdr.setObjectName("viewTitle")
    s_lay.addWidget(hdr)

    sub = QLabel(
        "<i>Préparez l'exercice comptable de la nouvelle année. Vous pouvez reporter les données et choisir individuellement les fichiers annexes à importer.</i>"
    )
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    s_lay.addWidget(sub)

    # 1. Year of the fiscal year
    grp_year = QGroupBox("1. Année du nouvel exercice")
    y_lay = QFormLayout(grp_year)
    spin_year = QSpinBox()
    spin_year.setRange(2000, 2099)
    spin_year.setValue(default_new_year)
    spin_year.setMinimumHeight(34)
    y_lay.addRow("Année de l'exercice comptable :", spin_year)
    s_lay.addWidget(grp_year)

    # 2. Starting mode
    grp_mode = QGroupBox("2. Mode de démarrage de l'exercice")
    m_lay = QVBoxLayout(grp_mode)
    m_lay.setSpacing(8)

    rad_import = QRadioButton("Reporter et reprendre les données d'un exercice précédent (Recommandé)")
    rad_import.setChecked(True)
    rad_blank = QRadioButton("Démarrer un exercice totalement vierge (Nouvelle ASBL)")

    m_lay.addWidget(rad_import)
    m_lay.addWidget(rad_blank)
    s_lay.addWidget(grp_mode)

    # Blank fiscal year: opening balances at 1 January
    grp_blank_balances = QGroupBox("Déclaration des soldes initiaux au 01/01")
    f_blank = QFormLayout(grp_blank_balances)
    spin_initial_bank = QDoubleSpinBox()
    spin_initial_bank.setRange(0.0, 9999999.0)
    spin_initial_bank.setDecimals(2)
    spin_initial_bank.setSuffix("€")
    spin_initial_bank.setMinimumHeight(34)

    spin_initial_cash = QDoubleSpinBox()
    spin_initial_cash.setRange(0.0, 9999999.0)
    spin_initial_cash.setDecimals(2)
    spin_initial_cash.setSuffix("€")
    spin_initial_cash.setMinimumHeight(34)

    f_blank.addRow("Solde initial Banque au 01/01 (€) :", spin_initial_bank)
    f_blank.addRow("Solde initial Caisse espèces au 01/01 (€) :", spin_initial_cash)
    grp_blank_balances.setVisible(False)
    s_lay.addWidget(grp_blank_balances)

    # 3. Items and metadata to carry over
    grp_opts = QGroupBox("3. Éléments et métadonnées à reporter")
    opts_lay = QVBoxLayout(grp_opts)
    opts_lay.setSpacing(10)

    chk_meta = QCheckBox("Coordonnées de l'ASBL et Métadonnées (Nom, BCE, IBAN)")
    chk_meta.setChecked(True)

    chk_balance = QCheckBox("Report à Nouveau du solde de trésorerie (Banque et Caisse) au 01/01")
    chk_balance.setChecked(True)

    chk_members = QCheckBox("Registre des Membres et Cotisations")
    chk_members.setChecked(True)

    chk_governance = QCheckBox("Modèles et PV de Gouvernance")
    chk_governance.setChecked(True)

    chk_reasons = QCheckBox("Modèle de Motifs et Sous-catégories d'opérations")
    chk_reasons.setChecked(True)

    chk_models = QCheckBox("Modèles d'importation bancaire personnalisés (CSV)")
    chk_models.setChecked(True)

    for chk in [chk_meta, chk_balance, chk_members, chk_governance, chk_reasons, chk_models]:
        opts_lay.addWidget(chk)

    s_lay.addWidget(grp_opts)

    # 4. Annex files and documents to import
    grp_annexes = QGroupBox("4. Sélection des fichiers annexes et pièces à importer")
    annexes_lay = QVBoxLayout(grp_annexes)
    annexes_lay.setSpacing(10)

    # Source container row
    src_lay = QHBoxLayout()
    src_lay.setSpacing(8)
    lbl_source = QLabel("Exercice source :")

    txt_source_file = QLineEdit()
    txt_source_file.setReadOnly(True)
    txt_source_file.setMinimumHeight(36)
    if active_asbel and os.path.exists(active_asbel):
        txt_source_file.setText(str(active_asbel))
    else:
        txt_source_file.setText(_NO_FISCAL_YEAR)

    btn_browse_source = create_button("Parcourir...", role="primary", icon="open", tooltip="Sélectionner un autre conteneur .asbel comme source")
    btn_browse_source.setMinimumWidth(135)
    btn_browse_source.setMinimumHeight(36)
    if hasattr(QSizePolicy, "Fixed"):
        btn_browse_source.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    src_lay.addWidget(lbl_source)
    src_lay.addWidget(txt_source_file, 1)
    src_lay.addWidget(btn_browse_source)
    annexes_lay.addLayout(src_lay)

    lbl_annexes_info = QLabel("<b>Fichiers annexes et documents joints détectés (hors pièces justificatives) :</b>")
    annexes_lay.addWidget(lbl_annexes_info)

    # Select all / none buttons
    btn_select_lay = QHBoxLayout()
    btn_select_all = QPushButton("Tout sélectionner")
    btn_select_all.setObjectName("secondaryBtn")
    icon_select_all = get_hd_action_icon("check")
    if icon_select_all:
        btn_select_all.setIcon(icon_select_all)
    btn_select_none = QPushButton("Tout désélectionner")
    btn_select_none.setObjectName("secondaryBtn")
    icon_select_none = get_hd_action_icon("cancel")
    if icon_select_none:
        btn_select_none.setIcon(icon_select_none)

    btn_select_lay.addWidget(btn_select_all)
    btn_select_lay.addWidget(btn_select_none)
    btn_select_lay.addStretch()
    annexes_lay.addLayout(btn_select_lay)

    # List of the annex files
    list_annexes = QListWidget()
    list_annexes.setMaximumHeight(170)

    def add_disabled_info(text: str):
        item = QListWidgetItem(text)
        if hasattr(Qt, "ItemIsEnabled"):
            item.setFlags(item.flags() & ~Qt.ItemIsEnabled)
        list_annexes.addItem(item)

    def detect_and_list_annexes(source_path: str):
        list_annexes.clear()
        if not source_path or source_path == _NO_FISCAL_YEAR or not os.path.exists(source_path):
            add_disabled_info("Aucun exercice source sélectionné")
            return

        tmp_source = tempfile.mkdtemp(prefix="asbel_detect_")
        try:
            with zipfile.ZipFile(source_path, "r") as zip_file:
                zip_file.extractall(tmp_source)

            doc_dir = Path(tmp_source) / DOCUMENTS_DIR
            found_any = False
            if doc_dir.exists():
                for doc_file in doc_dir.glob("*"):
                    if doc_file.is_file() and not doc_file.name.startswith("pj_"):
                        item = QListWidgetItem(doc_file.name)
                        if hasattr(Qt, "ItemIsUserCheckable"):
                            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                            item.setCheckState(Qt.Checked)
                        list_annexes.addItem(item)
                        found_any = True

            if not found_any:
                add_disabled_info("Aucune pièce ou document annexe trouvé dans l'exercice source")
        except Exception as err:
            _log_ignored(err)
            add_disabled_info("Impossible de lire les fichiers de cet exercice source")
        finally:
            shutil.rmtree(tmp_source, ignore_errors=True)

    detect_and_list_annexes(txt_source_file.text())

    def browse_source():
        selected = ask_file_path(dlg, "Sélectionner un exercice source (.asbel)", "Conteneurs d'exercice ASB€L (*.asbel *.zip)", mode="open")
        if selected and os.path.exists(selected):
            txt_source_file.setText(selected)
            detect_and_list_annexes(selected)

    btn_browse_source.clicked.connect(browse_source)

    def checkable_items():
        for i in range(list_annexes.count()):
            item = list_annexes.item(i)
            if hasattr(Qt, "ItemIsUserCheckable") and (item.flags() & Qt.ItemIsUserCheckable):
                yield item

    def select_all_annexes():
        for item in checkable_items():
            item.setCheckState(Qt.Checked)

    def deselect_all_annexes():
        for item in checkable_items():
            item.setCheckState(Qt.Unchecked)

    btn_select_all.clicked.connect(select_all_annexes)
    btn_select_none.clicked.connect(deselect_all_annexes)

    annexes_lay.addWidget(list_annexes)
    s_lay.addWidget(grp_annexes)

    def toggle_mode():
        is_import = rad_import.isChecked()
        grp_opts.setVisible(is_import)
        grp_annexes.setVisible(is_import)
        grp_blank_balances.setVisible(not is_import)

    rad_import.toggled.connect(toggle_mode)
    rad_blank.toggled.connect(toggle_mode)

    scroll.setWidget(scroll_content)
    main_lay.addWidget(scroll, 1)

    def carry_over_from_source(source_dir: Path, target_dir: Path, meta_data: dict, checked_annexes: list):
        """Carry the data of the source fiscal year (already extracted in ``source_dir``) over to the new one."""
        source_meta = _read_json(source_dir / META_FILE, {})

        if chk_meta.isChecked():
            for key in ("org_name", "cbe_number", "iban", "description"):
                meta_data[key] = source_meta.get(key, meta_data[key])

        if chk_members.isChecked():
            _copy_if_exists(source_dir / MEMBERS_FILE, target_dir / MEMBERS_FILE)

        if chk_governance.isChecked():
            _copy_if_exists(source_dir / GOVERNANCE_FILE, target_dir / GOVERNANCE_FILE)

        # Models: the source has priority, the active fiscal year is the fallback
        if chk_models.isChecked() and not _copy_if_exists(source_dir / IMPORT_MODELS_FILE, target_dir / IMPORT_MODELS_FILE):
            _copy_if_exists(SessionManager.get_path(IMPORT_MODELS_FILE), target_dir / IMPORT_MODELS_FILE)

        if chk_reasons.isChecked() and not _copy_if_exists(source_dir / REASONS_CATEGORIES_FILE, target_dir / REASONS_CATEGORIES_FILE):
            _copy_if_exists(SessionManager.get_path(REASONS_CATEGORIES_FILE), target_dir / REASONS_CATEGORIES_FILE)

        _copy_if_exists(source_dir / SATELLITES_FILE, target_dir / SATELLITES_FILE)

        if chk_balance.isChecked():
            journal = _read_json(source_dir / JOURNAL_FILE, [])
            try:
                totals = FiscalYearManager.calculate_totals_and_carryover(
                    journal, _to_money(source_meta.get("initial_bank_balance")), _to_money(source_meta.get("initial_cash_balance"))
                )
                meta_data["initial_bank_balance"] = float(totals["final_bank"])
                meta_data["initial_cash_balance"] = float(totals["final_cash"])
            except Exception as err:
                _log_ignored(err)

        # Selective copy of the ticked annex documents
        doc_source_dir = source_dir / DOCUMENTS_DIR
        doc_target_dir = target_dir / DOCUMENTS_DIR
        doc_target_dir.mkdir(parents=True, exist_ok=True)
        if doc_source_dir.exists():
            for doc_file in doc_source_dir.glob("*"):
                if doc_file.is_file() and doc_file.name in checked_annexes:
                    _copy_if_exists(doc_file, doc_target_dir / doc_file.name)

    def validate_and_create():
        new_year = spin_year.value()
        is_import = rad_import.isChecked()
        source_file = txt_source_file.text().strip()

        if is_import and (not source_file or source_file == _NO_FISCAL_YEAR or not os.path.exists(source_file)):
            show_message(dlg, "Fichier Source Requis", "Veuillez sélectionner un exercice source (.asbel) pour le report de données.", "warning")
            return

        destination = ask_file_path(
            dlg, f"Enregistrer le nouvel exercice {new_year}", "Conteneurs d'exercice ASB€L (*.asbel)", mode="save", default_name=f"exercice_{new_year}.asbel"
        )
        if not destination:
            return

        if not destination.lower().endswith((".asbel", ".zip")):
            destination += ".asbel"

        tmp_dir = tempfile.mkdtemp(prefix=f"asbel_new_{new_year}_")
        tmp_path = Path(tmp_dir)

        checked_annexes = [item.text() for item in checkable_items() if item.checkState() == Qt.Checked]

        meta_data = {
            "year": new_year,
            "org_name": "Votre Nano-ASBL",
            "cbe_number": "0000.000.000",
            "iban": "BE00 0000 0000 0000",
            "description": f"Exercice comptable {new_year}",
            "initial_bank_balance": 0.0,
            "initial_cash_balance": 0.0,
        }

        if not is_import:
            meta_data["initial_bank_balance"] = spin_initial_bank.value()
            meta_data["initial_cash_balance"] = spin_initial_cash.value()
            if chk_models.isChecked():
                _copy_if_exists(SessionManager.get_path(IMPORT_MODELS_FILE), tmp_path / IMPORT_MODELS_FILE)
            if chk_reasons.isChecked():
                _copy_if_exists(SessionManager.get_path(REASONS_CATEGORIES_FILE), tmp_path / REASONS_CATEGORIES_FILE)
        elif source_file and os.path.exists(source_file):
            source_tmp = tempfile.mkdtemp(prefix="asbel_src_import_")
            try:
                with zipfile.ZipFile(source_file, "r") as zip_source:
                    zip_source.extractall(source_tmp)
                carry_over_from_source(Path(source_tmp), tmp_path, meta_data, checked_annexes)
            finally:
                shutil.rmtree(source_tmp, ignore_errors=True)

        with open(tmp_path / META_FILE, "w", encoding="utf-8") as f:
            json.dump(meta_data, f, indent=2, ensure_ascii=False)

        default_deadlines = [deadline.to_dict() for deadline in LegalCalendarManager.get_default_deadlines(new_year)]
        with open(tmp_path / DEADLINES_FILE, "w", encoding="utf-8") as f:
            json.dump(default_deadlines, f, indent=2, ensure_ascii=False)

        (tmp_path / DOCUMENTS_DIR).mkdir(parents=True, exist_ok=True)

        AsbelContainerManager.pack_asbel(destination, tmp_dir, year=new_year)
        SessionManager.set_session_dir(tmp_dir)

        if hasattr(main_win, "active_asbel_file"):
            main_win.active_asbel_file = destination
        if hasattr(main_win, "active_year"):
            main_win.active_year = new_year

        if hasattr(main_win, "update_fiscal_year_display"):
            main_win.update_fiscal_year_display()
        if hasattr(main_win, "refresh_all_views"):
            main_win.refresh_all_views()

        show_message(
            parent_widget,
            "Nouvel Exercice Créé",
            f"<b>Nouvel exercice {new_year} créé et chargé avec succès !</b><br><br>"
            f"<b>Fichier conteneur :</b> {os.path.basename(destination)}<br>"
            f"{len(checked_annexes)} fichier(s) annexe(s) et pièce(s) sélectionné(s) ont été importé(s).",
            "success",
        )
        dlg.accept()

    btn_lay = QHBoxLayout()
    btn_create = QPushButton("CRÉER L'EXERCICE (.asbel)")
    btn_create.setObjectName("primaryBtn")
    icon_create = get_hd_action_icon("save")
    if icon_create:
        btn_create.setIcon(icon_create)
    btn_create.clicked.connect(validate_and_create)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_cancel = get_hd_action_icon("close")
    if icon_cancel:
        btn_cancel.setIcon(icon_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay.addWidget(btn_create, 2)
    btn_lay.addWidget(btn_cancel, 1)

    main_lay.addLayout(btn_lay)
    dlg.exec()
