"""
Campaign dialogs — management of the sales campaigns and of their order forms.
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import json
import os
import shutil
from pathlib import Path

from core.managers.campaign import CampaignManager
from core.managers.i18n import I18nManager
from core.managers.nomad import NomadManager
from core.managers.order_form import OrderFormPdfExporter, read_recipients
from core.managers.pdf_report import PdfReportManager
from core.managers.session import SessionManager
from core.models.campaign import (
    FORM_DONE,
    ORDER_AMOUNT_CHECK,
    ORDER_CANCELLED,
    ORDER_DELIVERED,
    ORDER_DELIVERED_PAID,
    ORDER_PAID,
    ORDER_PAID_TRANSFER,
    ORDER_PENDING,
    PAID_STATUSES,
)
from core.utils.entry_ids import assign_entry_ids
from core.utils.filenames import CAMPAIGNS_FILE, DOCUMENTS_DIR, JOURNAL_FILE
from core.utils.money import to_money
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json, write_session_json
from core.utils.structured_reference import next_structured_reference
from core.utils.supporting_docs import copy_document, has_supporting_doc
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import (
    ask_confirmation,
    ask_file_path,
    show_layout_preview_dialog,
    show_message,
)
from ui.dialogs.payment_dialogs import show_payment_qr
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.qt_compat import (
    QApplication,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QProgressBar,
    QRadioButton,
    QScrollArea,
    Qt,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon


def _log_ignored(err):
    """Log an ignored incident without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in campaign_dialogs.py: {err}")


# ---------------------------------------------------------------------------
# Access to the campaign data (shared with the calling view)
# ---------------------------------------------------------------------------
def _load_campaigns() -> list:
    """Read the campaign orders of the active fiscal year (empty list when unavailable)."""
    path = SessionManager.get_path(CAMPAIGNS_FILE)
    if path.exists():
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except Exception as err:
            _log_ignored(err)
    return []


def _get_campaigns_data(parent_widget) -> list:
    """
    Return the (mutable) list of the campaign orders.

    The list of the calling view is used when it exists, otherwise the file of the fiscal year is read.
    """
    data = getattr(parent_widget, "campaigns_data", None)
    if isinstance(data, list):
        return data
    return _load_campaigns()


def _save_campaigns(campaigns_data: list):
    """Write the campaign orders in the active fiscal year."""
    try:
        with open(SessionManager.get_path(CAMPAIGNS_FILE), "w", encoding="utf-8") as f:
            json.dump(campaigns_data, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)


def _format_euro(value) -> str:
    """Format an amount in euros."""
    return f"{float(value or 0):,.2f} €".replace(",", " ").replace(".", ",")


# Stored order status code -> translation key
ORDER_STATUS_KEYS = {
    ORDER_PENDING: "mb_status_pending",
    ORDER_DELIVERED: "cp_status_delivered",
    ORDER_PAID: "mb_status_paid",
    ORDER_DELIVERED_PAID: "cp_status_delivered_paid",
    ORDER_CANCELLED: "cp_status_cancelled",
    ORDER_PAID_TRANSFER: "cp_status_paid_transfer",
    FORM_DONE: "cp_status_done",
    ORDER_AMOUNT_CHECK: "cp_status_amount_check",
}

# Stored code of the status of a closed campaign (language independent)
CAMPAIGN_CLOSED = "closed"


def get_order_status_label(status) -> str:
    """
    Return the translated label of a stored order status code.

    Args:
        status: the status code as stored in the order (e.g. "pending").

    Returns:
        The label in the current language, or the status itself when unknown.
    """
    key = ORDER_STATUS_KEYS.get(str(status))
    return I18nManager.tr(key) if key else str(status)


def get_payment_label(order: dict) -> str:
    """
    Return the translated payment status of an order, with the amount received when it has to be checked.

    Args:
        order: the order dictionary.

    Returns:
        The label in the current language.
    """
    status = str(order.get("status", ORDER_PENDING))
    label = get_order_status_label(status)
    if status == ORDER_AMOUNT_CHECK:
        label = I18nManager.tr("cp_received_amount").format(label=label, amount=_format_euro(order.get("received_amount", 0)))
    return label


def _campaign_names(campaigns_data: list, active_only: bool = False) -> list:
    """Return the sorted names of the campaigns found in the orders (the open ones only when ``active_only``)."""
    names = {str(order["campaign"]) for order in campaigns_data if order.get("campaign") and not (active_only and order.get("closed"))}
    return sorted(names)


def _ask_campaign(parent_widget, title: str, prompt: str, names: list) -> str | None:
    """
    Ask the user to pick a campaign in a drop-down list.

    Args:
        parent_widget: widget the dialog is attached to.
        title: title of the dialog.
        prompt: question shown above the list.
        names: names of the campaigns to choose from.

    Returns:
        The chosen campaign name, or None when the dialog is cancelled.
    """
    dlg = DialogManager.create_dialog(parent_widget, title, min_width=420)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    label = QLabel(prompt)
    label.setWordWrap(True)
    lay.addWidget(label)

    combo = QComboBox()
    combo.addItems(names)
    lay.addWidget(combo)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("validate"), role="primary", icon="save", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)
    btn_lay.addWidget(btn_ok, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    if dlg.exec() != QDialog.Accepted:
        return None
    return combo.currentText() or None


# ---------------------------------------------------------------------------
# Editing of an order
# ---------------------------------------------------------------------------
def _read_quantities(spins: dict) -> dict:
    """Return the product -> quantity dictionary of the quantity fields (products at 0 are left out)."""
    return {name: int(spin.value()) for name, spin in spins.items() if spin.value() >= 1}


def _show_total(lbl_total: QLabel, catalog: dict, spins: dict):
    """Show in a label the total of the quantities currently entered."""
    quantities = _read_quantities(spins)
    total = CampaignManager.compute_total(catalog, quantities)
    lbl_total.setText(I18nManager.tr("cp_edit_auto_total").format(amount=_format_euro(total), count=sum(quantities.values())))


def _add_quantity_fields(form: QFormLayout, order: dict, lbl_total: QLabel) -> dict:
    """
    Add to a form one quantity field per product of the catalog of an order.

    The total label is updated each time a quantity changes.

    Args:
        form: the form the fields are added to.
        order: the order dictionary (its ``catalog`` and ``items`` are read).
        lbl_total: the label showing the total.

    Returns:
        The quantity fields, by product name.
    """
    catalog = order.get("catalog") or {}
    items = order.get("items") or {}
    spins = {}

    for name, price in catalog.items():
        spin = QDoubleSpinBox()
        spin.setDecimals(0)
        spin.setRange(0, 10000)
        spin.setValue(int(items.get(name, 0) or 0))
        spin.setSuffix(f" × {_format_euro(price)}")
        spin.valueChanged.connect(lambda _value: _show_total(lbl_total, catalog, spins))
        form.addRow(I18nManager.tr("dt_field_label").format(label=name), spin)
        spins[name] = spin

    _show_total(lbl_total, catalog, spins)
    return spins


def record_form_return(parent_widget, order: dict, on_updated=None):
    """
    Ask the quantities (or the amount, without catalog) of an order form handed back and mark the form as done.

    Args:
        parent_widget: widget the dialog is attached to.
        order: the order dictionary, modified in place.
        on_updated: callback called once the order has been saved.
    """
    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cp_form_dialog"), min_width=420)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    catalog = order.get("catalog") or {}
    prompt_key = "cp_form_prompt_items" if catalog else "cp_form_prompt"
    prompt = QLabel(I18nManager.tr(prompt_key).format(name=order.get("name", "—")))
    prompt.setWordWrap(True)
    lay.addWidget(prompt)

    form = QFormLayout()
    lbl_total = QLabel()
    spins = {}
    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.0, 100000.0)
    spn_amount.setValue(float(order.get("amount", 0.0) or 0.0))
    spn_amount.setSuffix(" €")
    if catalog:
        spins = _add_quantity_fields(form, order, lbl_total)
    else:
        form.addRow(spn_amount)
    lay.addLayout(form)
    if spins:
        lay.addWidget(lbl_total)

    def save_form():
        if spins:
            quantities = _read_quantities(spins)
            order["items"] = quantities
            order["amount"] = float(CampaignManager.compute_total(catalog, quantities))
        else:
            order["amount"] = float(spn_amount.value())
        order["form_status"] = FORM_DONE
        # The payment belongs to the fiscal year: a nomad file never settles it
        if not NomadManager.is_partial():
            CampaignManager.settle_amount_check(order)
        if on_updated:
            on_updated()
        dlg.accept()

    btn_lay = QHBoxLayout()
    btn_save = create_button(I18nManager.tr("validate"), role="primary", icon="save", on_click=save_form)
    btn_close = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_close, 1)
    lay.addLayout(btn_lay)

    focus_widget = next(iter(spins.values()), spn_amount)
    focus_widget.setFocus()
    dlg.exec()


def edit_order(parent_widget, item: dict, all_campaigns: list | None = None, on_updated=None):
    """
    Edit the details of an order.

    Args:
        parent_widget: widget the dialog is attached to.
        item: the order dictionary, modified in place.
        all_campaigns: orders of the fiscal year, used to list the campaigns the order can be attached to
            (a selector is shown when given).
        on_updated: callback called once the order has been saved.
    """
    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cp_edit_dialog"), min_width=500, min_height=450)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cp_edit_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    txt_name = QLineEdit(str(item.get("name", "")))

    combo_campaign = QComboBox()
    if all_campaigns:
        campaign_names = _campaign_names(all_campaigns)
        current_campaign = str(item.get("campaign", ""))
        if current_campaign and current_campaign not in campaign_names:
            campaign_names.append(current_campaign)
        combo_campaign.addItems(campaign_names)
        combo_campaign.setCurrentText(current_campaign)

    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.0, 100000.0)
    spn_amount.setValue(float(item.get("amount", 0.0)))
    spn_amount.setSuffix(" €")

    combo_form = QComboBox()
    for status in (ORDER_PENDING, FORM_DONE):
        combo_form.addItem(get_order_status_label(status), status)
    combo_form.setCurrentIndex(max(0, combo_form.findData(str(item.get("form_status", ORDER_PENDING)))))

    combo_payment = QComboBox()
    for status in (ORDER_PENDING, ORDER_PAID):
        combo_payment.addItem(get_order_status_label(status), status)
    is_paid = str(item.get("status", ORDER_PENDING)) in PAID_STATUSES
    combo_payment.setCurrentIndex(combo_payment.findData(ORDER_PAID if is_paid else ORDER_PENDING))
    # The payment belongs to the fiscal year: a nomad file cannot change it
    combo_payment.setEnabled(not NomadManager.is_partial())

    txt_note = QLineEdit(str(item.get("note", "")))

    f_lay.addRow(I18nManager.tr("cp_edit_name"), txt_name)
    if all_campaigns:
        f_lay.addRow(I18nManager.tr("cp_edit_campaign"), combo_campaign)
    catalog = item.get("catalog") or {}
    lbl_total = QLabel()
    spins = {}
    if catalog:
        spins = _add_quantity_fields(f_lay, item, lbl_total)
    else:
        f_lay.addRow(I18nManager.tr("cp_edit_amount"), spn_amount)
    f_lay.addRow(I18nManager.tr("cp_edit_form_status"), combo_form)
    f_lay.addRow(I18nManager.tr("cp_edit_payment_status"), combo_payment)
    f_lay.addRow(I18nManager.tr("jr_form_note"), txt_note)

    lay.addLayout(f_lay)
    if spins:
        lay.addWidget(lbl_total)

    def save_order():
        item["name"] = txt_name.text().strip()
        if all_campaigns:
            item["campaign"] = combo_campaign.currentText()
        if spins:
            quantities = _read_quantities(spins)
            item["items"] = quantities
            item["amount"] = float(CampaignManager.compute_total(catalog, quantities))
        else:
            item["amount"] = float(spn_amount.value())
        item["form_status"] = combo_form.currentData()
        # Only touch the status when the payment state changes, so that "delivered" or "paid_transfer" are kept
        current_status = str(item.get("status", ORDER_PENDING))
        if combo_payment.currentData() == ORDER_PAID:
            if current_status not in PAID_STATUSES:
                item["status"] = ORDER_PAID
        elif current_status in PAID_STATUSES:
            item["status"] = ORDER_PENDING
        if not NomadManager.is_partial():
            CampaignManager.settle_amount_check(item)
        item["note"] = txt_note.text().strip()

        if on_updated:
            on_updated()
        show_message(dlg, I18nManager.tr("cp_saved_title"), I18nManager.tr("cp_saved"), "success")
        dlg.accept()

    btn_lay = QHBoxLayout()
    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=save_order)
    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.reject)
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_close, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


# ---------------------------------------------------------------------------
# Launch of a campaign (wizard)
# ---------------------------------------------------------------------------
def launch_campaign(parent_widget, on_updated=None):
    """
    Open the wizard that creates the order forms of a campaign from a CSV list of participants.

    The wizard registers one order per participant, then generates the double-sided PDF of the order forms.

    Args:
        parent_widget: widget the dialog is attached to (its ``campaigns_data`` list is updated when it exists).
        on_updated: callback called once the orders have been created.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("cp_launch_title")):
        return

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cp_wizard_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cp_wizard_dialog')}")
    dlg.resize(720, 580)
    dlg.setMinimumHeight(440)
    apply_window_icon(dlg)

    main_layout = QVBoxLayout(dlg)
    main_layout.setContentsMargins(18, 16, 18, 16)
    main_layout.setSpacing(10)

    hdr = QLabel(f"<b>{I18nManager.tr('cp_wizard_dialog')}</b>")
    hdr.setObjectName("viewTitle")
    main_layout.addWidget(hdr)

    sub = QLabel(I18nManager.tr("cp_wizard_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_layout.addWidget(sub)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    form_vbox = QVBoxLayout(scroll_content)
    form_vbox.setContentsMargins(2, 2, 2, 2)
    form_vbox.setSpacing(12)

    form_lay = QFormLayout()
    form_lay.setVerticalSpacing(10)

    # 1. Event name and subcategory
    txt_op_name = QLineEdit()
    txt_op_name.setPlaceholderText(I18nManager.tr("cp_wizard_name_hint"))
    form_lay.addRow(I18nManager.tr("cp_wizard_name"), txt_op_name)

    txt_cat = QLineEdit()
    txt_cat.setPlaceholderText(I18nManager.tr("cp_wizard_category_hint"))
    form_lay.addRow(I18nManager.tr("cp_wizard_category"), txt_cat)

    # 2. CSV file of the recipients
    lay_csv = QHBoxLayout()
    txt_csv_path = QLineEdit()
    txt_csv_path.setReadOnly(True)
    txt_csv_path.setPlaceholderText(I18nManager.tr("cp_wizard_csv_hint"))
    btn_browse_csv = create_button(I18nManager.tr("cp_wizard_browse_csv"), role="secondary", icon="search")

    def browse_csv():
        selected = ask_file_path(dlg, I18nManager.tr("cp_wizard_pick_csv"), I18nManager.tr("cp_csv_filter"), mode="open")
        if selected:
            txt_csv_path.setText(selected)

    btn_browse_csv.clicked.connect(browse_csv)
    lay_csv.addWidget(txt_csv_path, 1)
    lay_csv.addWidget(btn_browse_csv)
    form_lay.addRow(I18nManager.tr("cp_wizard_csv"), lay_csv)

    form_vbox.addLayout(form_lay)

    # 3. Structured catalog of products and prices
    grp_cat = QGroupBox(I18nManager.tr("cp_wizard_catalog"))
    lay_grp_cat = QVBoxLayout(grp_cat)
    lay_grp_cat.setSpacing(8)

    add_p_lay = QHBoxLayout()
    txt_prod_name = QLineEdit()
    txt_prod_name.setPlaceholderText(I18nManager.tr("cp_wizard_product_hint"))

    spin_prod_price = QDoubleSpinBox()
    spin_prod_price.setRange(0.01, 999.00)
    spin_prod_price.setValue(5.00)
    spin_prod_price.setSuffix("€")

    btn_add_prod = create_button(I18nManager.tr("add"), role="secondary", icon="add", tooltip=I18nManager.tr("cp_wizard_add_tooltip"))

    add_p_lay.addWidget(txt_prod_name, 2)
    add_p_lay.addWidget(spin_prod_price, 1)
    add_p_lay.addWidget(btn_add_prod, 1)
    lay_grp_cat.addLayout(add_p_lay)

    tbl_catalog = QTableWidget(0, 3)
    tbl_catalog.setHorizontalHeaderLabels(
        [I18nManager.tr("cp_wizard_col_product"), I18nManager.tr("cp_wizard_col_price"), I18nManager.tr("cp_wizard_col_action")]
    )
    tbl_catalog.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
    tbl_catalog.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
    tbl_catalog.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
    tbl_catalog.verticalHeader().setMinimumSectionSize(34)
    tbl_catalog.setMinimumHeight(140)
    tbl_catalog.setMaximumHeight(200)

    catalog_items = []

    def update_catalog_table():
        tbl_catalog.setRowCount(len(catalog_items))
        for row, product in enumerate(catalog_items):
            tbl_catalog.setItem(row, 0, QTableWidgetItem(product["name"]))
            tbl_catalog.setItem(row, 1, QTableWidgetItem(_format_euro(product["price"])))

            btn_delete = create_button(I18nManager.tr("delete"), role="danger")

            def make_delete(row_index):
                return lambda: remove_catalog_item(row_index)

            btn_delete.clicked.connect(make_delete(row))
            tbl_catalog.setCellWidget(row, 2, btn_delete)
        # Rows follow the height of their cell widgets, whatever the theme and the font scale
        tbl_catalog.resizeRowsToContents()

    def remove_catalog_item(row_index):
        if 0 <= row_index < len(catalog_items):
            catalog_items.pop(row_index)
            update_catalog_table()

    def add_catalog_item():
        product_name = txt_prod_name.text().strip()
        if not product_name:
            show_message(dlg, I18nManager.tr("cp_wizard_product_invalid_title"), I18nManager.tr("cp_wizard_product_invalid"), "warning")
            return
        product_price = float(spin_prod_price.value())

        # Update the price when the product already exists
        for product in catalog_items:
            if product["name"].lower() == product_name.lower():
                product["price"] = product_price
                update_catalog_table()
                txt_prod_name.clear()
                txt_prod_name.setFocus()
                return

        catalog_items.append({"name": product_name, "price": product_price})
        update_catalog_table()
        txt_prod_name.clear()
        txt_prod_name.setFocus()

    btn_add_prod.clicked.connect(add_catalog_item)
    lay_grp_cat.addWidget(tbl_catalog)
    form_vbox.addWidget(grp_cat)

    # 4. Choice of the page layout
    grp_mode = QGroupBox(I18nManager.tr("cp_wizard_layout"))
    lay_grp_mode = QVBoxLayout(grp_mode)
    lay_grp_mode.setSpacing(10)

    # Layout 1
    lay_m1_hdr = QHBoxLayout()
    lay_m1_hdr.setContentsMargins(0, 2, 0, 2)
    radio_m1 = QRadioButton(I18nManager.tr("cp_wizard_model1"))
    radio_m1.setChecked(True)
    btn_view_m1 = create_button(
        I18nManager.tr("preview"),
        role="secondary",
        icon="view",
        tooltip=I18nManager.tr("cp_wizard_model1_tooltip"),
        on_click=lambda: show_layout_preview_dialog(1, dlg),
    )
    lay_m1_hdr.addWidget(radio_m1, 1)
    lay_m1_hdr.addWidget(btn_view_m1)

    lbl_m1_desc = QLabel(I18nManager.tr("cp_wizard_model1_desc"))
    lbl_m1_desc.setObjectName("subText")
    lbl_m1_desc.setWordWrap(True)

    # Layout 2
    lay_m2_hdr = QHBoxLayout()
    lay_m2_hdr.setContentsMargins(0, 2, 0, 2)
    radio_m2 = QRadioButton(I18nManager.tr("cp_wizard_model2"))
    btn_view_m2 = create_button(
        I18nManager.tr("preview"),
        role="secondary",
        icon="view",
        tooltip=I18nManager.tr("cp_wizard_model2_tooltip"),
        on_click=lambda: show_layout_preview_dialog(2, dlg),
    )
    lay_m2_hdr.addWidget(radio_m2, 1)
    lay_m2_hdr.addWidget(btn_view_m2)

    lbl_m2_desc = QLabel(I18nManager.tr("cp_wizard_model2_desc"))
    lbl_m2_desc.setObjectName("subText")
    lbl_m2_desc.setWordWrap(True)

    # Layout 3
    lay_m3_hdr = QHBoxLayout()
    lay_m3_hdr.setContentsMargins(0, 2, 0, 2)
    radio_m3 = QRadioButton(I18nManager.tr("cp_wizard_model3"))
    btn_view_m3 = create_button(
        I18nManager.tr("preview"),
        role="secondary",
        icon="view",
        tooltip=I18nManager.tr("cp_wizard_model3_tooltip"),
        on_click=lambda: show_layout_preview_dialog(3, dlg),
    )
    lay_m3_hdr.addWidget(radio_m3, 1)
    lay_m3_hdr.addWidget(btn_view_m3)

    lbl_m3_desc = QLabel(I18nManager.tr("cp_wizard_model3_desc"))
    lbl_m3_desc.setObjectName("subText")
    lbl_m3_desc.setWordWrap(True)

    lay_grp_mode.addLayout(lay_m1_hdr)
    lay_grp_mode.addWidget(lbl_m1_desc)
    lay_grp_mode.addLayout(lay_m2_hdr)
    lay_grp_mode.addWidget(lbl_m2_desc)
    lay_grp_mode.addLayout(lay_m3_hdr)
    lay_grp_mode.addWidget(lbl_m3_desc)
    form_vbox.addWidget(grp_mode)

    # 5. Background PDF template
    form_pdf = QFormLayout()
    lay_pdf = QHBoxLayout()
    txt_pdf_path = QLineEdit()
    txt_pdf_path.setReadOnly(True)
    txt_pdf_path.setPlaceholderText(I18nManager.tr("cp_wizard_pdf_hint"))
    btn_browse_pdf = create_button(I18nManager.tr("cp_wizard_browse_pdf"), role="secondary", icon="search")

    lbl_pdf_warn = QLabel("")
    lbl_pdf_warn.setWordWrap(True)

    def browse_pdf():
        selected = ask_file_path(
            dlg,
            I18nManager.tr("cp_wizard_pick_pdf"),
            I18nManager.tr("cp_wizard_pdf_filter"),
            mode="open",
        )
        if selected:
            txt_pdf_path.setText(selected)
            try:
                size_kb = os.path.getsize(selected) / 1024.0
                if size_kb > 500:
                    lbl_pdf_warn.setText(I18nManager.tr("cp_wizard_pdf_large").format(size=f"{size_kb:.0f}"))
                else:
                    lbl_pdf_warn.setText(I18nManager.tr("cp_wizard_pdf_valid").format(size=f"{size_kb:.0f}"))
            except Exception:
                lbl_pdf_warn.setText("")

    btn_browse_pdf.clicked.connect(browse_pdf)
    lay_pdf.addWidget(txt_pdf_path, 1)
    lay_pdf.addWidget(btn_browse_pdf)
    form_pdf.addRow(I18nManager.tr("cp_wizard_pdf"), lay_pdf)
    form_vbox.addLayout(form_pdf)
    form_vbox.addWidget(lbl_pdf_warn)

    scroll.setWidget(scroll_content)
    main_layout.addWidget(scroll, 1)

    # Action buttons
    lay_action_btns = QHBoxLayout()
    btn_gen = create_button(I18nManager.tr("cp_wizard_generate"), role="primary", icon="save", tooltip=I18nManager.tr("cp_wizard_generate_tooltip"))
    btn_close = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    lay_action_btns.addWidget(btn_gen, 2)
    lay_action_btns.addWidget(btn_close, 1)
    main_layout.addLayout(lay_action_btns)

    def generate_orders():
        operation_name = txt_op_name.text().strip()
        csv_file = txt_csv_path.text().strip()
        pdf_file = txt_pdf_path.text().strip()
        category = txt_cat.text().strip() or I18nManager.tr("cp_default_category")

        if not operation_name:
            show_message(dlg, I18nManager.tr("cp_wizard_info_required"), I18nManager.tr("cp_wizard_name_required"), "warning")
            return

        if not csv_file or not os.path.exists(csv_file):
            show_message(dlg, I18nManager.tr("cp_wizard_file_required"), I18nManager.tr("cp_wizard_csv_required"), "warning")
            return

        if not pdf_file or not os.path.exists(pdf_file):
            show_message(dlg, I18nManager.tr("cp_wizard_template_required"), I18nManager.tr("cp_wizard_pdf_required"), "warning")
            return

        if not catalog_items:
            # Default product when the user has not built a catalog
            catalog_items.append({"name": I18nManager.tr("cp_default_product"), "price": 5.0})

        catalog = {product["name"]: float(product["price"]) for product in catalog_items}

        recipients = [" ".join(cells) for cells in read_recipients(csv_file)]
        if not recipients:
            show_message(dlg, I18nManager.tr("cp_wizard_file_required"), I18nManager.tr("of_csv_empty"), "warning")
            return

        slug = "".join(c if c.isalnum() else "_" for c in operation_name).strip("_") or I18nManager.tr("cp_default_campaign")
        default_name = f"bons_commande_{slug}.pdf"
        output_path = ask_file_path(dlg, I18nManager.tr("cp_wizard_save_pdf"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=default_name)

        if not (output_path and output_path.strip()):
            return

        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        today = datetime.date.today().strftime("%Y-%m-%d")
        layout_mode = 1 if radio_m1.isChecked() else (2 if radio_m2.isChecked() else 3)

        # The background PDF is kept in the fiscal year, so that order forms can be printed again later.
        try:
            template_name = _store_template(pdf_file, operation_name)
        except OSError as err:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("da_archive_failed").format(error=err), "error")
            return

        # The same references are registered in the orders and printed on the order forms.
        references = [next_structured_reference() for _ in recipients]

        campaigns_data = _get_campaigns_data(parent_widget)

        new_orders = []
        for name, reference in zip(recipients, references, strict=True):
            new_orders.append(
                {
                    "date": today,
                    "name": name,
                    "campaign": operation_name,
                    "category": category,
                    "amount": 0.0,
                    "structured_reference": reference,
                    "form_status": ORDER_PENDING,
                    "status": ORDER_PENDING,
                    "items": {},
                    "catalog": catalog,
                    "template_file": template_name,
                    "layout_mode": layout_mode,
                }
            )

        campaigns_data.extend(new_orders)
        _save_campaigns(campaigns_data)

        progress_dlg = QDialog(dlg)
        progress_dlg.setWindowTitle(I18nManager.tr("cp_progress_window"))
        progress_dlg.setFixedSize(460, 160)
        progress_dlg.setWindowModality(Qt.ApplicationModal)
        apply_window_icon(progress_dlg)

        progress_lay = QVBoxLayout(progress_dlg)
        progress_lay.setContentsMargins(18, 16, 18, 16)
        progress_lay.setSpacing(10)

        lbl_progress_title = QLabel(I18nManager.tr("cp_progress_title"))
        lbl_progress_title.setObjectName("viewTitle")
        lbl_progress_title.setAlignment(Qt.AlignCenter)
        progress_lay.addWidget(lbl_progress_title)

        lbl_progress_status = QLabel(I18nManager.tr("cp_progress_status"))
        lbl_progress_status.setObjectName("subText")
        lbl_progress_status.setAlignment(Qt.AlignCenter)
        progress_lay.addWidget(lbl_progress_status)

        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(0)
        progress_lay.addWidget(progress_bar)
        progress_dlg.show()
        QApplication.processEvents()

        def update_progress(current, total):
            progress_bar.setMaximum(total)
            progress_bar.setValue(current)
            lbl_progress_status.setText(I18nManager.tr("cp_progress_step").format(current=current, total=total))
            QApplication.processEvents()

        organization = get_organization_metadata()

        ok, message = OrderFormPdfExporter.export_order_forms(
            csv_path=csv_file,
            template_pdf_path=pdf_file,
            output_pdf_path=output_path,
            operation_name=operation_name,
            org_name=organization["name"],
            org_iban=organization["iban"],
            layout_mode=layout_mode,
            references=references,
            progress_callback=update_progress,
        )

        progress_dlg.accept()

        if ok:
            try:
                documents_dir = SessionManager.get_path("documents")
                documents_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy(output_path, documents_dir / Path(output_path).name)
            except Exception as err:
                _log_ignored(err)

            if on_updated:
                on_updated()
            show_message(
                dlg,
                I18nManager.tr("cp_done_title"),
                I18nManager.tr("cp_done").format(message=message, name=Path(output_path).name),
                "success",
            )
            dlg.accept()
        else:
            show_message(dlg, I18nManager.tr("error"), message, "error")

    btn_gen.clicked.connect(generate_orders)

    dlg.exec()


# ---------------------------------------------------------------------------
# Payment matching, summary, closing
# ---------------------------------------------------------------------------
def match_payments(parent_widget, on_updated=None):
    """
    Match the unpaid orders with the income entries of the journal.

    An order is matched on its structured reference, or else on the customer name and the exact amount.
    A payment found by its reference with a different amount flags the order "amount to check".

    Args:
        parent_widget: widget the dialogs are attached to.
        on_updated: callback called when at least one payment has been matched.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("cp_match_title")):
        return

    campaigns_data = _get_campaigns_data(parent_widget)

    journal_data = read_session_json(JOURNAL_FILE, [])
    # An order keeps the id of the entry that paid it, so every entry needs one
    if assign_entry_ids(journal_data):
        write_session_json(JOURNAL_FILE, journal_data)

    paid_count, check_count = CampaignManager.match_payments(campaigns_data, journal_data)

    if paid_count or check_count:
        _save_campaigns(campaigns_data)
        if on_updated:
            on_updated()
        parts = []
        if paid_count:
            parts.append(I18nManager.tr("cp_match_done").format(count=paid_count))
        if check_count:
            parts.append(I18nManager.tr("cp_match_check").format(count=check_count))
        show_message(
            parent_widget,
            I18nManager.tr("cp_match_title"),
            "<br><br>".join(parts),
            "warning" if check_count else "success",
        )
    else:
        unpaid_count = sum(1 for order in campaigns_data if str(order.get("status", "")) not in PAID_STATUSES)
        income_count = sum(1 for entry in journal_data if to_money(entry.get("income")) > 0)
        show_message(
            parent_widget,
            I18nManager.tr("cp_match_title"),
            I18nManager.tr("cp_match_none").format(orders=unpaid_count, entries=income_count),
            "info",
        )


def show_supplier_summary(parent_widget):
    """
    Show the summary of a campaign to hand over to the supplier (number of orders, total, recipients).

    Args:
        parent_widget: widget the dialogs are attached to.
    """
    campaigns_data = _get_campaigns_data(parent_widget)
    if not campaigns_data:
        show_message(parent_widget, I18nManager.tr("supplier_summary"), I18nManager.tr("cp_summary_none"), "info")
        return

    names = _campaign_names(campaigns_data) or [I18nManager.tr("cp_default_campaign")]

    campaign_name = _ask_campaign(parent_widget, I18nManager.tr("supplier_summary"), I18nManager.tr("cp_summary_prompt"), names)
    if not campaign_name:
        return

    # Only the orders actually placed count (an amount of 0 means the form has not been handed back),
    # and only the paid ones are summed up: the others are listed apart.
    campaign_orders = [x for x in campaigns_data if str(x.get("campaign", "")).lower() == campaign_name.lower()]
    paid_orders, unpaid_orders = CampaignManager.split_orders(campaign_orders)
    if not paid_orders and not unpaid_orders:
        show_message(parent_widget, I18nManager.tr("supplier_summary"), I18nManager.tr("cp_summary_empty").format(name=campaign_name), "info")
        return

    slug = "".join(c if c.isalnum() else "_" for c in campaign_name).strip("_") or I18nManager.tr("cp_default_campaign")
    target_path = ask_file_path(
        parent_widget,
        I18nManager.tr("cp_summary_save"),
        I18nManager.tr("pdf_files_filter"),
        mode="save",
        default_name=I18nManager.tr("cp_summary_filename").format(slug=slug),
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".pdf"):
        target_path += ".pdf"

    try:
        PdfReportManager.generate_supplier_summary_pdf(paid_orders, unpaid_orders, campaign_name, get_organization_metadata(), target_path)
    except OSError as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("report_failed").format(error=err), "error")
        return

    show_message(parent_widget, I18nManager.tr("sr_pdf_done_title"), I18nManager.tr("sr_pdf_done").format(path=target_path), "success")


def close_campaign(parent_widget, on_updated=None):
    """
    Close a campaign definitively and attach a closing report to the matching journal entries.

    Args:
        parent_widget: widget the dialogs are attached to.
        on_updated: callback called once the campaign has been closed.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("cp_close_title")):
        return

    campaigns_data = _get_campaigns_data(parent_widget)

    names = _campaign_names(campaigns_data, active_only=True) or _campaign_names(campaigns_data)
    if not names:
        show_message(parent_widget, I18nManager.tr("cp_close_dialog_title"), I18nManager.tr("cp_close_none"), "info")
        return

    campaign_name = _ask_campaign(parent_widget, I18nManager.tr("cp_close_dialog_title"), I18nManager.tr("cp_close_prompt"), names)
    if not campaign_name:
        return

    orders = [x for x in campaigns_data if str(x.get("campaign", "")).lower() == campaign_name.lower()]
    summary = CampaignManager.summarize_closing(orders)
    if (summary["pending_count"] or summary["check_count"]) and not ask_confirmation(
        parent_widget,
        I18nManager.tr("cp_close_dialog_title"),
        I18nManager.tr("cp_close_unpaid").format(pending=summary["pending_count"], check=summary["check_count"]),
    ):
        return

    slug = campaign_name.replace(" ", "_").replace("'", "_")
    report_name = I18nManager.tr("cp_close_filename").format(slug=slug)

    target_path = ask_file_path(parent_widget, I18nManager.tr("cp_close_save"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=report_name)
    if not target_path:
        return

    if not target_path.lower().endswith(".pdf"):
        target_path += ".pdf"

    pdf_path = Path(target_path)

    # The report is attached to the entries of the campaign that have no document yet
    journal_data = read_session_json(JOURNAL_FILE, [])
    entries = [entry for entry in CampaignManager.find_campaign_entries(campaign_name, orders, journal_data) if not has_supporting_doc(entry)]
    first = min(entries, key=lambda entry: str(entry.get("number", ""))) if entries else {}

    try:
        paid_orders, _unpaid_orders = CampaignManager.split_orders(orders)
        PdfReportManager.generate_campaign_closing_pdf(campaign_name, summary, paid_orders, get_organization_metadata(), pdf_path)
        doc_name = copy_document(
            pdf_path,
            first.get("number", ""),
            first.get("counterparty") or campaign_name,
            SessionManager.get_path(DOCUMENTS_DIR),
        )
    except OSError as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("cp_close_failed").format(error=err), "error")
        return

    for entry in entries:
        entry["supporting_doc"] = doc_name
    if entries:
        write_session_json(JOURNAL_FILE, journal_data)

    for order in orders:
        order["closed"] = True
        order["campaign_status"] = CAMPAIGN_CLOSED
    _save_campaigns(campaigns_data)

    if on_updated:
        on_updated()

    show_message(
        parent_widget,
        I18nManager.tr("cp_closed_title"),
        I18nManager.tr("cp_closed_done").format(name=campaign_name, report=doc_name),
        "success",
    )


# ---------------------------------------------------------------------------
# Deletion
# ---------------------------------------------------------------------------
def delete_campaign_or_order(parent_widget, on_updated=None):
    """
    Delete the order selected in the table of the view, or a whole campaign.

    Args:
        parent_widget: widget the dialogs are attached to (the view exposing the orders table).
        on_updated: callback called once something has been deleted.
    """
    campaigns_data = _get_campaigns_data(parent_widget)
    if not campaigns_data:
        show_message(parent_widget, I18nManager.tr("cp_delete_title"), I18nManager.tr("cp_delete_none"), "info")
        return

    # The table of the view may be filtered: the row index refers to the displayed list.
    displayed = getattr(parent_widget, "filtered_campaigns_data", None)
    if not isinstance(displayed, list):
        displayed = campaigns_data

    selected_item = None
    orders_table = getattr(parent_widget, "material_table", None)
    if orders_table is not None:
        current_row = orders_table.currentRow()
        if 0 <= current_row < len(displayed):
            selected_item = displayed[current_row]

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cp_delete_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cp_delete_dialog')}")
    dlg.setMinimumHeight(340)
    dlg.resize(500, 340)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 16, 18, 16)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>{I18nManager.tr('cp_delete_dialog')}</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("cp_delete_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    btn_lay = QVBoxLayout()
    btn_lay.setSpacing(8)

    if selected_item:
        customer = selected_item.get("name", "—")
        btn_del_line = create_button(
            I18nManager.tr("cp_delete_order"),
            role="danger",
            icon="delete",
            tooltip=I18nManager.tr("cp_delete_order_tooltip").format(name=customer),
        )
    else:
        btn_del_line = create_button(
            I18nManager.tr("cp_delete_order"),
            role="secondary",
            icon="delete",
            tooltip=I18nManager.tr("cp_delete_order_none_tooltip"),
        )
        btn_del_line.setEnabled(False)

    btn_del_camp = create_button(I18nManager.tr("delete_campaign"), role="danger", icon="delete", tooltip=I18nManager.tr("cp_delete_campaign_tooltip"))
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close")

    btn_lay.addWidget(btn_del_line)
    btn_lay.addWidget(btn_del_camp)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    choice = [None]

    def on_del_line():
        choice[0] = "line"
        dlg.accept()

    def on_del_camp():
        choice[0] = "camp"
        dlg.accept()

    btn_del_line.clicked.connect(on_del_line)
    btn_del_camp.clicked.connect(on_del_camp)
    btn_cancel.clicked.connect(dlg.reject)

    if dlg.exec() != QDialog.Accepted:
        return

    if choice[0] == "line" and selected_item:
        if ask_confirmation(
            parent_widget,
            I18nManager.tr("cp_delete_confirm_title"),
            I18nManager.tr("cp_delete_order_confirm").format(name=selected_item.get("name")),
        ):
            campaigns_data.remove(selected_item)
            _save_campaigns(campaigns_data)
            if on_updated:
                on_updated()
            show_message(parent_widget, I18nManager.tr("cp_delete_title"), I18nManager.tr("cp_order_deleted"), "success")

    elif choice[0] == "camp":
        names = _campaign_names(campaigns_data) or [I18nManager.tr("cp_default_campaign")]

        campaign_name = _ask_campaign(
            parent_widget,
            I18nManager.tr("cp_delete_campaign_title"),
            I18nManager.tr("cp_delete_campaign_prompt"),
            names,
        )
        if (
            campaign_name
            and ask_confirmation(
                parent_widget,
                I18nManager.tr("cp_delete_campaign_confirm_title"),
                I18nManager.tr("cp_delete_campaign_confirm").format(name=campaign_name),
            )
        ):
            # In-place modification: the list is shared with the calling view
            campaigns_data[:] = [x for x in campaigns_data if str(x.get("campaign", "")).lower() != campaign_name.lower()]
            _save_campaigns(campaigns_data)
            if on_updated:
                on_updated()
            show_message(
                parent_widget,
                I18nManager.tr("cp_delete_campaign_done_title"),
                I18nManager.tr("cp_delete_campaign_done").format(name=campaign_name),
                "success",
            )


# ---------------------------------------------------------------------------
# Order forms added afterwards
# ---------------------------------------------------------------------------
def _slug(text) -> str:
    """Return a text reduced to letters, digits and underscores, usable in a file name."""
    return "".join(c if c.isalnum() else "_" for c in str(text)).strip("_") or I18nManager.tr("cp_default_campaign")


def _store_template(source_path: str, campaign_name: str) -> str:
    """
    Copy the background PDF of a campaign into the documents of the fiscal year.

    Args:
        source_path: path of the background PDF chosen by the user.
        campaign_name: name of the campaign the PDF belongs to.

    Returns:
        The name of the stored file, in the documents directory.

    Raises:
        OSError: when the file cannot be copied.
    """
    documents_dir = SessionManager.get_path(DOCUMENTS_DIR)
    documents_dir.mkdir(parents=True, exist_ok=True)
    name = f"order_template_{_slug(campaign_name)}{Path(source_path).suffix.lower()}"
    target = documents_dir / name
    if not (target.exists() and Path(source_path).resolve() == target.resolve()):
        shutil.copy(source_path, target)
    return name


def _template_fields(campaigns_data: list, campaign_name: str) -> dict:
    """Return the stored background PDF and layout of a campaign (empty when none of its orders has them)."""
    for order in campaigns_data:
        if str(order.get("campaign", "")).lower() == campaign_name.lower() and order.get("template_file") and order.get("layout_mode"):
            return {"template_file": order["template_file"], "layout_mode": order["layout_mode"]}
    return {}


def _ask_layout(parent_widget) -> int | None:
    """
    Ask the user to pick the page layout of the order forms.

    Args:
        parent_widget: widget the dialog is attached to.

    Returns:
        The layout mode (1, 2 or 3), or None when the dialog is cancelled.
    """
    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cp_layout_title"), min_width=520)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    label = QLabel(I18nManager.tr("cp_layout_prompt"))
    label.setWordWrap(True)
    lay.addWidget(label)

    combo = QComboBox()
    for mode, key in ((1, "ms_layout_model_1"), (2, "ms_layout_model_2"), (3, "ms_layout_model_3")):
        combo.addItem(I18nManager.tr(key), mode)
    lay.addWidget(combo)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("validate"), role="primary", icon="save", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)
    btn_lay.addWidget(btn_ok, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    if dlg.exec() != QDialog.Accepted:
        return None
    return int(combo.currentData())


def _resolve_template(parent_widget, campaigns_data: list, campaign_name: str) -> tuple[Path, int] | None:
    """
    Return the background PDF and the layout of a campaign, asking the user when they are not stored.

    A background PDF chosen by the user is kept in the fiscal year and registered in the orders of the campaign.

    Args:
        parent_widget: widget the dialogs are attached to.
        campaigns_data: orders of the fiscal year (modified in place when the template is asked).
        campaign_name: name of the campaign.

    Returns:
        A tuple ``(pdf_path, layout_mode)``, or None when the user cancels or the PDF cannot be kept.
    """
    documents_dir = SessionManager.get_path(DOCUMENTS_DIR)
    fields = _template_fields(campaigns_data, campaign_name)
    if fields and (documents_dir / fields["template_file"]).exists():
        return documents_dir / fields["template_file"], int(fields["layout_mode"])

    show_message(parent_widget, I18nManager.tr("cp_add_title"), I18nManager.tr("cp_template_missing"), "info")
    selected = ask_file_path(
        parent_widget,
        I18nManager.tr("cp_wizard_pick_pdf"),
        I18nManager.tr("cp_wizard_pdf_filter"),
        mode="open",
    )
    if not selected:
        return None
    layout_mode = _ask_layout(parent_widget)
    if layout_mode is None:
        return None

    try:
        name = _store_template(selected, campaign_name)
    except OSError as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("da_archive_failed").format(error=err), "error")
        return None

    for order in campaigns_data:
        if str(order.get("campaign", "")).lower() == campaign_name.lower():
            order["template_file"] = name
            order["layout_mode"] = layout_mode
    _save_campaigns(campaigns_data)
    return documents_dir / name, layout_mode


def _save_blank_form(parent_widget, order: dict):
    """Generate the order form of an order without quantities, with the layout and the background of its campaign."""
    campaigns_data = _get_campaigns_data(parent_widget)
    resolved = _resolve_template(parent_widget, campaigns_data, str(order.get("campaign", "")))
    if resolved is None:
        return
    template_path, layout_mode = resolved

    target_path = ask_file_path(
        parent_widget,
        I18nManager.tr("cp_add_form_save"),
        I18nManager.tr("pdf_files_filter"),
        mode="save",
        default_name=I18nManager.tr("cp_add_form_filename").format(slug=_slug(order.get("name", ""))),
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".pdf"):
        target_path += ".pdf"

    organization = get_organization_metadata()
    ok, message = OrderFormPdfExporter.export_order_forms(
        csv_path=None,
        template_pdf_path=str(template_path),
        output_pdf_path=target_path,
        operation_name=str(order.get("campaign", "")),
        org_name=organization["name"],
        org_iban=organization["iban"],
        layout_mode=layout_mode,
        references=[order["structured_reference"]],
        recipients=[[str(order.get("name", ""))]],
    )
    if not ok:
        show_message(parent_widget, I18nManager.tr("error"), message, "error")
        return

    try:
        documents_dir = SessionManager.get_path(DOCUMENTS_DIR)
        documents_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(target_path, documents_dir / Path(target_path).name)
    except Exception as err:
        _log_ignored(err)

    show_message(
        parent_widget,
        I18nManager.tr("cp_done_title"),
        I18nManager.tr("cp_done").format(message=message, name=Path(target_path).name),
        "success",
    )


def _save_payment_page(parent_widget, order: dict):
    """Ask where to save the one-page payment sheet of an order, then write it."""
    slug = "".join(c if c.isalnum() else "_" for c in str(order.get("name", ""))).strip("_") or I18nManager.tr("cp_default_campaign")
    target_path = ask_file_path(
        parent_widget,
        I18nManager.tr("pq_save_dialog"),
        I18nManager.tr("pdf_files_filter"),
        mode="save",
        default_name=I18nManager.tr("pq_pdf_filename").format(slug=slug),
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".pdf"):
        target_path += ".pdf"

    try:
        OrderFormPdfExporter.export_payment_page(target_path, str(order.get("name", "")), order["structured_reference"], float(order["amount"]))
    except OSError as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("report_failed").format(error=err), "error")
        return

    try:
        documents_dir = SessionManager.get_path(DOCUMENTS_DIR)
        documents_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(target_path, documents_dir / Path(target_path).name)
    except Exception as err:
        _log_ignored(err)

    show_message(parent_widget, I18nManager.tr("sr_pdf_done_title"), I18nManager.tr("sr_pdf_done").format(path=target_path), "success")


def add_order(parent_widget, on_updated=None):
    """
    Add an order form afterwards to a running campaign (a forgotten participant, a leftover sold on delivery day).

    The order gets its own structured reference. When quantities are entered, the SEPA QR code of the payment is
    shown; on a complete fiscal year, a one-page payment sheet can also be saved as a PDF, while a nomad file only
    shows the QR code. When no quantity is entered, the order is created at 0 and a blank order form is generated
    with the background PDF and the layout of the campaign.

    Args:
        parent_widget: widget the dialogs are attached to.
        on_updated: callback called once the order has been registered.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("cp_add_title")):
        return

    campaigns_data = _get_campaigns_data(parent_widget)
    names = _campaign_names(campaigns_data, active_only=True)
    if not names:
        show_message(parent_widget, I18nManager.tr("cp_add_title"), I18nManager.tr("cp_add_none"), "info")
        return

    campaign_name = _ask_campaign(parent_widget, I18nManager.tr("cp_add_title"), I18nManager.tr("cp_add_prompt"), names)
    if not campaign_name:
        return

    template = next(order for order in campaigns_data if str(order.get("campaign", "")) == campaign_name and not order.get("closed"))
    catalog = template.get("catalog") or {}

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cp_add_dialog"), min_width=460)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cp_add_header").format(campaign=campaign_name))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    hint = QLabel(I18nManager.tr("cp_add_hint"))
    hint.setObjectName("subText")
    hint.setWordWrap(True)
    lay.addWidget(hint)

    form = QFormLayout()
    txt_name = QLineEdit()
    form.addRow(I18nManager.tr("cp_edit_name"), txt_name)
    lbl_total = QLabel()
    spins = {}
    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.0, 100000.0)
    spn_amount.setSuffix(" €")
    if catalog:
        spins = _add_quantity_fields(form, {"catalog": catalog, "items": {}}, lbl_total)
    else:
        form.addRow(I18nManager.tr("cp_edit_amount"), spn_amount)
    lay.addLayout(form)
    if spins:
        lay.addWidget(lbl_total)

    created = []

    def save_order():
        name = txt_name.text().strip()
        if not name:
            show_message(dlg, I18nManager.tr("cp_wizard_info_required"), I18nManager.tr("cp_add_name_required"), "warning")
            return
        quantities = _read_quantities(spins) if spins else {}
        amount = float(CampaignManager.compute_total(catalog, quantities)) if spins else float(spn_amount.value())
        is_blank = amount <= 0
        # A blank form needs the background PDF of the campaign: make sure it is available before creating the order
        if is_blank and _resolve_template(dlg, campaigns_data, campaign_name) is None:
            return
        try:
            reference = next_structured_reference()
        except ValueError:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("nm_vcs_exhausted"), "error")
            return

        order = {
            "date": datetime.date.today().strftime("%Y-%m-%d"),
            "name": name,
            "campaign": campaign_name,
            "category": template.get("category", ""),
            "amount": amount,
            "structured_reference": reference,
            "form_status": ORDER_PENDING if is_blank else FORM_DONE,
            "status": ORDER_PENDING,
            "items": quantities,
            "catalog": catalog,
        }
        order.update(_template_fields(campaigns_data, campaign_name))
        campaigns_data.append(order)
        _save_campaigns(campaigns_data)
        created.append(order)
        dlg.accept()

    btn_lay = QHBoxLayout()
    btn_save = create_button(I18nManager.tr("validate"), role="primary", icon="save", tooltip=I18nManager.tr("cp_add_save_tooltip"), on_click=save_order)
    btn_close = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_close, 1)
    lay.addLayout(btn_lay)

    txt_name.setFocus()
    if dlg.exec() != QDialog.Accepted or not created:
        return

    order = created[0]
    if on_updated:
        on_updated()
    # Without quantities there is nothing to pay yet: the participant gets a blank order form to fill in
    if float(order["amount"]) <= 0:
        _save_blank_form(parent_widget, order)
        return
    # A nomad file only shows the QR code: the payment sheet PDF is made from the complete fiscal year
    on_save_pdf = None if NomadManager.is_partial() else (lambda payment_dlg: _save_payment_page(payment_dlg, order))
    show_payment_qr(parent_widget, order["amount"], order["structured_reference"], label=order["name"], on_save_pdf=on_save_pdf)
