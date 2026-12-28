"""
Counter dialogs — Dialogs of the cash counter (configuration, sales, closing, export and merge)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import html
from decimal import Decimal
from pathlib import Path

from core.managers.counter import CounterManager
from core.managers.i18n import I18nManager
from core.managers.nomad import NomadManager
from core.managers.pdf_report import PdfReportManager
from core.managers.session import SessionManager
from core.utils.entry_ids import assign_entry_ids
from core.utils.filenames import CAMPAIGNS_FILE, DOCUMENTS_DIR, JOURNAL_FILE, MEMBERS_FILE
from core.utils.money import to_money
from core.utils.organization import get_organization_metadata, load_metadata
from core.utils.session_files import read_session_json, write_session_json
from core.utils.structured_reference import next_structured_reference
from core.utils.supporting_docs import copy_document
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_confirmation, ask_file_path, show_message
from ui.dialogs.payment_dialogs import show_payment_qr
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QRadioButton,
    QScrollArea,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon

# Id of the ticket line recording the initial cash float.
_FLOAT_TICKET_ID = "FOND-INIT"
_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M"
_DATE_FORMAT = "%Y-%m-%d"
# Maximum number of different ticket values of formula A
_MAX_TICKET_VALUES = 3

# Stored codes of the ticket status (translated only when displayed)
TICKET_COLLECTED = "collected"
TICKET_COLLECTED_CASH = "collected_cash"
TICKET_PAID_QR = "paid_qr"
TICKET_INITIAL_FLOAT = "initial_float"

# Stored ticket status code -> translation key
TICKET_STATUS_KEYS = {
    TICKET_COLLECTED: "ct_status_collected",
    TICKET_COLLECTED_CASH: "ct_status_collected_cash",
    TICKET_PAID_QR: "ct_status_paid_qr",
    TICKET_INITIAL_FLOAT: "ct_status_initial_float",
}


def get_ticket_status_label(status: str) -> str:
    """
    Return the translated label of a stored ticket status code.

    Args:
        status: the status code as stored in the ticket (e.g. "collected").

    Returns:
        The label in the current language, or the status itself when unknown.
    """
    key = TICKET_STATUS_KEYS.get(status)
    return I18nManager.tr(key) if key else str(status)


# Stored codes of the payment mode (translated only when displayed)
PAYMENT_CASH = "cash"
PAYMENT_QR = "qr"
PAYMENT_CARD = "card"

# Stored payment mode code -> translation key
PAYMENT_MODE_KEYS = {
    PAYMENT_CASH: "ct_mode_cash",
    PAYMENT_QR: "cd_mode_qr",
    PAYMENT_CARD: "cd_mode_card",
}


def get_payment_mode_label(mode: str) -> str:
    """
    Return the translated label of a stored payment mode code.

    Args:
        mode: the payment mode code as stored in the ticket (e.g. "cash").

    Returns:
        The label in the current language, or the mode itself when unknown.
    """
    key = PAYMENT_MODE_KEYS.get(mode)
    return I18nManager.tr(key) if key else str(mode)


def _euro(value) -> str:
    """Format an amount the French way: no thousands separator, decimal comma, euro sign."""
    return f"{value:,.2f} €".replace(",", "").replace(".", ",")



def _new_ticket(parent_widget, detail: str, mode: str, total: float, status: str, **extra) -> dict:
    """
    Build a ticket line numbered after the existing ones.

    Args:
        parent_widget: The counter view (its ``counter_data`` gives the next number).
        detail: Description of what was sold.
        mode: Payment mode.
        total: Amount of the sale.
        status: Status code of the ticket.
        **extra: Additional keys stored in the ticket (e.g. ``structured_reference``).
    """
    # A nomad file numbers its tickets with its own prefix, so that they never collide with the ones of the fiscal year
    prefix = load_metadata().get("ticket_prefix")
    prefix_label = f"{prefix}-" if prefix else ""
    return {
        "ticket_id": f"TK-{prefix_label}{len(parent_widget.counter_data) + 1:03d}",
        "timestamp": datetime.datetime.now().strftime(_TIMESTAMP_FORMAT),
        "detail": detail,
        "mode": mode,
        "total": total,
        "status": status,
        **extra,
    }


def _record_ticket(parent_widget, ticket: dict, on_updated=None):
    """Append a ticket to the counter, save the counter and notify the caller."""
    parent_widget.counter_data.append(ticket)
    parent_widget._save_counter()
    if on_updated:
        on_updated()


def _float_entry(event_name: str, initial_float: float) -> dict:
    """Build the ticket line recording the initial cash float."""
    return {
        "ticket_id": _FLOAT_TICKET_ID,
        "timestamp": datetime.datetime.now().strftime(_TIMESTAMP_FORMAT),
        "detail": I18nManager.tr("cd_float_detail").format(event=event_name),
        "mode": PAYMENT_CASH,
        "total": initial_float,
        "status": TICKET_INITIAL_FLOAT,
    }


def open_counter(parent_widget, on_updated=None):
    """
    Show the dialogs opening or reconfiguring the counter session.

    When a session is already open, the user first chooses between starting a new one (which
    resets the tickets) and editing the configuration of the current one.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the session has been saved.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("ct_open_title")):
        return

    is_open = parent_widget.session_config.get("status") == "open" and bool(parent_widget.session_config.get("event_name"))
    action_mode = ["new"]  # "new" or "update"

    if is_open or parent_widget.counter_data:
        current_event = parent_widget.session_config.get("event_name", I18nManager.tr("cd_default_counter"))
        dlg_ask = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
        dlg_ask.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_session_running')}")
        dlg_ask.resize(480, 260)
        apply_window_icon(dlg_ask)

        lay_ask = QVBoxLayout(dlg_ask)
        lay_ask.setContentsMargins(16, 16, 16, 16)
        lay_ask.setSpacing(12)

        lbl_ask = QLabel(I18nManager.tr("cd_session_ask").format(event=current_event))
        lbl_ask.setWordWrap(True)
        lay_ask.addWidget(lbl_ask)

        btn_new = create_button(I18nManager.tr("cd_new_session"), role="primary", icon="new", tooltip=I18nManager.tr("cd_new_tooltip"))
        btn_update = create_button(I18nManager.tr("cd_update_session"), role="secondary", icon="edit", tooltip=I18nManager.tr("cd_update_tooltip"))
        btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg_ask.reject)

        def choice_new():
            action_mode[0] = "new"
            dlg_ask.accept()

        def choice_update():
            action_mode[0] = "update"
            dlg_ask.accept()

        btn_new.clicked.connect(choice_new)
        btn_update.clicked.connect(choice_update)

        lay_ask.addWidget(btn_new)
        lay_ask.addWidget(btn_update)
        lay_ask.addWidget(btn_cancel)

        if dlg_ask.exec() != QDialog.Accepted:
            return

        # A new session erases the tickets: warn when the closed session has not been reconciled yet
        if (
            action_mode[0] == "new"
            and CounterManager.has_pending(parent_widget.session_config, parent_widget.counter_data)
            and not ask_confirmation(parent_widget, I18nManager.tr("cd_session_running"), I18nManager.tr("cd_unreconciled_warning"))
        ):
            return

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_config_window')}")
    dlg.resize(560, 560)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(14)

    hdr = QLabel(I18nManager.tr("cd_config_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)

    default_event = parent_widget.session_config.get("event_name") if action_mode[0] == "update" else ""
    default_float = float(parent_widget.session_config.get("initial_float", 100.0))

    txt_event = QLineEdit(default_event or I18nManager.tr("cd_default_event"))
    spn_float = QDoubleSpinBox()
    spn_float.setRange(0, 5000)
    spn_float.setValue(default_float)
    spn_float.setSuffix("€")

    f_lay.addRow(I18nManager.tr("cd_field_event"), txt_event)
    f_lay.addRow(I18nManager.tr("cd_field_float"), spn_float)
    lay.addLayout(f_lay)

    # Choice of the formula
    lbl_formula = QLabel(I18nManager.tr("cd_formula_choose"))
    lay.addWidget(lbl_formula)

    rad_tickets = QRadioButton(I18nManager.tr("cd_formula_a"))
    lbl_tickets_desc = QLabel(I18nManager.tr("cd_formula_a_desc"))
    lbl_tickets_desc.setObjectName("subText")

    rad_products = QRadioButton(I18nManager.tr("cd_formula_b"))
    lbl_products_desc = QLabel(I18nManager.tr("cd_formula_b_desc"))
    lbl_products_desc.setObjectName("subText")

    if parent_widget.session_config.get("formula") == "products":
        rad_products.setChecked(True)
    else:
        rad_tickets.setChecked(True)

    lay.addWidget(rad_tickets)
    lay.addWidget(lbl_tickets_desc)

    # Values of the tickets sold with formula A (0 = value not used)
    values_box = QWidget()
    values_lay = QVBoxLayout(values_box)
    values_lay.setContentsMargins(24, 0, 0, 0)
    values_lay.addWidget(QLabel(I18nManager.tr("cd_ticket_values_label")))
    values_form = QFormLayout()
    saved_values = [float(value) for value in parent_widget.session_config.get("ticket_values", [])]
    value_spinners = []
    for index in range(_MAX_TICKET_VALUES):
        value_spinner = QDoubleSpinBox()
        value_spinner.setRange(0, 1000)
        value_spinner.setSuffix("€")
        value_spinner.setValue(saved_values[index] if index < len(saved_values) else 0.0)
        value_spinners.append(value_spinner)
        values_form.addRow(I18nManager.tr("cd_ticket_value_row").format(number=index + 1), value_spinner)
    values_lay.addLayout(values_form)
    lay.addWidget(values_box)
    rad_tickets.toggled.connect(values_box.setVisible)
    values_box.setVisible(rad_tickets.isChecked())

    lay.addWidget(rad_products)
    lay.addWidget(lbl_products_desc)

    def start_session():
        event_name = txt_event.text().strip() or I18nManager.tr("cd_default_counter")
        initial_float = spn_float.value()
        formula = "products" if rad_products.isChecked() else "tickets"
        ticket_values = sorted({spinner.value() for spinner in value_spinners if spinner.value() > 0})
        if formula == "tickets" and not ticket_values:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("cd_ticket_values_required"), "error")
            return
        # The products entered during the session are kept when only the configuration is edited
        products = parent_widget.session_config.get("products", []) if action_mode[0] == "update" else []

        parent_widget.session_config = {
            "event_name": event_name,
            "formula": formula,
            "initial_float": initial_float,
            "ticket_values": ticket_values,
            "products": products,
            "status": "open",
        }

        if action_mode[0] == "new":
            parent_widget.counter_data = [_float_entry(event_name, initial_float)]
        else:
            float_ticket = next((t for t in parent_widget.counter_data if t.get("ticket_id") == _FLOAT_TICKET_ID), None)
            if float_ticket:
                float_ticket["detail"] = I18nManager.tr("cd_float_detail").format(event=event_name)
                float_ticket["total"] = initial_float
            else:
                parent_widget.counter_data.insert(0, _float_entry(event_name, initial_float))

        parent_widget._save_counter()
        if on_updated:
            on_updated()

        formula_label = I18nManager.tr("ct_formula_tickets" if formula == "tickets" else "ct_formula_products")
        show_message(
            dlg,
            I18nManager.tr("cd_configured_title"),
            I18nManager.tr("cd_configured").format(event=event_name, formula=formula_label, initial=_euro(initial_float)),
            "success",
        )
        dlg.accept()

    btn_start = create_button(I18nManager.tr("validate"), role="primary", icon="counter", tooltip=I18nManager.tr("cd_start_tooltip"), on_click=start_session)

    lay.addWidget(btn_start)
    dlg.exec()


def collect_payment(parent_widget, on_updated=None):
    """
    Show the dialog registering a sale at the counter, according to the formula of the session.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the sale has been saved.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("ct_sale_title")):
        return

    if parent_widget.session_config.get("status") != "open":
        show_message(parent_widget, I18nManager.tr("ct_sale_title"), I18nManager.tr("cd_not_open"), "info")
        return

    if parent_widget.session_config.get("formula", "tickets") == "tickets":
        _sell_tickets(parent_widget, on_updated)
    else:
        _sell_products(parent_widget, on_updated)


def _sell_tickets(parent_widget, on_updated=None):
    """Formula A (tickets / bar): number of tickets of each value, paid in cash or with a SEPA QR code."""
    ticket_values = [to_money(value) for value in parent_widget.session_config.get("ticket_values", [])]
    if not ticket_values:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("cd_ticket_values_missing"), "error")
        return

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_tickets_window')}")
    dlg.resize(480, 400)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_tickets_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    quantity_spinners = {}  # ticket value -> spinner
    for value in ticket_values:
        spinner = QSpinBox()
        spinner.setRange(0, 1000)
        quantity_spinners[value] = spinner
        f_lay.addRow(I18nManager.tr("cd_ticket_row").format(value=_euro(value)), spinner)
    lay.addLayout(f_lay)

    lbl_total = QLabel()
    lbl_total.setObjectName("viewTitle")

    def get_total() -> Decimal:
        return sum((value * spinner.value() for value, spinner in quantity_spinners.items()), Decimal("0.00"))

    def get_detail() -> str:
        parts = [f"{spinner.value()}x {_euro(value)}" for value, spinner in quantity_spinners.items() if spinner.value() > 0]
        return f"{I18nManager.tr('cd_detail_tickets')} : {', '.join(parts)}"

    def update_total():
        lbl_total.setText(I18nManager.tr("cd_tickets_total").format(amount=_euro(get_total())))

    def reset_quantities():
        for spinner in quantity_spinners.values():
            spinner.setValue(0)

    for spinner in quantity_spinners.values():
        spinner.valueChanged.connect(update_total)
    update_total()

    btn_reset = create_button(I18nManager.tr("cd_reset_short"), role="secondary", icon="refresh", tooltip=I18nManager.tr("cd_reset_tooltip"), on_click=reset_quantities)
    total_lay = QHBoxLayout()
    total_lay.addWidget(lbl_total, 1)
    total_lay.addWidget(btn_reset)
    lay.addLayout(total_lay)

    # Payment method
    lbl_m = QLabel(I18nManager.tr("cd_pay_mode"))
    lay.addWidget(lbl_m)

    btn_qr = create_button(I18nManager.tr("cd_qr_button"), role="primary", icon="qr", tooltip=I18nManager.tr("cd_qr_tooltip"))
    btn_cash = create_button(I18nManager.tr("ct_mode_cash"), role="secondary", icon="cash", tooltip=I18nManager.tr("cd_cash_tooltip"))

    def pay_by_qr():
        total = get_total()
        if total <= 0:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("cd_amount_positive"), "error")
            return
        detail = get_detail()
        dlg.accept()
        _show_sepa_qr(parent_widget, float(total), detail, on_updated)

    def pay_cash():
        total = get_total()
        if total <= 0:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("cd_amount_positive"), "error")
            return
        ticket = _new_ticket(parent_widget, get_detail(), PAYMENT_CASH, float(total), TICKET_COLLECTED_CASH)
        _record_ticket(parent_widget, ticket, on_updated)
        show_message(
            dlg,
            I18nManager.tr("cd_cash_sale_title"),
            I18nManager.tr("cd_cash_sale").format(amount=_euro(total)),
            "success",
        )
        dlg.accept()

    btn_qr.clicked.connect(pay_by_qr)
    btn_cash.clicked.connect(pay_cash)

    lay.addWidget(btn_qr)
    lay.addWidget(btn_cash)
    dlg.exec()


def _sell_products(parent_widget, on_updated=None):
    """Formula B (products / market): products entered by the user, basket and payment."""
    products = parent_widget.session_config.setdefault("products", [])

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_products_window')}")
    dlg.resize(560, 560)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_products_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lay.addWidget(QLabel(I18nManager.tr("cd_catalog_label")))

    lbl_empty = QLabel(I18nManager.tr("cd_products_empty"))
    lbl_empty.setObjectName("subText")
    lbl_empty.setWordWrap(True)
    lay.addWidget(lbl_empty)

    products_lay = QGridLayout()
    lay.addLayout(products_lay)

    # New product: name and price
    new_lay = QHBoxLayout()
    txt_name = QLineEdit()
    txt_name.setPlaceholderText(I18nManager.tr("cd_product_name_hint"))
    spn_price = QDoubleSpinBox()
    spn_price.setRange(0, 1000)
    spn_price.setSuffix("€")
    btn_add = create_button(I18nManager.tr("add"), role="secondary", icon="new", tooltip=I18nManager.tr("cd_add_product_tooltip"))
    new_lay.addWidget(txt_name, 1)
    new_lay.addWidget(spn_price)
    new_lay.addWidget(btn_add)
    lay.addLayout(new_lay)

    lbl_basket = QLabel()
    lbl_basket.setWordWrap(True)
    lay.addWidget(lbl_basket)

    lbl_total = QLabel()
    lbl_total.setObjectName("viewTitle")
    btn_reset = create_button(I18nManager.tr("cd_reset_short"), role="secondary", icon="refresh", tooltip=I18nManager.tr("cd_reset_basket_tooltip"))
    total_lay = QHBoxLayout()
    total_lay.addWidget(lbl_total, 1)
    total_lay.addWidget(btn_reset)
    lay.addLayout(total_lay)

    basket = {}  # (name, unit price) -> quantity

    def get_total() -> Decimal:
        return sum((price * quantity for (_name, price), quantity in basket.items()), Decimal("0.00"))

    def update_basket():
        lines = [f"{quantity}x {html.escape(name)} — {_euro(price * quantity)}" for (name, price), quantity in basket.items()]
        lbl_basket.setText("<br>".join(lines))
        lbl_total.setText(I18nManager.tr("cd_basket_total").format(amount=_euro(get_total())))

    def add_to_basket(name: str, price: Decimal):
        basket[(name, price)] = basket.get((name, price), 0) + 1
        update_basket()

    def reset_basket():
        basket.clear()
        update_basket()

    def refresh_products():
        while products_lay.count():
            item = products_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        lbl_empty.setVisible(not products)
        for index, product in enumerate(products):
            name = str(product.get("name", ""))
            price = to_money(product.get("price", 0))
            btn_product = create_button(
                f"{name}\n({_euro(price)})",
                role="secondary",
                on_click=lambda _checked=False, n=name, p=price: add_to_basket(n, p),
            )
            products_lay.addWidget(btn_product, index // 3, index % 3)

    def add_product():
        name = txt_name.text().strip()
        price = to_money(spn_price.value())
        if not name or price <= 0:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("cd_product_invalid"), "error")
            return
        is_known = any(str(product.get("name", "")).lower() == name.lower() and to_money(product.get("price", 0)) == price for product in products)
        if not is_known:
            products.append({"name": name, "price": float(price)})
            parent_widget._save_counter()
            refresh_products()
        add_to_basket(name, price)
        txt_name.clear()
        spn_price.setValue(0.0)
        txt_name.setFocus()

    btn_add.clicked.connect(add_product)
    txt_name.returnPressed.connect(add_product)
    btn_reset.clicked.connect(reset_basket)
    refresh_products()
    update_basket()

    f_lay = QFormLayout()
    combo_mode = QComboBox()
    # The stored value is a code, only the label is translated
    for stored_mode, mode_key in PAYMENT_MODE_KEYS.items():
        combo_mode.addItem(I18nManager.tr(mode_key), stored_mode)
    f_lay.addRow(I18nManager.tr("cd_pay_method"), combo_mode)
    lay.addLayout(f_lay)

    def validate_basket():
        total = get_total()
        if total <= 0:
            show_message(dlg, I18nManager.tr("cd_basket_empty_title"), I18nManager.tr("cd_basket_empty"), "error")
            return

        detail = ", ".join([f"{quantity}x {name}" for (name, _price), quantity in basket.items()])
        mode = combo_mode.currentData()

        if mode == PAYMENT_QR:
            dlg.accept()
            _show_sepa_qr(parent_widget, float(total), detail, on_updated)
        else:
            _record_ticket(parent_widget, _new_ticket(parent_widget, detail, mode, float(total), TICKET_COLLECTED), on_updated)
            show_message(
                dlg,
                I18nManager.tr("cd_sale_done_title"),
                I18nManager.tr("cd_sale_done").format(amount=_euro(total), detail=detail),
                "success",
            )
            dlg.accept()

    btn_validate = create_button(
        I18nManager.tr("cd_basket_button"), role="primary", icon="save", tooltip=I18nManager.tr("cd_basket_tooltip"), on_click=validate_basket
    )
    lay.addWidget(btn_validate)

    dlg.exec()


def _show_sepa_qr(parent_widget, amount: float, detail: str, on_updated=None):
    """Show the SEPA QR code payment window, with a unique structured reference, and record the sale once paid."""
    try:
        reference = next_structured_reference()
    except ValueError:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("nm_vcs_exhausted"), "error")
        return

    def confirm_payment(dlg):
        ticket = _new_ticket(parent_widget, detail, PAYMENT_QR, amount, TICKET_PAID_QR, structured_reference=reference)
        _record_ticket(parent_widget, ticket, on_updated)
        show_message(
            dlg,
            I18nManager.tr("cd_qr_paid_title"),
            I18nManager.tr("cd_qr_paid").format(amount=_euro(amount), ref=reference),
            "success",
        )

    show_payment_qr(parent_widget, amount, reference, on_confirm=confirm_payment)


def close_counter(parent_widget):
    """
    Show the closing dialog: cash count by denomination and generation of the closing sheet.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
    """
    # The closing and its reconciliation belong to the fiscal year, not to a nomad file
    if NomadManager.is_partial():
        show_message(parent_widget, I18nManager.tr("counter_close"), I18nManager.tr("cd_close_nomad"), "info")
        return

    if not parent_widget.counter_data:
        show_message(parent_widget, I18nManager.tr("counter_close"), I18nManager.tr("cd_no_sales"), "info")
        return

    if parent_widget.session_config.get("status") != "open":
        show_message(parent_widget, I18nManager.tr("counter_close"), I18nManager.tr("cd_not_open"), "info")
        return

    initial_float = float(parent_widget.session_config.get("initial_float", 100.0))
    electronic_total = sum(float(ticket.get("total", 0.0)) for ticket in parent_widget.counter_data if ticket.get("mode") in (PAYMENT_QR, PAYMENT_CARD))
    card_total = sum(float(ticket.get("total", 0.0)) for ticket in parent_widget.counter_data if ticket.get("mode") == PAYMENT_CARD)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_close_window')}")
    dlg.resize(580, 520)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_close_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_esp = QLabel(I18nManager.tr("cd_count_label"))
    lay.addWidget(lbl_esp)

    count_spinners = {}  # (label, value) -> spinner
    bill_label = I18nManager.tr("cd_denom_bill")
    coin_label = I18nManager.tr("cd_denom_coin")
    denominations = [
        (bill_label.format(value="50"), 50.0),
        (bill_label.format(value="20"), 20.0),
        (bill_label.format(value="10"), 10.0),
        (bill_label.format(value="5"), 5.0),
        (coin_label.format(value="2"), 2.0),
        (coin_label.format(value="1"), 1.0),
        (coin_label.format(value="0.50"), 0.50),
        (coin_label.format(value="0.20"), 0.20),
        (coin_label.format(value="0.10"), 0.10),
        (I18nManager.tr("cd_denom_change"), 0.01),
    ]

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    scroll.setMaximumHeight(200)

    count_widget = QWidget()
    f_count = QFormLayout(count_widget)
    f_count.setVerticalSpacing(6)

    for label, value in denominations:
        spinner = QSpinBox()
        spinner.setRange(0, 1000)
        spinner.setValue(0)
        count_spinners[(label, value)] = spinner
        f_count.addRow(f"{label} :", spinner)

    scroll.setWidget(count_widget)
    lay.addWidget(scroll)

    lbl_counted = QLabel()  # filled by update_count() right below
    lbl_counted.setObjectName("subText")
    lay.addWidget(lbl_counted)

    def totals() -> tuple[float, float, float]:
        """Return the counted cash, the net cash receipts and the global certified receipts."""
        counted = sum(spinner.value() * value for (_label, value), spinner in count_spinners.items())
        net_cash = max(0.0, counted - initial_float)
        return counted, net_cash, net_cash + electronic_total

    def update_count():
        counted, net_cash, global_receipts = totals()
        lbl_counted.setText(
            I18nManager.tr("cd_count_summary").format(
                counted=_euro(counted),
                net=_euro(net_cash),
                net_color=ThemeManager.get_color_hex("success"),
                total=_euro(global_receipts),
                total_color=ThemeManager.get_color_hex("info"),
            )
        )

    for spinner in count_spinners.values():
        spinner.valueChanged.connect(update_count)

    update_count()

    def generate_report():
        counted, net_cash, global_receipts = totals()

        event_name = parent_widget.session_config.get("event_name", I18nManager.tr("cd_default_counter"))
        slug = event_name.replace(" ", "_").replace("'", "_")
        file_name = I18nManager.tr("cd_report_filename").format(slug=slug)

        target_path = ask_file_path(dlg, I18nManager.tr("cd_report_save"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=file_name)
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        documents_dir = SessionManager.get_path(DOCUMENTS_DIR)
        documents_dir.mkdir(parents=True, exist_ok=True)

        figures = {"initial": initial_float, "counted": counted, "net": net_cash, "electronic": electronic_total, "total": global_receipts}
        try:
            PdfReportManager.generate_cash_sheet_pdf(event_name, figures, get_organization_metadata(), target_path)
            # The sheet is archived in the fiscal year, to be attached to the journal entries at the reconciliation
            doc_name = copy_document(Path(target_path), "", event_name, documents_dir)
        except OSError as err:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("report_failed").format(error=err), "error")
            return

        # The session is closed; the bank operations are reconciled later, once they have been imported
        parent_widget.session_config["status"] = "closed"
        parent_widget.session_config["closing"] = {
            "closed_on": datetime.date.today().strftime(_DATE_FORMAT),
            "net_cash": float(to_money(net_cash)),
            "card_total": float(to_money(card_total)),
            "electronic_total": float(to_money(electronic_total)),
            "total": float(to_money(global_receipts)),
            "document": doc_name,
            "cash_entry_id": None,
            "card_entry_id": None,
        }
        parent_widget._save_counter()

        closed_text = I18nManager.tr("cd_closed").format(net=_euro(net_cash), electronic=_euro(electronic_total), total=_euro(global_receipts), file=doc_name)
        hint = I18nManager.tr("cd_close_reconcile_hint").format(button=I18nManager.tr("reconcile_payments"))
        show_message(dlg, I18nManager.tr("cd_closed_title"), f"{closed_text}<br><br>{hint}", "success")
        dlg.accept()

    btn_pdf = create_button(I18nManager.tr("cd_close_button"), role="primary", icon="pdf", tooltip=I18nManager.tr("cd_close_tooltip"), on_click=generate_report)

    lay.addWidget(btn_pdf)
    dlg.exec()


def reconcile_counter(parent_widget, on_updated=None):
    """
    Match the closed session with the operations imported in the journal and attach the cash sheet to them.

    The QR payments are found by their structured reference, the cash deposit and the card total by their
    exact amount. It can be run again later: only the elements still pending are examined.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the counter has been modified.
    """
    title = I18nManager.tr("ct_reconcile_title")
    if not require_fiscal_year(parent_widget, title):
        return

    session = parent_widget.session_config
    if not isinstance(session.get("closing"), dict):
        show_message(parent_widget, title, I18nManager.tr("cd_reconcile_not_closed"), "info")
        return

    journal_data = read_session_json(JOURNAL_FILE, [])
    # A ticket keeps the id of the entry that paid it, so every entry needs one
    ids_assigned = assign_entry_ids(journal_data)
    # Entries already matched with a campaign order or carrying the reference of a member are not counter deposits
    foreign_ids = CounterManager.get_foreign_ids(journal_data, read_session_json(CAMPAIGNS_FILE, []), read_session_json(MEMBERS_FILE, []))
    result = CounterManager.match_payments(session, parent_widget.counter_data, journal_data, foreign_ids)
    matched = result["qr"] + result["cash"] + result["card"]

    if ids_assigned or matched:
        write_session_json(JOURNAL_FILE, journal_data)
    if matched:
        parent_widget._save_counter()
        if on_updated:
            on_updated()

    parts = []
    if matched:
        parts.append(I18nManager.tr("cd_reconcile_done").format(count=matched, qr=result["qr"], cash=result["cash"], card=result["card"]))
    if result["check"]:
        parts.append(I18nManager.tr("cd_reconcile_check").format(count=result["check"]))
    if result["ambiguous"]:
        parts.append(I18nManager.tr("cd_reconcile_ambiguous").format(count=result["ambiguous"]))
    is_pending = CounterManager.has_pending(session, parent_widget.counter_data)
    parts.append(I18nManager.tr("cd_reconcile_pending" if is_pending else "cd_reconcile_complete"))

    is_clean = not (result["check"] or result["ambiguous"] or is_pending)
    show_message(parent_widget, title, "<br><br>".join(parts), "success" if is_clean else "warning")


def delete_counter(parent_widget, on_updated=None):
    """
    Delete the selected ticket, or reset the whole counter session, after confirmation.

    Args:
        parent_widget: The counter view (exposing ``material_table``, ``container``, ``session_config``
            and ``counter_data``).
        on_updated: Optional function called after the counter has been modified.
    """
    row = parent_widget.material_table.currentRow()

    if 0 <= row < len(parent_widget.counter_data):
        ticket = parent_widget.counter_data[row]
        answer = QMessageBox.question(
            parent_widget,
            I18nManager.tr("cd_delete_option_title"),
            I18nManager.tr("cd_delete_option").format(ticket=ticket.get("ticket_id", "—"), detail=ticket.get("detail", "—")),
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            QMessageBox.Yes,
        )
        if answer == QMessageBox.Yes:
            parent_widget.counter_data.pop(row)
            parent_widget._save_counter()
            if on_updated:
                on_updated()
            show_message(parent_widget, I18nManager.tr("cd_delete_title"), I18nManager.tr("cd_line_deleted"), "success")
            return
        elif answer != QMessageBox.No:
            return

    answer = QMessageBox.question(
        parent_widget,
        I18nManager.tr("cd_reset_title"),
        I18nManager.tr("cd_reset_confirm"),
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No,
    )
    if answer == QMessageBox.Yes:
        parent_widget.counter_data = []
        parent_widget.session_config = {"event_name": "", "formula": "tickets", "initial_float": 0.0, "status": "closed"}
        parent_widget._save_counter()
        if on_updated:
            on_updated()
        show_message(parent_widget, I18nManager.tr("cd_reset_done_title"), I18nManager.tr("cd_reset_done"), "success")
