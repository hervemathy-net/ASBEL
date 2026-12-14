"""
Counter dialogs — Dialogs of the cash counter (configuration, sales, closing, export and merge)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import os
import shutil
from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.sepa.qr_generator import generate_sepa_qr, matrix_to_qpixmap
from core.utils.filenames import COUNTER_EXPORT_FILE, DOCUMENTS_DIR
from core.utils.organization import get_organization_metadata
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QRadioButton,
    QScrollArea,
    QSpinBox,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon

# Id of the ticket line recording the initial cash float.
_FLOAT_TICKET_ID = "FOND-INIT"
_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M"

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


def _fiscal_year() -> int:
    """Return the year of the active fiscal year (the current year when it is unknown)."""
    try:
        return int(get_organization_metadata().get("year"))
    except (TypeError, ValueError):
        return datetime.date.today().year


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
    return {
        "ticket_id": f"TK-{len(parent_widget.counter_data) + 1:03d}",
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
        "detail": f"Fond de caisse initial — {event_name}",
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
        current_event = parent_widget.session_config.get("event_name", "Comptoir Active")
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
        btn_update = create_button(
            I18nManager.tr("cd_update_session"), role="secondary", icon="edit", tooltip=I18nManager.tr("cd_update_tooltip")
        )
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

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_config_window')}")
    dlg.resize(560, 420)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(14)

    hdr = QLabel(I18nManager.tr("cd_config_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)

    default_event = parent_widget.session_config.get("event_name") if action_mode[0] == "update" else "Bar / Buvette"
    default_float = float(parent_widget.session_config.get("initial_float", 100.0))

    txt_event = QLineEdit(default_event or "Bar / Buvette")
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
    lay.addWidget(rad_products)
    lay.addWidget(lbl_products_desc)

    def start_session():
        event_name = txt_event.text().strip() or "Comptoir"
        initial_float = spn_float.value()
        formula = "products" if rad_products.isChecked() else "tickets"

        parent_widget.session_config = {"event_name": event_name, "formula": formula, "initial_float": initial_float, "status": "open"}

        if action_mode[0] == "new":
            parent_widget.counter_data = [_float_entry(event_name, initial_float)]
        else:
            float_ticket = next((t for t in parent_widget.counter_data if t.get("ticket_id") == _FLOAT_TICKET_ID), None)
            if float_ticket:
                float_ticket["detail"] = f"Fond de caisse initial — {event_name}"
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

    btn_start = create_button(
        I18nManager.tr("validate"), role="primary", icon="counter", tooltip=I18nManager.tr("cd_start_tooltip"), on_click=start_session
    )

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

    if parent_widget.session_config.get("formula", "tickets") == "tickets":
        _sell_tickets(parent_widget, on_updated)
    else:
        _sell_products(parent_widget, on_updated)


def _sell_tickets(parent_widget, on_updated=None):
    """Formula A (tickets / bar): quick keypad, cash or SEPA QR code."""
    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_tickets_window')}")
    dlg.resize(480, 360)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_tickets_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.10, 1000.0)
    spn_amount.setValue(5.00)
    spn_amount.setSuffix("€")

    f_lay.addRow(I18nManager.tr("cd_order_amount"), spn_amount)
    lay.addLayout(f_lay)

    # Quick amount buttons
    lbl_q = QLabel(I18nManager.tr("cd_quick_adjust"))
    lay.addWidget(lbl_q)

    q_lay = QHBoxLayout()
    for add_v in [1.0, 2.0, 5.0, 10.0, 20.0]:
        b_add = create_button(f"+{add_v:g}€", role="secondary", on_click=lambda _, v=add_v: spn_amount.setValue(spn_amount.value() + v))
        q_lay.addWidget(b_add)

    b_reset = create_button(I18nManager.tr("sr_reset"), role="secondary", on_click=lambda: spn_amount.setValue(0.0))
    q_lay.addWidget(b_reset)
    lay.addLayout(q_lay)

    # Payment method
    lbl_m = QLabel(I18nManager.tr("cd_pay_mode"))
    lay.addWidget(lbl_m)

    btn_qr = create_button(I18nManager.tr("cd_qr_button"), role="primary", icon="qr", tooltip=I18nManager.tr("cd_qr_tooltip"))
    btn_cash = create_button(I18nManager.tr("ct_mode_cash"), role="secondary", icon="cash", tooltip=I18nManager.tr("cd_cash_tooltip"))

    def pay_by_qr():
        amount = spn_amount.value()
        if amount <= 0:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("cd_amount_positive"), "error")
            return
        dlg.accept()
        _show_sepa_qr(parent_widget, amount, "Tickets / Buvette", on_updated)

    def pay_cash():
        amount = spn_amount.value()
        ticket = _new_ticket(parent_widget, "Tickets / Buvette", PAYMENT_CASH, amount, TICKET_COLLECTED_CASH)
        _record_ticket(parent_widget, ticket, on_updated)
        show_message(
            dlg,
            I18nManager.tr("cd_cash_sale_title"),
            I18nManager.tr("cd_cash_sale").format(amount=_euro(amount)),
            "success",
        )
        dlg.accept()

    btn_qr.clicked.connect(pay_by_qr)
    btn_cash.clicked.connect(pay_cash)

    lay.addWidget(btn_qr)
    lay.addWidget(btn_cash)
    dlg.exec()


def _sell_products(parent_widget, on_updated=None):
    """Formula B (products / market): catalog of articles and basket."""
    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_products_window')}")
    dlg.resize(540, 460)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_products_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    catalog = [
        ("Confiture Artisanale", 4.00),
        ("Jus de Pomme 1L", 3.50),
        ("Livre Souvenir ASBL", 10.00),
        ("T-Shirt / Goodies", 15.00),
        ("Article Divers / Custom", 1.00),
    ]

    basket = {}  # (name, unit price) -> quantity

    lbl_catalog = QLabel(I18nManager.tr("cd_catalog_label"))
    lay.addWidget(lbl_catalog)

    grid_lay = QHBoxLayout()

    lbl_total = QLabel(I18nManager.tr("cd_basket_total").format(amount=_euro(0)))
    lbl_total.setObjectName("viewTitle")

    def update_total():
        total = sum(quantity * price for (_name, price), quantity in basket.items())
        lbl_total.setText(I18nManager.tr("cd_basket_total").format(amount=_euro(total)))

    for item_name, price in catalog:
        btn_product = create_button(f"{item_name}\n({_euro(price)})", role="secondary")

        def add_item(name=item_name, unit_price=price):
            basket[(name, unit_price)] = basket.get((name, unit_price), 0) + 1
            update_total()

        btn_product.clicked.connect(add_item)
        grid_lay.addWidget(btn_product)

    lay.addLayout(grid_lay)
    lay.addWidget(lbl_total)

    f_lay = QFormLayout()
    combo_mode = QComboBox()
    # The stored value is a code, only the label is translated
    for stored_mode, mode_key in PAYMENT_MODE_KEYS.items():
        combo_mode.addItem(I18nManager.tr(mode_key), stored_mode)
    f_lay.addRow(I18nManager.tr("cd_pay_method"), combo_mode)
    lay.addLayout(f_lay)

    def validate_basket():
        total = sum(quantity * price for (_name, price), quantity in basket.items())
        if total <= 0:
            show_message(dlg, I18nManager.tr("cd_basket_empty_title"), I18nManager.tr("cd_basket_empty"), "error")
            return

        detail = ", ".join([f"{quantity}x {name}" for (name, _price), quantity in basket.items()])
        mode = combo_mode.currentData()

        if mode == PAYMENT_QR:
            dlg.accept()
            _show_sepa_qr(parent_widget, total, detail, on_updated)
        else:
            _record_ticket(parent_widget, _new_ticket(parent_widget, detail, mode, total, TICKET_COLLECTED), on_updated)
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
    """Show the SEPA QR code payment window, with a unique structured reference."""
    organization = get_organization_metadata()
    iban = organization.get("iban") or "BE00 0000 0000 0000"
    beneficiary_name = organization.get("name") or "Votre ASBL"

    sequence = len(parent_widget.counter_data) + 1
    check_digits = sequence % 97 or 97
    reference = f"+++{_fiscal_year():04d}/9000/{sequence:03d}{check_digits:02d}+++"

    sepa_data = generate_sepa_qr(iban=iban, beneficiary_name=beneficiary_name, amount=amount, reference=reference)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_qr_window')}")
    dlg.resize(460, 520)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_scan_header").format(amount=_euro(amount)))
    hdr.setObjectName("viewTitle")
    hdr.setAlignment(Qt.AlignCenter)
    lay.addWidget(hdr)

    qpix = matrix_to_qpixmap(sepa_data.get("matrix"), target_px=240)
    if qpix:
        lbl_img = QLabel()
        lbl_img.setAlignment(Qt.AlignCenter)
        lbl_img.setPixmap(qpix)
        lay.addWidget(lbl_img)

    card_info = QFrame()
    card_info.setProperty("class", "card-frame")
    f_info = QFormLayout(card_info)
    f_info.addRow(I18nManager.tr("cd_qr_amount"), QLabel(f"<b>{_euro(amount)}</b>"))
    f_info.addRow(I18nManager.tr("cd_qr_ref"), QLabel(f"<b><font color='{ThemeManager.get_color_hex('info')}'>{reference}</font></b>"))
    f_info.addRow(I18nManager.tr("cd_qr_beneficiary"), QLabel(f"{beneficiary_name}"))
    f_info.addRow(I18nManager.tr("cd_qr_iban"), QLabel(f"<code>{iban}</code>"))
    lay.addWidget(card_info)

    def confirm_payment():
        ticket = _new_ticket(parent_widget, detail, PAYMENT_QR, amount, TICKET_PAID_QR, structured_reference=reference)
        _record_ticket(parent_widget, ticket, on_updated)
        show_message(
            dlg,
            I18nManager.tr("cd_qr_paid_title"),
            I18nManager.tr("cd_qr_paid").format(amount=_euro(amount), ref=reference),
            "success",
        )
        dlg.accept()

    btn_confirm = create_button(
        I18nManager.tr("cd_paid_button"), role="primary", icon="save", tooltip=I18nManager.tr("cd_paid_tooltip"), on_click=confirm_payment
    )
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_confirm, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()


def close_counter(parent_widget):
    """
    Show the closing dialog: cash count by denomination and generation of the closing sheet.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
    """
    if not parent_widget.counter_data:
        show_message(parent_widget, I18nManager.tr("counter_close"), I18nManager.tr("cd_no_sales"), "info")
        return

    initial_float = float(parent_widget.session_config.get("initial_float", 100.0))
    electronic_total = sum(
        float(ticket.get("total", 0.0))
        for ticket in parent_widget.counter_data
        if ticket.get("mode") in (PAYMENT_QR, PAYMENT_CARD)
    )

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
        (I18nManager.tr("cd_denom_change"), 1.0),
    ]

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    scroll.setMaximumHeight(160)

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

        event_name = parent_widget.session_config.get("event_name", "Comptoir Caisse")
        date_text = datetime.date.today().strftime("%d/%m/%Y")
        slug = event_name.replace(" ", "_").replace("'", "_")
        file_name = f"{_fiscal_year()}-PJ_Feuille_Caisse_{slug}.pdf"

        target_path = ask_file_path(
            dlg, I18nManager.tr("cd_report_save"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=file_name
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        SessionManager.get_path(DOCUMENTS_DIR).mkdir(parents=True, exist_ok=True)

        report = (
            "======================================================================\n"
            "ASB€L — FEUILLE DE CAISSE NUMÉRIQUE ET DÉCOMPTE D'ARRÊTÉ (AR CSA)\n"
            "======================================================================\n\n"
            f"Événement / Comptoir : {event_name}\n"
            f"Date d'Arrêté : {date_text}\n\n"
            "1. DÉCOMPTE DES ESPÈCES (FOND ET RECETTES) :\n"
            "----------------------------------------------------------------------\n"
            f"Fond de Caisse Initial [A] : {_euro(initial_float)}\n"
            f"Total Espèces Physiques Comptées [B] : {_euro(counted)}\n"
            f"Recette Nette Espèces [B - A] : {_euro(net_cash)}\n\n"
            "2. ENCAISSEMENTS ÉLECTRONIQUES CERTIFIÉS (QR SEPA / CARTE) :\n"
            "----------------------------------------------------------------------\n"
            f"Total Ventes QR Code SEPA / Carte [C] : {_euro(electronic_total)}\n\n"
            "3. RECETTE GLOBALE CERTIFIÉE D'ÉVÉNEMENT [ (B - A) + C ] :\n"
            "----------------------------------------------------------------------\n"
            f"TOTAL GÉNÉRAL DE SESSION : {_euro(global_receipts)}\n\n"
            "[Document d'arrêté généré automatiquement par ASB€L — Pièce justificative certifiée]\n"
        )
        Path(target_path).write_text(report, encoding="utf-8")

        show_message(
            dlg,
            I18nManager.tr("cd_closed_title"),
            I18nManager.tr("cd_closed").format(
                net=_euro(net_cash), electronic=_euro(electronic_total), total=_euro(global_receipts), file=file_name
            ),
            "success",
        )
        dlg.accept()

    btn_pdf = create_button(
        I18nManager.tr("cd_close_button"), role="primary", icon="pdf", tooltip=I18nManager.tr("cd_close_tooltip"), on_click=generate_report
    )

    lay.addWidget(btn_pdf)
    dlg.exec()


def delete_counter(parent_widget, on_updated=None):
    """
    Delete the selected ticket, or reset the whole counter session, after confirmation.

    Args:
        parent_widget: The counter view (exposing ``material_table``, ``container``, ``session_config``
            and ``counter_data``).
        on_updated: Optional function called after the counter has been modified.
    """
    table = parent_widget.material_table.get_widget(parent_widget.container)
    row = table.currentRow() if table else -1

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


def export_counter(parent_widget):
    """
    Export the counter session and its tickets to a JSON file for another device.

    A copy of the file is also stored in the session directory.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
    """
    target_path = ask_file_path(
        parent_widget,
        I18nManager.tr("cd_export_save"),
        I18nManager.tr("cp_json_filter"),
        mode="save",
        default_name=COUNTER_EXPORT_FILE,
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".json"):
        target_path += ".json"

    try:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump({"session": parent_widget.session_config, "tickets": parent_widget.counter_data}, f, indent=2, ensure_ascii=False)

        # Also keep a copy in the session directory
        shutil.copy(target_path, SessionManager.get_path(COUNTER_EXPORT_FILE))

        show_message(parent_widget, I18nManager.tr("cd_export_title"), I18nManager.tr("cd_export_done").format(path=target_path), "success")
    except Exception as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("cp_export_failed").format(error=err), "error")


def merge_counter(parent_widget, on_updated=None):
    """
    Merge a counter export file (see ``export_counter``) into the current counter.

    The session of the file replaces the current one and its tickets are appended.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the tickets have been merged.
    """
    path = ask_file_path(parent_widget, I18nManager.tr("cd_merge_dialog"), I18nManager.tr("cp_json_filter"), mode="open")
    if path and os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            new_tickets = []
            if isinstance(data, dict):
                if data.get("session"):
                    parent_widget.session_config = data.get("session")
                new_tickets = data.get("tickets", [])
            elif isinstance(data, list):
                new_tickets = data

            if new_tickets:
                parent_widget.counter_data.extend(new_tickets)
                parent_widget._save_counter()
                if on_updated:
                    on_updated()
                show_message(
                    parent_widget,
                    I18nManager.tr("cd_merge_title"),
                    I18nManager.tr("cd_merge_done").format(count=len(new_tickets)),
                    "success",
                )
        except Exception as err:
            show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("cd_merge_failed").format(error=err), "error")
