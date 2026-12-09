from core.managers.i18n import I18nManager
from ui.managers import ThemeManager
"""
Counter View — ASB€L v0.7.64
Module Comptoir Caisse et Ventes Directes en Temps Réel.
Supporte 2 formules de caisse :
 1) Formule A : Caisse Tickets / Buvette (Mode Ultra-Rapide - Cash libre et QR Code SEPA)
 2) Formule B : Caisse Produits / Marché (Catalogue d'articles et Ventes détaillées)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime, shutil
from pathlib import Path
from ui.qt_compat import (
    QLabel, QPushButton, QFrame, QVBoxLayout, QHBoxLayout, QTableWidgetItem,
    QDialog, QFormLayout, QLineEdit, QComboBox, QDoubleSpinBox, QSpinBox,
    QRadioButton, QButtonGroup, QScrollArea, QWidget, QPixmap, QMessageBox, Qt
)
from ui.components.responsive_scroll import BaseResponsiveView
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.material_table import MaterialTable
from core.managers.i18n import I18nManager
from ui.managers import TableManager
from core.utils.helpers import SessionManager, check_exercise_or_prompt, afficher_fiche_detaillee_operation, get_asbl_metadata
from ui.dialogs.messages import afficher_message_asbel, demander_fichier_asbel, saisir_texte_asbel
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from core.sepa.qr_generator import generer_sepa_qr, matrix_to_qpixmap

from ui.dialogs.counter_dialogs import (
    ouvrir_comptoir_dialog, encaissement_direct_dialog, arrete_caisse_dialog,
    supprimer_comptoir_dialog, exporter_caisse_nomade_dialog, fusionner_caisse_nomade_dialog
)

class CounterView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.counter_data = []
        self.session_config = {
            "evenement": "",
            "formule": "tickets", # 'tickets'ou 'produits'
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
        act_lay.addWidget(self.lbl_session_info)

        b1 = QPushButton(I18nManager.tr("open_counter"))
        b1.setObjectName("secondaryBtn")
        icon_b1 = get_hd_action_icon("counter")
        if icon_b1: b1.setIcon(icon_b1)
        b2 = QPushButton(I18nManager.tr("direct_sale"))
        b2.setObjectName("secondaryBtn")
        icon_b2 = get_hd_action_icon("cash")
        if icon_b2: b2.setIcon(icon_b2)
        b3 = QPushButton(I18nManager.tr("counter_close"))
        b3.setObjectName("secondaryBtn")
        icon_b3 = get_hd_action_icon("refresh")
        if icon_b3: b3.setIcon(icon_b3)
        b4 = QPushButton(I18nManager.tr("delete"))
        b4.setObjectName("secondaryBtn")
        icon_b4 = get_hd_action_icon("delete")
        if icon_b4: b4.setIcon(icon_b4)
        b5 = QPushButton(I18nManager.tr("nomad_export"))
        b5.setObjectName("secondaryBtn")
        icon_b5 = get_hd_action_icon("export")
        if icon_b5: b5.setIcon(icon_b5)
        b6 = QPushButton(I18nManager.tr("nomad_merge"))
        b6.setObjectName("secondaryBtn")
        icon_b6 = get_hd_action_icon("import")
        if icon_b6: b6.setIcon(icon_b6)

        b1.clicked.connect(self._ouvrir_comptoir)
        b2.clicked.connect(self._encaissement_direct)
        b3.clicked.connect(self._arrete_caisse)
        b4.clicked.connect(self._supprimer_comptoir)
        b5.clicked.connect(self._exporter_caisse_nomade)
        b6.clicked.connect(self._fusionner_caisse_nomade)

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

        self.counter_data = data

        st = self.session_config.get("statut", "fermee")
        ev_str = self.session_config.get("evenement", "")

        if st == "fermee"or not ev_str:
            self.lbl_session_info.setText(
                "<b>Statut Comptoir :</b><font color='{ThemeManager.get_color_hex('subtext')}'><i>Aucun comptoir ouvert actuellement. Cliquez sur 'Ouvrir Comptoir'pour démarrer une session.</i></font>"
            )
        else:
            formule_str = "️ Formule Tickets / Buvette"if self.session_config.get("formule") == "tickets"else "️ Formule Produits / Marché"
            fond_val = float(self.session_config.get('fond_initial', 100.0))
            fond_str = f"{fond_val:,.2f} €".replace(",", "").replace(".", ",")
            self.lbl_session_info.setText(
                f"<b>Session Active :</b><font color='{ThemeManager.get_color_hex('success')}'>{ev_str}</font>&nbsp;|&nbsp; "
                f"<b>Formule :</b>{formule_str} &nbsp;|&nbsp; "
                f"<b>Fond Initial :</b><b>{fond_str}</b>"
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
