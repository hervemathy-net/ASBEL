"""
Campaigns View — ASB€L
Sales campaigns and batch pre-orders, with a structured catalogue and a unique structured reference.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from core.managers.nomad import NomadManager
from core.models.campaign import ORDER_PAID_TRANSFER, ORDER_PENDING, PAID_STATUSES
from core.utils.filenames import CAMPAIGNS_FILE
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.campaign_dialogs import (
    add_order,
    close_campaign,
    delete_campaign_or_order,
    edit_order,
    get_order_status_label,
    get_payment_label,
    launch_campaign,
    match_payments,
    record_form_return,
    show_supplier_summary,
)
from ui.dialogs.detail_dialogs import show_entry_details
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.dialogs.nomad_dialogs import export_nomad, merge_nomad
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
)


class CampaignsView(BaseResponsiveView):
    """List of the campaign orders, with the campaign actions (launch, matching, closing, nomad export)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.campaigns_data = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        self.subtitle_label = QLabel()
        actions_layout.addWidget(self.subtitle_label)

        self.launch_button = create_button(I18nManager.tr("launch_campaign"), role="secondary", icon="campaign", on_click=self._launch_campaign_action)
        self.add_button = create_button(I18nManager.tr("cp_add_order"), role="secondary", icon="add", on_click=self._add_order_action)
        self.match_button = create_button(I18nManager.tr("reconcile_payments"), role="secondary", icon="refresh", on_click=self._match_payments_action)
        self.summary_button = create_button(I18nManager.tr("supplier_summary"), role="secondary", icon="reports", on_click=self._supplier_summary_action)
        self.close_button = create_button(I18nManager.tr("close_campaign"), role="secondary", icon="lock", on_click=self._close_campaign_action)
        self.delete_button = create_button(I18nManager.tr("delete_campaign"), role="secondary", icon="delete", on_click=self._delete_campaign_action)
        self.export_button = create_button(I18nManager.tr("nomad_export"), role="secondary", icon="export", on_click=self._export_campaign_action)
        self.merge_button = create_button(I18nManager.tr("nomad_merge"), role="secondary", icon="import", on_click=self._merge_campaign_action)

        buttons = [
            self.launch_button,
            self.add_button,
            self.match_button,
            self.summary_button,
            self.close_button,
            self.delete_button,
            self.export_button,
            self.merge_button,
        ]
        actions_layout.addWidget(ResponsiveGrid(buttons, parent=actions_frame))
        self.content_layout.addWidget(actions_frame)

        # Filter bar on the campaign status
        filter_frame = QFrame()
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(4, 2, 4, 2)
        filter_layout.setSpacing(8)

        self.filter_label = QLabel()
        self.combo_status_filter = QComboBox()
        self.combo_status_filter.addItems(self._get_filter_labels())
        self.combo_status_filter.currentIndexChanged.connect(lambda _: self.refresh_data())

        filter_layout.addWidget(self.filter_label)
        filter_layout.addWidget(self.combo_status_filter, 1)
        self.content_layout.addWidget(filter_frame)

        self.material_table = MaterialTable(self._get_headers())
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the orders table."""
        keys = ("col_date", "cp_col_client", "col_reason", "col_amount", "cp_col_form", "cp_col_payment")
        return [I18nManager.tr(key) for key in keys]

    def _get_filter_labels(self) -> list[str]:
        """Return the translated entries of the status filter."""
        return [I18nManager.tr(key) for key in ("cp_filter_active", "cp_filter_closed", "cp_filter_all")]

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("campaigns"))
        self.subtitle_label.setText(I18nManager.tr("cp_subtitle"))
        self.filter_label.setText(I18nManager.tr("cp_filter_label"))

        buttons = (
            (self.launch_button, "launch_campaign", "cp_launch_tooltip"),
            (self.add_button, "cp_add_order", "cp_add_order_tooltip"),
            (self.match_button, "reconcile_payments", None),
            (self.summary_button, "supplier_summary", "cp_summary_tooltip"),
            (self.close_button, "close_campaign", None),
            (self.delete_button, "delete_campaign", "cp_delete_tooltip"),
            (self.export_button, "nomad_export", "nm_export_tooltip"),
            (self.merge_button, "nomad_merge", "nm_merge_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            if tooltip_key:
                button.setToolTip(I18nManager.tr(tooltip_key))

        # setItemText does not emit currentIndexChanged, so no refresh loop is triggered.
        for index, label in enumerate(self._get_filter_labels()):
            self.combo_status_filter.setItemText(index, label)

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _update_buttons(self):
        """Limit a nomad file to the encoding of order forms: payments, closing and exports belong to the fiscal year."""
        is_main = not NomadManager.is_partial()
        for button in (
            self.launch_button,
            self.match_button,
            self.summary_button,
            self.close_button,
            self.delete_button,
            self.export_button,
            self.merge_button,
        ):
            button.setEnabled(is_main)

    def _on_cell_double_clicked(self, row, col):
        source = getattr(self, "filtered_campaigns_data", self.campaigns_data)
        if not source or row < 0 or row >= len(source):
            return
        order = source[row]

        if col == 3:  # Double click on the amount opens the order editor
            edit_order(self, order, all_campaigns=self.campaigns_data, on_updated=self._on_order_updated)
            return
        elif col == 4:  # Double click on the order form records its return, with the amount
            record_form_return(self, order, on_updated=self._on_order_updated)
            return
        elif col == 5:  # Toggle the payment status (an amount to check is accepted as paid)
            if NomadManager.is_partial():  # The payment belongs to the fiscal year, not to a nomad file
                return
            is_paid = order.get("status", ORDER_PENDING) in PAID_STATUSES
            order["status"] = ORDER_PENDING if is_paid else ORDER_PAID_TRANSFER
            order.pop("received_amount", None)
            self._save_campaigns()
            self.refresh_data()
            return

        show_entry_details(self, order, sheet_type="sale", on_delete=self._delete_order)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _on_order_updated(self):
        self._save_campaigns()
        self.refresh_data()

    def _delete_order(self, order):
        if order in self.campaigns_data:
            self.campaigns_data.remove(order)
            self._save_campaigns()
            self.refresh_data()
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("cp_order_deleted"), "success")

    def _save_campaigns(self):
        write_session_json(CAMPAIGNS_FILE, self.campaigns_data)

    def refresh_data(self):
        """Reload the orders from the session and refill the table according to the status filter."""
        self.retranslate_ui()
        self._update_buttons()

        data = read_session_json(CAMPAIGNS_FILE, [])
        self.campaigns_data = data

        filter_index = self.combo_status_filter.currentIndex() if hasattr(self, "combo_status_filter") else 0
        if filter_index == 0:
            visible_data = [order for order in data if not order.get("closed")]
        elif filter_index == 1:
            visible_data = [order for order in data if order.get("closed")]
        else:
            visible_data = data

        self.filtered_campaigns_data = visible_data

        if visible_data:
            rows = []
            for order in visible_data:
                status_text = get_payment_label(order)
                if order.get("closed"):
                    status_text += f" ({I18nManager.tr('cp_closed')})"
                rows.append(
                    [
                        TableManager.format_cell_item(order.get("date", "—"), align="center"),
                        TableManager.format_cell_item(str(order.get("name", "—"))),
                        TableManager.format_cell_item(order.get("campaign", "—")),
                        TableManager.format_amount_item(order.get("amount", 0)),
                        TableManager.format_status_item(get_order_status_label(str(order.get("form_status", ORDER_PENDING))), align="center"),
                        TableManager.format_status_item(status_text, align="center"),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            empty_keys = ("cp_empty_active", "cp_empty_closed", "cp_empty_all")
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr(empty_keys[filter_index]))

    def _launch_campaign_action(self):
        if not require_fiscal_year(self, I18nManager.tr("cp_launch_title")):
            return
        launch_campaign(self, on_updated=self.refresh_data)

    def _match_payments_action(self):
        if not require_fiscal_year(self, I18nManager.tr("cp_match_title")):
            return
        match_payments(self, on_updated=self.refresh_data)

    def _supplier_summary_action(self):
        show_supplier_summary(self)

    def _close_campaign_action(self):
        if not require_fiscal_year(self, I18nManager.tr("cp_close_title")):
            return
        close_campaign(self, on_updated=self.refresh_data)

    def _delete_campaign_action(self):
        delete_campaign_or_order(self, on_updated=self.refresh_data)

    def _add_order_action(self):
        add_order(self, on_updated=self.refresh_data)

    def _export_campaign_action(self):
        export_nomad(self)

    def _merge_campaign_action(self):
        merge_nomad(self, on_updated=self.refresh_data)
