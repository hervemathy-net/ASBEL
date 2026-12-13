"""
Counter View — ASB€L v0.7.64
Real-time cash counter and direct sales module.
Supports 2 counter formulas:
 1) Formula A: tickets / refreshment bar (ultra-fast mode: free cash amount and SEPA QR code)
 2) Formula B: products / market (item catalogue and detailed sales)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import html
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from core.managers.i18n import I18nManager
from core.utils.filenames import COUNTER_SESSION_FILE, COUNTER_TICKETS_FILE
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.counter_dialogs import (
    close_counter,
    collect_payment,
    delete_counter,
    export_counter,
    merge_counter,
    open_counter,
)
from ui.dialogs.detail_dialogs import show_entry_details
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import QFrame, QLabel, QVBoxLayout


def _format_eur(value) -> str:
    """Format an amount in euros (Decimal, 2 decimals, ROUND_HALF_UP): 1 234,50 €."""
    try:
        amount = Decimal(str(value if value not in (None, "") else 0))
        amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        amount = Decimal("0.00")
    return f"{amount:,.2f} €".replace(",", " ").replace(".", ",")


class CounterView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.counter_data = []
        self.session_config = {
            "event_name": "",
            "formula": "tickets",  # 'tickets' or 'products'
            "initial_float": 100.0,
            "status": "closed",  # 'open' or 'closed'
        }
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Comptoir Caisse et Ventes Directes")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        self.lbl_session_info = QLabel("<b>Gestion du Comptoir Caisse, Encaissements Directs et Clôture :</b>")
        self.lbl_session_info.setWordWrap(True)
        act_lay.addWidget(self.lbl_session_info)

        buttons = [
            create_button(I18nManager.tr("open_counter"), role="secondary", icon="counter", on_click=self._open_counter_action),
            create_button(I18nManager.tr("direct_sale"), role="secondary", icon="cash", on_click=self._collect_payment_action),
            create_button(I18nManager.tr("counter_close"), role="secondary", icon="refresh", on_click=self._close_counter_action),
            create_button(I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._delete_counter_action),
            create_button(I18nManager.tr("nomad_export"), role="secondary", icon="export", on_click=self._export_counter_action),
            create_button(I18nManager.tr("nomad_merge"), role="secondary", icon="import", on_click=self._merge_counter_action),
        ]
        act_lay.addWidget(ResponsiveGrid(buttons, act_frame))
        self.content_layout.addWidget(act_frame)

        self.mat_tbl = MaterialTable(["N° Ticket", "Date / Heure", "Description / Article", "Mode Encaissement", "Montant (€)", "Statut Caisse"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.counter_data or row < 0 or row >= len(self.counter_data):
            return
        ticket = self.counter_data[row]
        show_entry_details(self, ticket, sheet_type="vente", on_delete=self._delete_ticket)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _delete_ticket(self, ticket):
        if ticket in self.counter_data:
            self.counter_data.remove(ticket)
            self._save_counter()
            self.refresh_data()
            show_message(self, "Suppression", "L'entrée de caisse a été supprimée avec succès.", "success")

    def _save_counter(self):
        write_session_json(COUNTER_SESSION_FILE, self.session_config)
        write_session_json(COUNTER_TICKETS_FILE, self.counter_data)

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("counter"))

        session = read_session_json(COUNTER_SESSION_FILE, None)
        if isinstance(session, dict):
            self.session_config = session
        tickets = read_session_json(COUNTER_TICKETS_FILE, [])
        self.counter_data = tickets if isinstance(tickets, list) else []

        status = self.session_config.get("status", "closed")
        event_name = self.session_config.get("event_name", "")

        if status == "closed" or not event_name:
            self.lbl_session_info.setText(
                f"<b>Statut Comptoir :</b> <font color='{ThemeManager.get_color_hex('subtext')}'>"
                f"<i>Aucun comptoir ouvert actuellement. Cliquez sur « {I18nManager.tr('open_counter')} » "
                f"pour démarrer une session.</i></font>"
            )
        else:
            formula_text = "Formule Tickets / Buvette" if self.session_config.get("formula") == "tickets" else "Formule Produits / Marché"
            float_text = _format_eur(self.session_config.get("initial_float", 100.0))
            self.lbl_session_info.setText(
                f"<b>Session Active :</b> <font color='{ThemeManager.get_color_hex('success')}'>{html.escape(str(event_name))}</font>&nbsp;|&nbsp; "
                f"<b>Formule :</b> {formula_text}&nbsp;|&nbsp; "
                f"<b>Fond Initial :</b> <b>{float_text}</b>"
            )

        if self.counter_data:
            rows = []
            for index, ticket in enumerate(self.counter_data):
                ticket_item = TableManager.format_cell_item(ticket.get("ticket_id", f"TK-{index + 1:03d}"), align="center")
                time_item = TableManager.format_cell_item(ticket.get("timestamp", "—"), align="center")
                detail_item = TableManager.format_cell_item(ticket.get("detail", "Vente comptoir"))
                mode_item = TableManager.format_cell_item(ticket.get("mode", "Cash / Espèces"), align="center")
                total_item = TableManager.format_amount_item(ticket.get("total", 0))
                status_item = TableManager.format_status_item(ticket.get("status", "Encaissé"), align="center")
                rows.append([ticket_item, time_item, detail_item, mode_item, total_item, status_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucune vente enregistrée dans ce comptoir.")

    def _open_counter_action(self):
        if not require_fiscal_year(self, "Ouverture du comptoir caisse"):
            return
        open_counter(self, on_updated=self.refresh_data)

    def _collect_payment_action(self):
        if not require_fiscal_year(self, "Encaissement au comptoir caisse"):
            return
        collect_payment(self, on_updated=self.refresh_data)

    def _close_counter_action(self):
        if not require_fiscal_year(self, "Arrêté et clôture de caisse"):
            return
        close_counter(self)
        self.refresh_data()

    def _delete_counter_action(self):
        delete_counter(self, on_updated=self.refresh_data)

    def _export_counter_action(self):
        export_counter(self)

    def _merge_counter_action(self):
        merge_counter(self, on_updated=self.refresh_data)
