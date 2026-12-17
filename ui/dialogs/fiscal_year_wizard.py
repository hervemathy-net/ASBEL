"""
Fiscal year wizard — Step-by-step creation / resumption of a fiscal year (.asbel container)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import json
import os
import shutil
import tempfile
from pathlib import Path

from core.managers.container import AsbelContainerManager
from core.managers.fiscal_year import FiscalYearManager
from core.managers.i18n import I18nManager
from core.managers.legal_calendar import LegalCalendarManager
from core.managers.session import SessionManager
from core.utils.encryption import is_encrypted_file
from core.utils.filenames import (
    DEADLINES_FILE,
    DOCUMENTS_DIR,
    FIXED_ASSETS_FILE,
    GOVERNANCE_FILE,
    IMPORT_PRESETS_FILE,
    JOURNAL_FILE,
    MEMBERS_FILE,
    META_FILE,
    REASONS_CATEGORIES_FILE,
)
from core.utils.money import to_money
from core.utils.session_files import read_json_file
from core.utils.supporting_docs import is_managed_name
from ui.dialogs.messages import ask_file_path, show_message
from ui.dialogs.password_dialogs import ask_password
from ui.dialogs.reasons_dialog import load_user_presets
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.qt_compat import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.background import run_in_background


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


def _find_main_window(widget):
    """
    Return the main window owning the fiscal year, even when ``widget`` is a nested dialog.

    A dialog is a top-level window, so ``widget.window()`` returns the dialog itself. The chain of
    parents is therefore followed until a window exposing ``container_path`` is found.

    Args:
        widget: Any widget (view, dialog or child widget).

    Returns:
        The window exposing ``container_path``, or ``widget.window()`` when none is found.
    """
    window = widget.window()
    current = window
    while current is not None:
        if hasattr(current, "container_path"):
            return current
        current = current.parentWidget() if hasattr(current, "parentWidget") else None
    return window


def require_fiscal_year(widget, action_title: str | None = None, allow_frozen: bool = False) -> bool:
    """
    Check that a fiscal year (.asbel) is open and, unless allowed, that it is not frozen.

    When no fiscal year is open, a dialog offers to open an existing one or to create a new one.
    When the fiscal year is frozen, an explanatory message is shown.

    Args:
        widget: Any widget; its window must expose ``container_path`` and ``fiscal_year_frozen``.
        action_title: Name of the blocked action, used in the messages (generic label when omitted).
        allow_frozen: True for the read-only actions that remain possible on a frozen fiscal year.

    Returns:
        True when the action can go on, False when it is blocked.
    """
    main_win = _find_main_window(widget)
    action_title = action_title or I18nManager.tr("fw_default_action")
    has_fiscal_year = getattr(main_win, "container_path", None) is not None
    if not has_fiscal_year:
        dlg = DialogManager.create_dialog(widget, I18nManager.tr("fw_required_dialog"))

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        hdr = QLabel(I18nManager.tr("fw_required_header"))
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        msg = QLabel(I18nManager.tr("fw_required_text").format(action=action_title))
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
            I18nManager.tr("frozen_exercise"),
            I18nManager.tr("fw_frozen_text").format(action=action_title),
            "warning",
        )
        return False

    return True


def new_fiscal_year_wizard(parent_widget):
    """
    Step-by-step wizard creating a new fiscal year container (.asbel).

    The user picks the year, then either starts from scratch (with the opening balances at 1 January)
    or resumes a previous fiscal year: identity, treasury carry-over, members, governance, import
    presets, reasons and the annex documents ticked one by one.

    Args:
        parent_widget: Parent widget; its window receives the new fiscal year (``container_path``,
            ``active_year``) and is refreshed.
    """
    main_win = _find_main_window(parent_widget)
    container_path = getattr(main_win, "container_path", None)
    current_year = getattr(main_win, "active_year", None)
    default_new_year = int(current_year) + 1 if current_year else datetime.date.today().year

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("fw_wizard_dialog"))

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(16, 16, 16, 16)
    main_lay.setSpacing(10)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(0, 0, 0, 0)
    s_lay.setSpacing(14)

    hdr = QLabel(I18nManager.tr("fw_wizard_header"))
    hdr.setObjectName("viewTitle")
    s_lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("fw_wizard_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    s_lay.addWidget(sub)

    # 1. Year of the fiscal year
    grp_year = QGroupBox(I18nManager.tr("fw_group_year"))
    y_lay = QFormLayout(grp_year)
    spin_year = QSpinBox()
    spin_year.setRange(2000, 2099)
    spin_year.setValue(default_new_year)
    spin_year.setMinimumHeight(34)
    y_lay.addRow(I18nManager.tr("fw_field_year"), spin_year)
    s_lay.addWidget(grp_year)

    # 2. Starting mode
    grp_mode = QGroupBox(I18nManager.tr("fw_group_mode"))
    m_lay = QVBoxLayout(grp_mode)
    m_lay.setSpacing(8)

    rad_import = QRadioButton(I18nManager.tr("fw_mode_import"))
    rad_import.setChecked(True)
    rad_blank = QRadioButton(I18nManager.tr("fw_mode_blank"))

    m_lay.addWidget(rad_import)
    m_lay.addWidget(rad_blank)
    s_lay.addWidget(grp_mode)

    # Blank fiscal year: opening balances at 1 January
    grp_blank_balances = QGroupBox(I18nManager.tr("fw_group_balances"))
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

    f_blank.addRow(I18nManager.tr("fw_field_bank"), spin_initial_bank)
    f_blank.addRow(I18nManager.tr("fw_field_cash"), spin_initial_cash)
    grp_blank_balances.setVisible(False)
    s_lay.addWidget(grp_blank_balances)

    # Reasons and sub-categories: previous fiscal year, default list or one of the user presets
    grp_reasons = QGroupBox(I18nManager.tr("fw_group_reasons"))
    r_lay = QFormLayout(grp_reasons)
    combo_reasons = QComboBox()
    combo_reasons.setMinimumHeight(34)
    reasons_choices = [("source", ""), ("default", "")]
    combo_reasons.addItem(I18nManager.tr("fw_reasons_source"))
    combo_reasons.addItem(I18nManager.tr("fw_reasons_default"))
    for preset_name in load_user_presets():
        reasons_choices.append(("preset", preset_name))
        combo_reasons.addItem(I18nManager.tr("fw_reasons_preset").format(name=preset_name))
    r_lay.addRow(I18nManager.tr("fw_field_reasons"), combo_reasons)
    s_lay.addWidget(grp_reasons)

    # 3. Items and metadata to carry over
    grp_opts = QGroupBox(I18nManager.tr("fw_group_items"))
    opts_lay = QVBoxLayout(grp_opts)
    opts_lay.setSpacing(10)

    chk_meta = QCheckBox(I18nManager.tr("fw_check_meta"))
    chk_meta.setChecked(True)

    chk_balance = QCheckBox(I18nManager.tr("fw_check_balance"))
    chk_balance.setChecked(True)

    chk_members = QCheckBox(I18nManager.tr("fw_check_members"))
    chk_members.setChecked(True)

    chk_governance = QCheckBox(I18nManager.tr("fw_check_governance"))
    chk_governance.setChecked(True)

    chk_presets = QCheckBox(I18nManager.tr("fw_check_presets"))
    chk_presets.setChecked(True)

    chk_fixed_assets = QCheckBox(I18nManager.tr("fw_check_fixed_assets"))
    chk_fixed_assets.setChecked(True)

    for chk in [chk_meta, chk_balance, chk_members, chk_governance, chk_presets, chk_fixed_assets]:
        opts_lay.addWidget(chk)

    s_lay.addWidget(grp_opts)

    # 4. Annex files and documents to import
    grp_annexes = QGroupBox(I18nManager.tr("fw_group_annexes"))
    annexes_lay = QVBoxLayout(grp_annexes)
    annexes_lay.setSpacing(10)

    # Source container row
    src_lay = QHBoxLayout()
    src_lay.setSpacing(8)
    lbl_source = QLabel(I18nManager.tr("fw_source_label"))

    txt_source_file = QLineEdit()
    txt_source_file.setReadOnly(True)
    txt_source_file.setMinimumHeight(36)
    if container_path and os.path.exists(container_path):
        txt_source_file.setText(str(container_path))
    else:
        txt_source_file.setText(I18nManager.tr("fw_no_year"))

    btn_browse_source = create_button(I18nManager.tr("ip_browse"), role="primary", icon="open", tooltip=I18nManager.tr("fw_browse_tooltip"))
    btn_browse_source.setMinimumWidth(135)
    btn_browse_source.setMinimumHeight(36)
    if hasattr(QSizePolicy, "Fixed"):
        btn_browse_source.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    src_lay.addWidget(lbl_source)
    src_lay.addWidget(txt_source_file, 1)
    src_lay.addWidget(btn_browse_source)
    annexes_lay.addLayout(src_lay)

    lbl_annexes_info = QLabel(I18nManager.tr("fw_annexes_info"))
    annexes_lay.addWidget(lbl_annexes_info)

    # Select all / none buttons
    btn_select_lay = QHBoxLayout()
    btn_select_all = create_button(I18nManager.tr("fw_select_all"), role="secondary", icon="check")
    btn_select_none = create_button(I18nManager.tr("fw_select_none"), role="secondary", icon="cancel")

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

    # Passwords of the encrypted source containers (those already known by the main window are reused)
    source_passwords: dict[str, str] = dict(getattr(main_win, "container_passwords", {}))

    def unpack_source(source_path: str, target_dir: str) -> dict:
        """
        Unpack the source container, asking for its password when it is encrypted.

        Args:
            source_path: Path of the source container.
            target_dir: Directory to extract into.

        Returns:
            The result of ``AsbelContainerManager.unpack_asbel`` (``success`` is False when cancelled).
        """
        password = source_passwords.get(source_path)
        if is_encrypted_file(source_path) and not password:
            password = ask_password(
                dlg,
                I18nManager.tr("pw_open_title"),
                I18nManager.tr("pw_open_prompt").format(name=os.path.basename(source_path)),
            )
            if not password:
                return {"success": False, "error": "Password entry cancelled."}
        result = AsbelContainerManager.unpack_asbel(source_path, target_dir, password=password)
        if result.get("success") and password:
            source_passwords[source_path] = password
        elif result.get("wrong_password"):
            source_passwords.pop(source_path, None)
        return result

    def detect_and_list_annexes(source_path: str):
        list_annexes.clear()
        if not source_path or not os.path.exists(source_path):
            add_disabled_info(I18nManager.tr("fw_no_source"))
            return

        tmp_source = tempfile.mkdtemp(prefix="asbel_detect_")
        try:
            result = unpack_source(source_path, tmp_source)
            if not result.get("success"):
                add_disabled_info(I18nManager.tr("pw_wrong" if result.get("wrong_password") else "fw_source_unreadable"))
                return

            doc_dir = Path(tmp_source) / DOCUMENTS_DIR
            found_any = False
            if doc_dir.exists():
                for doc_file in doc_dir.glob("*"):
                    if doc_file.is_file() and not is_managed_name(doc_file.name):
                        item = QListWidgetItem(doc_file.name)
                        if hasattr(Qt, "ItemIsUserCheckable"):
                            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                            item.setCheckState(Qt.Checked)
                        list_annexes.addItem(item)
                        found_any = True

            if not found_any:
                add_disabled_info(I18nManager.tr("fw_no_annexes"))
        except Exception as err:
            _log_ignored(err)
            add_disabled_info(I18nManager.tr("fw_source_unreadable"))
        finally:
            shutil.rmtree(tmp_source, ignore_errors=True)

    detect_and_list_annexes(txt_source_file.text())

    def browse_source():
        selected = ask_file_path(dlg, I18nManager.tr("fw_pick_source"), I18nManager.tr("da_container_filter"), mode="open")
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

    def write_reasons(target_dir: Path, source_dir: Path | None):
        """
        Write the reasons file of the new fiscal year according to the choice of the user.

        Args:
            target_dir: Directory of the new fiscal year.
            source_dir: Extracted source fiscal year, or None when starting from scratch.
        """
        kind, name = reasons_choices[combo_reasons.currentIndex()]
        target = target_dir / REASONS_CATEGORIES_FILE
        if kind == "preset":
            reasons = load_user_presets().get(name)
            if reasons is not None:
                with open(target, "w", encoding="utf-8") as f:
                    json.dump(reasons, f, indent=2, ensure_ascii=False)
        elif kind == "source" and not (source_dir and _copy_if_exists(source_dir / REASONS_CATEGORIES_FILE, target)):
            _copy_if_exists(SessionManager.get_path(REASONS_CATEGORIES_FILE), target)
        # "default": no file, the default reasons are built in the active language when needed

    def carry_over_from_source(source_dir: Path, target_dir: Path, meta_data: dict, checked_annexes: list):
        """Carry the data of the source fiscal year (already extracted in ``source_dir``) over to the new one."""
        source_meta = read_json_file(source_dir / META_FILE, {})

        if chk_meta.isChecked():
            for key in ("org_name", "cbe_number", "iban", "description"):
                meta_data[key] = source_meta.get(key, meta_data[key])

        if chk_members.isChecked():
            _copy_if_exists(source_dir / MEMBERS_FILE, target_dir / MEMBERS_FILE)

        if chk_governance.isChecked():
            _copy_if_exists(source_dir / GOVERNANCE_FILE, target_dir / GOVERNANCE_FILE)

        # The register keeps the acquisition dates: the residual values of the new year are computed from it
        if chk_fixed_assets.isChecked():
            _copy_if_exists(source_dir / FIXED_ASSETS_FILE, target_dir / FIXED_ASSETS_FILE)

        # Import presets: the source has priority, the active fiscal year is the fallback
        if chk_presets.isChecked() and not _copy_if_exists(source_dir / IMPORT_PRESETS_FILE, target_dir / IMPORT_PRESETS_FILE):
            _copy_if_exists(SessionManager.get_path(IMPORT_PRESETS_FILE), target_dir / IMPORT_PRESETS_FILE)

        write_reasons(target_dir, source_dir)

        if chk_balance.isChecked():
            journal = read_json_file(source_dir / JOURNAL_FILE, [])
            try:
                totals = FiscalYearManager.calculate_totals_and_carryover(
                    journal, to_money(source_meta.get("initial_bank_balance")), to_money(source_meta.get("initial_cash_balance"))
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

        if is_import and (not source_file or not os.path.exists(source_file)):
            show_message(dlg, I18nManager.tr("fw_source_required_title"), I18nManager.tr("fw_source_required"), "warning")
            return

        destination = ask_file_path(
            dlg,
            I18nManager.tr("fw_save_dialog").format(year=new_year),
            I18nManager.tr("fw_container_filter"),
            mode="save",
            default_name=I18nManager.tr("fw_default_filename").format(year=new_year),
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
            "org_name": I18nManager.tr("org_default_name"),
            "cbe_number": "0000.000.000",
            "iban": "BE00 0000 0000 0000",
            "description": I18nManager.tr("fw_default_description").format(year=new_year),
            "initial_bank_balance": 0.0,
            "initial_cash_balance": 0.0,
        }

        if not is_import:
            meta_data["initial_bank_balance"] = spin_initial_bank.value()
            meta_data["initial_cash_balance"] = spin_initial_cash.value()
            if chk_presets.isChecked():
                _copy_if_exists(SessionManager.get_path(IMPORT_PRESETS_FILE), tmp_path / IMPORT_PRESETS_FILE)
            write_reasons(tmp_path, None)
        elif source_file and os.path.exists(source_file):
            source_tmp = tempfile.mkdtemp(prefix="asbel_src_import_")
            try:
                result = unpack_source(source_file, source_tmp)
                if not result.get("success"):
                    shutil.rmtree(tmp_dir, ignore_errors=True)
                    message_key = "pw_wrong" if result.get("wrong_password") else "fw_source_unreadable"
                    show_message(dlg, I18nManager.tr("error"), I18nManager.tr(message_key), "error")
                    return
                carry_over_from_source(Path(source_tmp), tmp_path, meta_data, checked_annexes)
            finally:
                shutil.rmtree(source_tmp, ignore_errors=True)

        with open(tmp_path / META_FILE, "w", encoding="utf-8") as f:
            json.dump(meta_data, f, indent=2, ensure_ascii=False)

        default_deadlines = [deadline.to_dict() for deadline in LegalCalendarManager.get_default_deadlines(new_year)]
        with open(tmp_path / DEADLINES_FILE, "w", encoding="utf-8") as f:
            json.dump(default_deadlines, f, indent=2, ensure_ascii=False)

        (tmp_path / DOCUMENTS_DIR).mkdir(parents=True, exist_ok=True)

        # The container is zipped in a worker thread so that the interface stays responsive
        btn_create.setEnabled(False)
        btn_cancel.setEnabled(False)
        run_in_background(
            lambda: AsbelContainerManager.pack_asbel(destination, tmp_dir, year=new_year),
            lambda _result: finish_creation(destination, tmp_dir, new_year, checked_annexes),
            lambda err: fail_creation(tmp_dir, err),
        )

    def finish_creation(destination: str, tmp_dir: str, new_year: int, checked_annexes: list):
        """Make the new container the active fiscal year and close the wizard."""
        SessionManager.set_session_dir(tmp_dir)

        if hasattr(main_win, "container_path"):
            main_win.container_path = destination
        if hasattr(main_win, "active_year"):
            main_win.active_year = new_year

        if hasattr(main_win, "update_fiscal_year_display"):
            main_win.update_fiscal_year_display()
        if hasattr(main_win, "refresh_all_views"):
            main_win.refresh_all_views()

        show_message(
            parent_widget,
            I18nManager.tr("fw_created_title"),
            I18nManager.tr("fw_created").format(year=new_year, file=os.path.basename(destination), count=len(checked_annexes)),
            "success",
        )
        dlg.accept()

    def fail_creation(tmp_dir: str, err: Exception):
        """Discard the temporary directory, re-enable the wizard and report the failure."""
        shutil.rmtree(tmp_dir, ignore_errors=True)
        btn_create.setEnabled(True)
        btn_cancel.setEnabled(True)
        show_message(dlg, I18nManager.tr("error"), I18nManager.tr("fw_create_failed").format(error=err), "error")

    btn_lay = QHBoxLayout()
    btn_create = create_button(
        I18nManager.tr("fw_create"),
        role="primary",
        icon="save",
        tooltip=I18nManager.tr("fw_create_tooltip"),
        on_click=validate_and_create,
    )
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_create, 2)
    btn_lay.addWidget(btn_cancel, 1)

    main_lay.addLayout(btn_lay)
    dlg.exec()
