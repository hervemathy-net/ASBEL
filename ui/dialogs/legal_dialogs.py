"""
Legal dialogs — regulatory deadlines calendar and organization details editing.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import json

from core.managers.i18n import I18nManager
from core.managers.legal_calendar import DEFAULT_RECIPIENT, LegalCalendarManager
from core.managers.session import SessionManager
from core.models.deadline import DEADLINE_DONE, DEADLINE_EXEMPT, LegalDeadline
from core.utils.filenames import META_FILE
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_confirmation, ask_text, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.form import FormManager
from ui.managers.help import HelpManager
from ui.managers.table import TableManager
from ui.qt_compat import (
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


# Color of the status cell: green when done, orange when exempt, red otherwise (still to do).
_STATUS_COLORS = {DEADLINE_DONE: "success", DEADLINE_EXEMPT: "warning"}


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in legal_dialogs.py: {err}")


def _active_year() -> int:
    """Return the year of the active fiscal year, or the current year when none is open."""
    meta = read_session_json(META_FILE, {})
    try:
        return int(meta["year"])
    except (KeyError, TypeError, ValueError):
        return datetime.date.today().year


def is_deadline_overdue(item, active_year: int = 2026) -> bool:
    """
    Check whether a legal deadline is overdue.

    Args:
        item: a ``LegalDeadline`` or its dictionary form.
        active_year: year of the fiscal year in progress.

    Returns:
        True when the deadline has passed and is not marked as done.
    """
    deadline = LegalDeadline.from_dict(item) if isinstance(item, dict) else item
    return LegalCalendarManager.is_overdue(deadline, active_year)


def edit_organization_details(parent_widget):
    """
    Edit the official details of the organization (name, CBE number, IBAN, purpose).

    The values are saved in the ``meta.json`` of the active ``.asbel`` container.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    main_win = parent_widget.window()
    if not require_fiscal_year(parent_widget, I18nManager.tr("ld_action_org")):
        return

    meta_path = SessionManager.get_path("meta.json")
    meta_data = {}
    if meta_path.exists():
        try:
            with open(meta_path, encoding="utf-8") as f:
                meta_data = json.load(f)
        except Exception as err:
            _log_ignored(err)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("ld_org_dialog"))

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(0, 0, 0, 0)
    s_lay.setSpacing(14)

    hdr = QLabel(I18nManager.tr("ld_org_header"))
    hdr.setObjectName("viewTitle")
    s_lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("ld_org_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    s_lay.addWidget(sub)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)
    f_lay.setHorizontalSpacing(14)

    org_info = get_organization_metadata()
    txt_name = QLineEdit(org_info["name"])
    txt_name.setPlaceholderText(I18nManager.tr("ld_org_name_hint"))
    txt_cbe = QLineEdit(org_info["cbe_number"])
    txt_cbe.setPlaceholderText(I18nManager.tr("ld_org_cbe_hint"))
    txt_iban = QLineEdit(org_info["iban"])
    txt_iban.setPlaceholderText(I18nManager.tr("ld_org_iban_hint"))
    txt_description = QTextEdit()
    txt_description.setMaximumHeight(90)
    txt_description.setPlaceholderText(I18nManager.tr("ld_org_purpose_hint"))
    txt_description.setText(str(meta_data.get("description", "")))

    lbl_cbe_feedback = QLabel()
    lbl_cbe_feedback.setObjectName("subText")
    lbl_iban_feedback = QLabel()
    lbl_iban_feedback.setObjectName("subText")

    FormManager.validate_cbe_field(txt_cbe, lbl_cbe_feedback, required=False)
    FormManager.validate_iban_field(txt_iban, lbl_iban_feedback, required=False)

    f_lay.addRow(I18nManager.tr("ld_org_field_name"), txt_name)
    f_lay.addRow(I18nManager.tr("ld_org_field_cbe"), txt_cbe)
    f_lay.addRow("", lbl_cbe_feedback)
    f_lay.addRow(I18nManager.tr("ld_org_field_iban"), txt_iban)
    f_lay.addRow("", lbl_iban_feedback)
    f_lay.addRow(I18nManager.tr("ld_org_field_purpose"), txt_description)

    s_lay.addLayout(f_lay)
    s_lay.addStretch()

    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    def save_details():
        cbe_value = txt_cbe.text().strip()
        iban_value = txt_iban.text().strip()

        meta_data["org_name"] = txt_name.text().strip() or I18nManager.tr("org_default_name")
        meta_data["cbe_number"] = cbe_value
        meta_data["iban"] = iban_value
        meta_data["description"] = txt_description.toPlainText().strip()

        try:
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)

            if hasattr(main_win, "update_fiscal_year_display"):
                main_win.update_fiscal_year_display()
            if hasattr(main_win, "refresh_all_views"):
                main_win.refresh_all_views()

            show_message(dlg, I18nManager.tr("ld_org_saved_title"), I18nManager.tr("ld_org_saved"), "success")
            dlg.accept()
        except Exception as err:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("ld_org_save_failed").format(error=err), "error")

    btn_lay = QHBoxLayout()
    btn_help_ubo = HelpManager.create_help_button(dlg, "ubo", text=I18nManager.tr("ld_help_ubo"), tooltip=I18nManager.tr("ld_help_ubo_tooltip"))
    btn_lay.addWidget(btn_help_ubo)
    btn_lay.addStretch()
    btn_save = create_button(
        I18nManager.tr("save"),
        role="primary",
        icon="save",
        tooltip=I18nManager.tr("ld_org_save_tooltip"),
        on_click=save_details,
    )
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def show_deadlines_calendar(parent_widget):
    """
    Open the Belgian regulatory deadlines calendar (general assembly, registry, IPM, UBO, VAT).

    The data is handled by ``LegalCalendarManager``. A double click toggles the status of a deadline.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("ld_action_calendar")):
        return

    active_year = _active_year()
    deadlines = LegalCalendarManager.load_deadlines(active_year)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("ld_cal_dialog"))

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("ld_cal_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("ld_cal_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    tbl = MaterialTable(
        [
            I18nManager.tr("ld_col_due"),
            I18nManager.tr("ld_col_title"),
            I18nManager.tr("ld_col_recipient"),
            I18nManager.tr("ld_col_status"),
        ]
    )
    tbl.set_column_ratios((90, 340, 220, 160))
    lay.addWidget(tbl, 1)

    def refresh_table():
        nonlocal deadlines
        deadlines = LegalCalendarManager.load_deadlines(active_year)
        if deadlines:
            rows = []
            for item in deadlines:
                date_item = TableManager.format_cell_item(LegalCalendarManager.format_due_date(item) or "—", align="center")
                title_item = TableManager.format_cell_item(LegalCalendarManager.get_title_label(item) or "—")
                recipient_item = TableManager.format_cell_item(LegalCalendarManager.get_recipient_label(item) or "—")
                status_item = TableManager.format_status_item(
                    LegalCalendarManager.get_status_label(item) or "—",
                    status_type=_STATUS_COLORS.get(item.status, "danger"),
                    align="center",
                )
                rows.append([date_item, title_item, recipient_item, status_item])
            TableManager.populate_table(tbl, rows)
        else:
            TableManager.populate_table(tbl, [], empty_message=I18nManager.tr("ld_cal_empty"))

    refresh_table()

    def toggle_status(row, _col):
        if 0 <= row < len(deadlines):
            LegalCalendarManager.toggle_deadline_status(row, active_year)
            refresh_table()
            tbl.clear_cell_focus()

    tbl.cellDoubleClicked.connect(toggle_status)

    btn_lay = QHBoxLayout()
    btn_add = create_button(
        I18nManager.tr("ld_add_button"),
        role="primary",
        icon="add",
        tooltip=I18nManager.tr("ld_add_tooltip"),
    )

    def add_deadline():
        add_title = I18nManager.tr("ld_add_title")
        title, ok_title = ask_text(dlg, add_title, I18nManager.tr("ld_add_prompt_title"))
        if not ok_title or not title.strip():
            return
        due_text, ok_date = ask_text(dlg, add_title, I18nManager.tr("ld_add_prompt_date"))
        if not ok_date or not due_text.strip():
            return
        due_date = LegalCalendarManager.parse_due_date(due_text)
        if due_date is None:
            show_message(dlg, I18nManager.tr("ld_date_invalid_title"), I18nManager.tr("ld_date_invalid"), "warning")
            return
        recipient, ok_recipient = ask_text(dlg, add_title, I18nManager.tr("ld_add_prompt_recipient"))
        if not ok_recipient:
            recipient = DEFAULT_RECIPIENT

        LegalCalendarManager.add_deadline(title, due_date, recipient, active_year)
        refresh_table()

    btn_add.clicked.connect(add_deadline)
    btn_lay.addWidget(btn_add)

    def delete_deadline():
        row = tbl.currentRow()
        delete_title = I18nManager.tr("ld_delete_title")
        if not 0 <= row < len(deadlines):
            show_message(dlg, delete_title, I18nManager.tr("ld_select_to_delete"), "warning")
            return
        item = deadlines[row]
        if not LegalCalendarManager.is_custom(item):
            show_message(dlg, delete_title, I18nManager.tr("ld_delete_standard"), "warning")
            return
        message = I18nManager.tr("ld_delete_confirm").format(title=LegalCalendarManager.get_title_label(item))
        if ask_confirmation(dlg, delete_title, message):
            LegalCalendarManager.delete_deadline(row, active_year)
            refresh_table()
            tbl.clear_cell_focus()

    btn_delete = create_button(
        I18nManager.tr("delete"),
        role="danger",
        icon="delete",
        tooltip=I18nManager.tr("ld_delete_tooltip"),
        on_click=delete_deadline,
    )
    btn_lay.addWidget(btn_delete)

    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close")
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()


def show_overdue_reminder(parent_widget) -> bool:
    """
    Remind the user of the overdue legal deadlines of the active fiscal year.

    The dialog is displayed only when at least one deadline is overdue.

    Args:
        parent_widget: widget the dialog is attached to.

    Returns:
        True when the dialog was displayed, False otherwise.
    """
    if not SessionManager.get_session_dir().exists():
        return False

    active_year = _active_year()
    overdue = LegalCalendarManager.get_overdue_deadlines(active_year)

    if not overdue:
        return False

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("ld_overdue_dialog"))

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("ld_overdue_header").format(year=active_year))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("ld_overdue_subtitle").format(count=len(overdue)))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    tbl = MaterialTable(
        [
            I18nManager.tr("ld_col_due"),
            I18nManager.tr("ld_col_title"),
            I18nManager.tr("ld_col_recipient"),
            I18nManager.tr("ld_col_status_short"),
        ]
    )
    tbl.set_column_ratios((90, 340, 220, 110))
    lay.addWidget(tbl, 1)

    tbl.setRowCount(len(overdue))
    for row, item in enumerate(overdue):
        tbl.set_cell_item(row, 0, LegalCalendarManager.format_due_date(item) or "—")
        tbl.set_cell_item(row, 1, LegalCalendarManager.get_title_label(item) or "—")
        tbl.set_cell_item(row, 2, LegalCalendarManager.get_recipient_label(item) or "—")
        tbl.set_cell_item(row, 3, LegalCalendarManager.get_status_label(item) or "—")

    btn_lay = QHBoxLayout()
    btn_open_full = create_button(
        I18nManager.tr("ld_open_calendar"),
        role="primary",
        icon="view",
        tooltip=I18nManager.tr("ld_open_calendar_tooltip"),
    )

    def open_full_calendar():
        dlg.accept()
        show_deadlines_calendar(parent_widget)

    btn_open_full.clicked.connect(open_full_calendar)
    btn_lay.addWidget(btn_open_full)

    btn_close = create_button(
        I18nManager.tr("ld_ignore"),
        role="cancel",
        icon="close",
        tooltip=I18nManager.tr("ld_ignore_tooltip"),
    )
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()
    return True
