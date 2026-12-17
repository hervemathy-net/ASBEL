"""
Counter View — ASB€L
Real-time cash counter and direct sales module.
Supports 2 counter formulas:
 1) Formula A: tickets / refreshment bar (ultra-fast mode: free cash amount and SEPA QR code)
 2) Formula B: products / market (item catalogue and detailed sales)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import html

from core.managers.counter import CounterManager
from core.managers.i18n import I18nManager
from core.managers.nomad import NomadManager
from core.utils.filenames import COUNTER_SESSION_FILE, COUNTER_TICKETS_FILE
from core.utils.formatters import format_euro
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.counter_dialogs import (
    PAYMENT_CASH,
    TICKET_COLLECTED,
    close_counter,
    collect_payment,
    delete_counter,
    get_payment_mode_label,
    get_ticket_status_label,
    open_counter,
    reconcile_counter,
)
from ui.dialogs.detail_dialogs import show_entry_details
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.dialogs.nomad_dialogs import export_nomad, merge_nomad
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import QFrame, QLabel, QVBoxLayout


class CounterView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.counter_data = []
        self.session_config = {
            "event_name": "",
            "formula": "tickets",  # 'tickets' or 'products'
            "initial_float": 100.0,
            "ticket_values": [],  # values of the tickets sold (formula 'tickets')
            "products": [],  # products entered during the session (formula 'products')
            "status": "closed",  # 'open' or 'closed'
        }
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        self.subtitle_label = QLabel()
        act_lay.addWidget(self.subtitle_label)

        self.lbl_session_info = QLabel()
        self.lbl_session_info.setWordWrap(True)
        act_lay.addWidget(self.lbl_session_info)

        self.open_button = create_button(I18nManager.tr("open_counter"), role="secondary", icon="counter", on_click=self._open_counter_action)
        self.sale_button = create_button(I18nManager.tr("direct_sale"), role="secondary", icon="cash", on_click=self._collect_payment_action)
        self.close_button = create_button(I18nManager.tr("counter_close"), role="secondary", icon="refresh", on_click=self._close_counter_action)
        self.reconcile_button = create_button(I18nManager.tr("reconcile_payments"), role="secondary", icon="search", on_click=self._reconcile_counter_action)
        self.delete_button = create_button(I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._delete_counter_action)
        self.export_button = create_button(I18nManager.tr("nomad_export"), role="secondary", icon="export", on_click=self._export_counter_action)
        self.merge_button = create_button(I18nManager.tr("nomad_merge"), role="secondary", icon="import", on_click=self._merge_counter_action)
        buttons = [
            self.open_button,
            self.sale_button,
            self.close_button,
            self.reconcile_button,
            self.delete_button,
            self.export_button,
            self.merge_button,
        ]
        act_lay.addWidget(ResponsiveGrid(buttons, parent=act_frame))
        self.content_layout.addWidget(act_frame)

        self.material_table = MaterialTable(self._get_headers())
        tbl_w = self.material_table.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the tickets table."""
        keys = ("ct_col_ticket", "ct_col_datetime", "ct_col_description", "ct_col_mode", "col_amount", "ct_col_status")
        return [I18nManager.tr(key) for key in keys]

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("counter"))
        self.subtitle_label.setText(I18nManager.tr("ct_subtitle"))

        buttons = (
            (self.open_button, "open_counter", "ct_open_tooltip"),
            (self.sale_button, "direct_sale", "ct_sale_tooltip"),
            (self.close_button, "counter_close", "ct_close_tooltip"),
            (self.reconcile_button, "reconcile_payments", "ct_reconcile_tooltip"),
            (self.delete_button, "delete", "ct_delete_tooltip"),
            (self.export_button, "nomad_export", "nm_export_tooltip"),
            (self.merge_button, "nomad_merge", "nm_merge_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            button.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _on_cell_double_clicked(self, row, col):
        if not self.counter_data or row < 0 or row >= len(self.counter_data):
            return
        ticket = self.counter_data[row]
        show_entry_details(self, ticket, sheet_type="sale", on_delete=self._delete_ticket)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _delete_ticket(self, ticket):
        if ticket in self.counter_data:
            self.counter_data.remove(ticket)
            self._save_counter()
            self.refresh_data()
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("ct_ticket_deleted"), "success")

    def _save_counter(self):
        write_session_json(COUNTER_SESSION_FILE, self.session_config)
        write_session_json(COUNTER_TICKETS_FILE, self.counter_data)

    def refresh_data(self):
        self.retranslate_ui()

        # Exporting and merging belong to the fiscal year, not to a nomad file
        is_main = not NomadManager.is_partial()
        self.export_button.setEnabled(is_main)
        self.merge_button.setEnabled(is_main)
        # The journal only exists in the fiscal year
        self.reconcile_button.setEnabled(is_main)
        # The closing belongs to the fiscal year: a nomad file only registers sales
        self.close_button.setEnabled(is_main)
        if not is_main:
            self.close_button.setToolTip(I18nManager.tr("cd_close_nomad"))

        session = read_session_json(COUNTER_SESSION_FILE, None)
        if isinstance(session, dict):
            self.session_config = session
        tickets = read_session_json(COUNTER_TICKETS_FILE, [])
        self.counter_data = tickets if isinstance(tickets, list) else []

        status = self.session_config.get("status", "closed")
        event_name = self.session_config.get("event_name", "")

        closing = self.session_config.get("closing")
        if status == "closed" and event_name and isinstance(closing, dict):
            is_pending = CounterManager.has_pending(self.session_config, self.counter_data)
            closed_text = I18nManager.tr("ct_closed_pending" if is_pending else "ct_closed_done").format(
                event=html.escape(str(event_name)), date=closing.get("closed_on", ""), button=I18nManager.tr("reconcile_payments")
            )
            self.lbl_session_info.setText(f"<b>{I18nManager.tr('ct_status_title')}</b> {closed_text}")
        elif status == "closed" or not event_name:
            status_title = I18nManager.tr("ct_status_title")
            closed_hint = I18nManager.tr("ct_closed_hint").format(button=I18nManager.tr("open_counter"))
            self.lbl_session_info.setText(f"<b>{status_title}</b> <font color='{ThemeManager.get_color_hex('subtext')}'><i>{closed_hint}</i></font>")
        else:
            if self.session_config.get("formula") == "tickets":
                formula_text = I18nManager.tr("ct_formula_tickets")
            else:
                formula_text = I18nManager.tr("ct_formula_products")
            float_text = format_euro(self.session_config.get("initial_float", 100.0))
            session_label = I18nManager.tr("ct_session_active")
            formula_label = I18nManager.tr("ct_formula_label")
            float_label = I18nManager.tr("ct_float_label")
            self.lbl_session_info.setText(
                f"<b>{session_label}</b> <font color='{ThemeManager.get_color_hex('success')}'>{html.escape(str(event_name))}</font>&nbsp;|&nbsp; "
                f"<b>{formula_label}</b> {formula_text}&nbsp;|&nbsp; "
                f"<b>{float_label}</b> <b>{float_text}</b>"
            )

        if self.counter_data:
            rows = []
            for index, ticket in enumerate(self.counter_data):
                ticket_item = TableManager.format_cell_item(ticket.get("ticket_id", f"TK-{index + 1:03d}"), align="center")
                time_item = TableManager.format_cell_item(ticket.get("timestamp", "—"), align="center")
                detail_item = TableManager.format_cell_item(ticket.get("detail", I18nManager.tr("ct_default_detail")))
                mode_item = TableManager.format_cell_item(get_payment_mode_label(str(ticket.get("mode", PAYMENT_CASH))), align="center")
                total_item = TableManager.format_amount_item(ticket.get("total", 0))
                status_item = TableManager.format_status_item(get_ticket_status_label(str(ticket.get("status", TICKET_COLLECTED))), align="center")
                rows.append([ticket_item, time_item, detail_item, mode_item, total_item, status_item])
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("ct_empty_table"))

    def _open_counter_action(self):
        if not require_fiscal_year(self, I18nManager.tr("ct_open_title")):
            return
        open_counter(self, on_updated=self.refresh_data)

    def _collect_payment_action(self):
        if not require_fiscal_year(self, I18nManager.tr("ct_sale_title")):
            return
        collect_payment(self, on_updated=self.refresh_data)

    def _close_counter_action(self):
        if not require_fiscal_year(self, I18nManager.tr("ct_close_title")):
            return
        close_counter(self)
        self.refresh_data()

    def _reconcile_counter_action(self):
        reconcile_counter(self, on_updated=self.refresh_data)

    def _delete_counter_action(self):
        delete_counter(self, on_updated=self.refresh_data)

    def _export_counter_action(self):
        export_nomad(self)

    def _merge_counter_action(self):
        merge_nomad(self, on_updated=self.refresh_data)
