"""
Campaigns View — ASB€L v0.7.64
Sales campaigns and batch pre-orders, with a structured catalogue and a unique structured reference.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from core.utils.filenames import CAMPAIGN_SALES_FILE, CAMPAIGNS_FILE
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.campaign_dialogs import (
    close_campaign,
    delete_campaign_or_order,
    edit_order,
    export_campaign,
    launch_campaign,
    match_payments,
    merge_campaign,
    show_supplier_summary,
)
from ui.dialogs.detail_dialogs import show_entry_details
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.managers.icons import get_hd_action_icon
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class CampaignsView(BaseResponsiveView):
    """List of the campaign orders, with the campaign actions (launch, matching, closing, nomad export)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.campaigns_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Campagnes de Vente et Précommandes")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        subtitle = QLabel("<b>Gestion des Campagnes de Vente, Bons de Commande et Rapprochements :</b>")
        actions_layout.addWidget(subtitle)

        btn_launch = QPushButton(I18nManager.tr("launch_campaign"))
        btn_launch.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("campaign")
        if icon:
            btn_launch.setIcon(icon)
        btn_match = QPushButton(I18nManager.tr("reconcile_payments"))
        btn_match.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("refresh")
        if icon:
            btn_match.setIcon(icon)
        btn_summary = QPushButton(I18nManager.tr("supplier_summary"))
        btn_summary.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("reports")
        if icon:
            btn_summary.setIcon(icon)
        btn_close = QPushButton(I18nManager.tr("close_campaign"))
        btn_close.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("lock")
        if icon:
            btn_close.setIcon(icon)
        btn_delete = QPushButton(I18nManager.tr("delete_campaign"))
        btn_delete.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("delete")
        if icon:
            btn_delete.setIcon(icon)
        btn_export = QPushButton(I18nManager.tr("nomad_export"))
        btn_export.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("export")
        if icon:
            btn_export.setIcon(icon)
        btn_merge = QPushButton(I18nManager.tr("nomad_merge"))
        btn_merge.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("import")
        if icon:
            btn_merge.setIcon(icon)

        btn_launch.clicked.connect(self._launch_campaign_action)
        btn_match.clicked.connect(self._match_payments_action)
        btn_summary.clicked.connect(self._supplier_summary_action)
        btn_close.clicked.connect(self._close_campaign_action)
        btn_delete.clicked.connect(self._delete_campaign_action)
        btn_export.clicked.connect(self._export_campaign_action)
        btn_merge.clicked.connect(self._merge_campaign_action)

        grid = ResponsiveGrid([btn_launch, btn_match, btn_summary, btn_close, btn_delete, btn_export, btn_merge], actions_frame)
        actions_layout.addWidget(grid)
        self.content_layout.addWidget(actions_frame)

        # Filter bar on the campaign status
        filter_frame = QFrame()
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(4, 2, 4, 2)
        filter_layout.setSpacing(8)

        filter_label = QLabel("<b>Affichage des Campagnes :</b>")
        self.combo_status_filter = QComboBox()
        self.combo_status_filter.addItems(["Campagnes Actives (En cours)", "Campagnes Clôturées (Archivées)", "Toutes les Campagnes"])
        self.combo_status_filter.currentIndexChanged.connect(lambda _: self.refresh_data())

        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.combo_status_filter, 1)
        self.content_layout.addWidget(filter_frame)

        self.mat_tbl = MaterialTable(["Référence", "Date", "Client / Contact", "Motif", "Montant (€)", "Bon Rendu", "Statut Paiement"])
        table_widget = self.mat_tbl.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        source = getattr(self, "filtered_campaigns_data", self.campaigns_data)
        if not source or row < 0 or row >= len(source):
            return
        order = source[row]

        if col in (4, 5):  # Double click on the amount or the order form opens the order editor
            edit_order(self, order, all_campaigns=self.campaigns_data, on_updated=self._on_order_updated)
            return
        elif col == 6:  # Toggle the payment status
            current = order.get("status", "En attente")
            order["status"] = "Payé (Virement)" if "En attente" in current else "En attente"
            self._save_campaigns()
            self.refresh_data()
            return

        show_entry_details(self, order, sheet_type="sale", on_delete=self._delete_order)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _on_order_updated(self):
        self._save_campaigns()
        self.refresh_data()

    def _delete_order(self, order):
        if order in self.campaigns_data:
            self.campaigns_data.remove(order)
            self._save_campaigns()
            self.refresh_data()
            show_message(self, "Suppression", "La commande a été supprimée avec succès.", "success")

    def _save_campaigns(self):
        write_session_json(CAMPAIGNS_FILE, self.campaigns_data)

    def refresh_data(self):
        """Reload the orders from the session and refill the table according to the status filter."""
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("campaigns"))

        data = read_session_json(CAMPAIGNS_FILE)
        if data is None:
            data = read_session_json(CAMPAIGN_SALES_FILE, [])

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
                client_text = str(order.get("name", "—"))
                if order.get("classe"):
                    client_text += f" ({order.get('classe')})"
                status_text = str(order.get("status", "En attente"))
                if order.get("closed"):
                    status_text += " (Clôturée)"
                rows.append(
                    [
                        TableManager.format_cell_item(order.get("ref", "—"), align="center"),
                        TableManager.format_cell_item(order.get("date", "—"), align="center"),
                        TableManager.format_cell_item(client_text),
                        TableManager.format_cell_item(order.get("campaign", "—")),
                        TableManager.format_amount_item(order.get("amount", 0)),
                        TableManager.format_status_item(order.get("form_status", "En attente"), align="center"),
                        TableManager.format_status_item(status_text, align="center"),
                    ]
                )
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            empty_message = (
                "Aucune campagne active. Clôturez vos précommandes ou basculez le filtre sur 'Toutes'."
                if filter_index == 0
                else ("Aucune campagne clôturée." if filter_index == 1 else "Aucune campagne enregistrée.")
            )
            TableManager.populate_table(self.mat_tbl, [], empty_message=empty_message)

    def _launch_campaign_action(self):
        if not require_fiscal_year(self, "Lancement d'une Campagne de Précommandes"):
            return
        launch_campaign(self, on_updated=self.refresh_data)

    def _match_payments_action(self):
        if not require_fiscal_year(self, "Rapprochement bancaire VCS"):
            return
        match_payments(self, on_updated=self.refresh_data)

    def _supplier_summary_action(self):
        show_supplier_summary(self)

    def _close_campaign_action(self):
        if not require_fiscal_year(self, "Clôture d'opération"):
            return
        close_campaign(self, on_updated=self.refresh_data)

    def _delete_campaign_action(self):
        delete_campaign_or_order(self, on_updated=self.refresh_data)

    def _export_campaign_action(self):
        export_campaign(self)

    def _merge_campaign_action(self):
        merge_campaign(self, on_updated=self.refresh_data)
