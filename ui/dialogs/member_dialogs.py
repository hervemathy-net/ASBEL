"""
Member dialogs — member register and dues dialogs.
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from decimal import ROUND_HALF_UP, Decimal

from core.managers.i18n import I18nManager
from core.managers.legal_calendar import LegalCalendarManager
from core.models.deadline import DEADLINE_TODO_PRIORITY, LegalDeadline
from core.models.member import (
    DUES_DUE,
    DUES_NOT_APPLICABLE,
    DUES_PAID,
    DUES_PENDING,
    ROLE_ASSOCIATE,
    ROLE_CHAIR,
    ROLE_DIRECTOR,
    ROLE_EFFECTIVE,
    ROLE_HONORARY,
    ROLE_SECRETARY,
    ROLE_TREASURER,
    Member,
)
from core.utils.validators import validate_national_number
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.form import FormManager
from ui.qt_compat import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon

# Stored role code -> translation key
MEMBER_ROLE_KEYS = {
    ROLE_EFFECTIVE: "mb_role_effective",
    ROLE_DIRECTOR: "mb_role_director",
    ROLE_CHAIR: "mb_role_chair",
    ROLE_TREASURER: "mb_role_treasurer",
    ROLE_SECRETARY: "mb_role_secretary",
    ROLE_ASSOCIATE: "mb_role_associate",
    ROLE_HONORARY: "mb_role_honorary",
}
MEMBER_ROLES = list(MEMBER_ROLE_KEYS)

# Stored dues status code -> translation key
DUES_STATUS_KEYS = {
    DUES_PAID: "mb_status_paid",
    DUES_PENDING: "mb_status_pending",
    DUES_DUE: "mb_status_due",
    DUES_NOT_APPLICABLE: "mb_status_none",
}


def get_role_label(role: str) -> str:
    """
    Return the translated label of a stored member role.

    Args:
        role: the role code as stored in the register (e.g. "effective").

    Returns:
        The label in the current language, or the role itself when unknown.
    """
    key = MEMBER_ROLE_KEYS.get(role)
    return I18nManager.tr(key) if key else str(role)


def get_dues_status_label(status: str) -> str:
    """
    Return the translated label of a stored dues status code.

    Args:
        status: the dues status code as stored in the register (e.g. "paid").

    Returns:
        The label in the current language, or the status itself when unknown.
    """
    key = DUES_STATUS_KEYS.get(status)
    return I18nManager.tr(key) if key else str(status)


def edit_member(parent_widget, members_data: list, item: dict | None = None, on_updated=None):
    """
    Add a member to the register, or edit an existing one.

    Args:
        parent_widget: widget the dialog is attached to.
        members_data: list of member dictionaries, modified in place.
        item: the member to edit, or None to add a new one.
        on_updated: callback called once the register has been modified.
    """
    is_edit = item is not None
    if not require_fiscal_year(parent_widget, I18nManager.tr("mb_register_title")):
        return

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("mb_form_dialog"))
    dlg.setWindowTitle(I18nManager.tr("mb_form_title_edit" if is_edit else "mb_form_title_new"))
    dlg.resize(520, 480)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("mb_form_header_edit" if is_edit else "mb_form_header_new"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    txt_name = QLineEdit(str(item.get("name", "")) if is_edit else "")
    txt_name.setPlaceholderText(I18nManager.tr("mb_form_name_hint"))

    txt_nn = QLineEdit(str(item.get("national_number", "")) if is_edit else "")
    txt_nn.setPlaceholderText(I18nManager.tr("mb_form_nn_hint"))

    combo_role = QComboBox()
    for role in MEMBER_ROLES:
        combo_role.addItem(get_role_label(role), role)
    if is_edit:
        role_index = combo_role.findData(item.get("member_type"))
        if role_index >= 0:
            combo_role.setCurrentIndex(role_index)

    txt_email = QLineEdit(str(item.get("email", "")) if is_edit else "")
    txt_email.setPlaceholderText(I18nManager.tr("mb_form_email_hint"))

    txt_phone = QLineEdit(str(item.get("phone", "")) if is_edit else "")
    txt_phone.setPlaceholderText(I18nManager.tr("mb_form_phone_hint"))

    txt_address = QLineEdit(str(item.get("address", "")) if is_edit else "")
    txt_address.setPlaceholderText(I18nManager.tr("mb_form_address_hint"))

    today_text = datetime.date.today().strftime("%Y-%m-%d")
    txt_admission_date = QLineEdit(str(item.get("admission_date", today_text)) if is_edit else today_text)

    spn_dues = QDoubleSpinBox()
    spn_dues.setRange(0.0, 5000.0)
    spn_dues.setValue(float(item.get("dues_amount", 25.0)) if is_edit else 25.0)
    spn_dues.setSuffix("€")

    combo_dues_status = QComboBox()
    for status, status_key in DUES_STATUS_KEYS.items():
        combo_dues_status.addItem(I18nManager.tr(status_key), status)
    if is_edit and item.get("dues_status"):
        status_index = combo_dues_status.findData(item.get("dues_status"))
        if status_index >= 0:
            combo_dues_status.setCurrentIndex(status_index)

    lbl_email_feedback = QLabel()
    lbl_email_feedback.setObjectName("subText")
    lbl_date_feedback = QLabel()
    lbl_date_feedback.setObjectName("subText")

    FormManager.validate_email_field(txt_email, lbl_email_feedback, required=False)
    FormManager.validate_date_field(txt_admission_date, lbl_date_feedback, required=False)

    f_lay.addRow(I18nManager.tr("mb_form_name"), txt_name)
    f_lay.addRow(I18nManager.tr("mb_form_national_number"), txt_nn)
    f_lay.addRow(I18nManager.tr("mb_form_role"), combo_role)
    f_lay.addRow(I18nManager.tr("mb_form_email"), txt_email)
    f_lay.addRow("", lbl_email_feedback)
    f_lay.addRow(I18nManager.tr("mb_form_phone"), txt_phone)
    f_lay.addRow(I18nManager.tr("mb_form_address"), txt_address)
    f_lay.addRow(I18nManager.tr("mb_form_admission"), txt_admission_date)
    f_lay.addRow("", lbl_date_feedback)
    f_lay.addRow(I18nManager.tr("mb_form_dues_amount"), spn_dues)
    f_lay.addRow(I18nManager.tr("mb_form_dues_status"), combo_dues_status)

    lay.addLayout(f_lay)

    def save_member():
        name = txt_name.text().strip()
        if not name:
            show_message(dlg, I18nManager.tr("mb_form_required_title"), I18nManager.tr("mb_form_name_required"), "error")
            return

        national_num = txt_nn.text().strip()
        if national_num and not validate_national_number(national_num):
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("mb_form_nn_invalid"), "error")
            return

        member = Member(
            name=name,
            member_type=combo_role.currentData(),
            email=txt_email.text().strip(),
            phone=txt_phone.text().strip(),
            address=txt_address.text().strip(),
            admission_date=txt_admission_date.text().strip(),
            national_number=national_num,
            dues_amount=Decimal(str(spn_dues.value())).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            dues_status=combo_dues_status.currentData(),
        )
        member_data = member.to_dict()

        if is_edit and item in members_data:
            index = members_data.index(item)
            members_data[index] = member_data
        else:
            members_data.append(member_data)

        if on_updated:
            on_updated()
        show_message(dlg, I18nManager.tr("mb_form_saved_title"), I18nManager.tr("mb_form_saved").format(name=name), "success")
        dlg.accept()

    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", tooltip=I18nManager.tr("mb_form_save_tooltip"), on_click=save_member)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


def delete_member(parent_widget, members_data: list, item: dict, on_updated=None):
    """
    Delete a member from the register, then offer to add the legal formalities to the deadlines.

    The formalities concerned are the Moniteur belge publication and the UBO register update.

    Args:
        parent_widget: widget the dialogs are attached to.
        members_data: list of member dictionaries, modified in place.
        item: the member to delete.
        on_updated: callback called once the register has been modified.
    """
    if item not in members_data:
        return

    member_name = item.get("name") or I18nManager.tr("mb_unnamed")
    member_role = item.get("member_type", "")
    members_data.remove(item)
    if on_updated:
        on_updated()
    show_message(parent_widget, I18nManager.tr("jr_delete_title"), I18nManager.tr("mb_deleted").format(name=member_name), "success")
    offer_departure_deadline(parent_widget, member_name, member_role)


def offer_departure_deadline(parent_widget, member_name, member_role):
    """
    Offer to add the formalities caused by a member's departure to the legal deadlines.

    Args:
        parent_widget: widget the dialogs are attached to.
        member_name: name of the member who left.
        member_role: role of the member who left, as stored in the register.
    """
    answer = QMessageBox.question(
        parent_widget,
        I18nManager.tr("mb_leave_title"),
        I18nManager.tr("mb_leave_text").format(name=member_name, role=get_role_label(member_role)),
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.Yes,
    )
    if answer == QMessageBox.Yes:
        # The title contains the member name: it is written in the active language, the other fields are codes
        deadlines = LegalCalendarManager.load_deadlines()

        due_date = datetime.date.today() + datetime.timedelta(days=30)

        deadlines.append(
            LegalDeadline(
                due_date=due_date.strftime("%m-%d"),
                title=I18nManager.tr("mb_leave_deadline_title").format(name=member_name),
                recipient="gazette_ubo",
                status=DEADLINE_TODO_PRIORITY,
            )
        )

        if LegalCalendarManager.save_deadlines(deadlines):
            show_message(
                parent_widget,
                I18nManager.tr("mb_leave_added_title"),
                I18nManager.tr("mb_leave_added").format(name=member_name),
                "success",
            )
        else:
            show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("mb_leave_failed"), "error")
