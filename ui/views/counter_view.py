"""
Counter View — ASB€L v0.7.64
Module Comptoir Caisse et Ventes Directes en Temps Réel.
Supporte 2 formules de caisse :
 1) Formule A : Caisse Tickets / Buvette (Mode Ultra-Rapide - Cash libre et QR Code SEPA)
 2) Formule B : Caisse Produits / Marché (Catalogue d'articles et Ventes détaillées)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import html
import json
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from core.managers.i18n import I18nManager
from core.utils.helpers import (
    SessionManager,
    afficher_fiche_detaillee_operation,
    check_exercise_or_prompt,
)
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.counter_dialogs import (
    arrete_caisse_dialog,
    encaissement_direct_dialog,
    exporter_caisse_nomade_dialog,
    fusionner_caisse_nomade_dialog,
    ouvrir_comptoir_dialog,
    supprimer_comptoir_dialog,
)
from ui.dialogs.messages import afficher_message_asbel
from ui.managers import TableManager, ThemeManager, create_button
from ui.qt_compat import QFrame, QLabel, QVBoxLayout


def _fmt_eur(value) -> str:
    """Formate un montant en euros (Decimal, 2 décimales, ROUND_HALF_UP) : 1 234,50 €."""
    try:
        dec = Decimal(str(value if value not in (None, "") else 0))
        dec = dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        dec = Decimal("0.00")
    return f"{dec:,.2f} €".replace(",", " ").replace(".", ",")


class CounterView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.counter_data = []
        self.session_config = {
            "evenement": "",
            "formule": "tickets",  # 'tickets' ou 'produits'
            "fond_initial": 100.0,
            "statut": "fermee"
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

        b1 = create_button(I18nManager.tr("open_counter"), role="secondary", icon="counter", on_click=self._ouvrir_comptoir)
        b2 = create_button(I18nManager.tr("direct_sale"), role="secondary", icon="cash", on_click=self._encaissement_direct)
        b3 = create_button(I18nManager.tr("counter_close"), role="secondary", icon="refresh", on_click=self._arrete_caisse)
        b4 = create_button(I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._supprimer_comptoir)
        b5 = create_button(I18nManager.tr("nomad_export"), role="secondary", icon="export", on_click=self._exporter_caisse_nomade)
        b6 = create_button(I18nManager.tr("nomad_merge"), role="secondary", icon="import", on_click=self._fusionner_caisse_nomade)

        grid = ResponsiveGrid([b1, b2, b3, b4, b5, b6], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        self.mat_tbl = MaterialTable(["N° Ticket", "Date / Heure", "Description / Article", "Mode Encaissement", "Montant (€)", "Statut Caisse"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.counter_data or row < 0 or row >= len(self.counter_data):
            return
        item = self.counter_data[row]
        afficher_fiche_detaillee_operation(self, item, type_fiche="vente", on_delete=self._supprimer_ticket)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _supprimer_ticket(self, item):
        if item in self.counter_data:
            self.counter_data.remove(item)
            self._sauvegarder_caisse()
            self.refresh_data()
            afficher_message_asbel(self, "Suppression", "L'entrée de caisse a été supprimée avec succès.", "success")

    def _sauvegarder_caisse(self):
        c_path = SessionManager.get_path("caisse_sessions.json")
        try:
            with open(c_path, "w", encoding="utf-8") as f:
                json.dump({
                    "config": self.session_config,
                    "items": self.counter_data
                }, f, indent=2, ensure_ascii=False)
        except Exception as err:
            try:
                SessionManager.get_logger().debug(f"Incident ignoré dans counter_view.py: {err}")
            except Exception:
                pass

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("counter"))
        data = []
        c_path = SessionManager.get_path("caisse_sessions.json")
        if c_path.exists():
            try:
                with open(c_path, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                    if isinstance(raw, dict):
                        self.session_config = raw.get("config", self.session_config)
                        data = raw.get("items", [])
                    elif isinstance(raw, list):
                        data = raw
            except Exception as err:
                try:
                    SessionManager.get_logger().debug(f"Incident ignoré dans counter_view.py: {err}")
                except Exception:
                    pass

        if not isinstance(data, list):
            data = []
        self.counter_data = data

        st = self.session_config.get("statut", "fermee")
        ev_str = self.session_config.get("evenement", "")

        if st == "fermee" or not ev_str:
            self.lbl_session_info.setText(
                f"<b>Statut Comptoir :</b> <font color='{ThemeManager.get_color_hex('subtext')}'>"
                f"<i>Aucun comptoir ouvert actuellement. Cliquez sur « {I18nManager.tr('open_counter')} » "
                f"pour démarrer une session.</i></font>"
            )
        else:
            if self.session_config.get("formule") == "tickets":
                formule_str = "Formule Tickets / Buvette"
            else:
                formule_str = "Formule Produits / Marché"
            fond_str = _fmt_eur(self.session_config.get("fond_initial", 100.0))
            self.lbl_session_info.setText(
                f"<b>Session Active :</b> <font color='{ThemeManager.get_color_hex('success')}'>{html.escape(str(ev_str))}</font>&nbsp;|&nbsp; "
                f"<b>Formule :</b> {formule_str}&nbsp;|&nbsp; "
                f"<b>Fond Initial :</b> <b>{fond_str}</b>"
            )

        if data:
            rows = []
            for row, item in enumerate(data):
                tk_item = TableManager.format_cell_item(item.get("ticket", f"TK-{row+1:03d}"), align="center")
                dt_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                desc_item = TableManager.format_cell_item(item.get("description", "Vente comptoir"))
                mode_item = TableManager.format_cell_item(item.get("mode", "Cash / Espèces"), align="center")
                amt_item = TableManager.format_amount_item(item.get("montant", 0))
                st_item = TableManager.format_status_item(item.get("statut", "Encaissé"), align="center")
                rows.append([tk_item, dt_item, desc_item, mode_item, amt_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucune vente enregistrée dans ce comptoir.")

    def _ouvrir_comptoir(self):
        if not check_exercise_or_prompt(self, "Ouverture du comptoir caisse"):
            return
        ouvrir_comptoir_dialog(self, on_updated_cb=self.refresh_data)

    def _encaissement_direct(self):
        if not check_exercise_or_prompt(self, "Encaissement au comptoir caisse"):
            return
        encaissement_direct_dialog(self, on_updated_cb=self.refresh_data)

    def _arrete_caisse(self):
        if not check_exercise_or_prompt(self, "Arrêté et clôture de caisse"):
            return
        arrete_caisse_dialog(self, on_updated_cb=self.refresh_data)

    def _supprimer_comptoir(self):
        supprimer_comptoir_dialog(self, on_updated_cb=self.refresh_data)

    def _exporter_caisse_nomade(self):
        exporter_caisse_nomade_dialog(self)

    def _fusionner_caisse_nomade(self):
        fusionner_caisse_nomade_dialog(self, on_updated_cb=self.refresh_data)
