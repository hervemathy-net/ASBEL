from ui.utils.assets import get_hd_action_icon

"""
Dashboard View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json
import os

from core.managers.i18n import I18nManager
from core.managers.legal_calendar import LegalCalendarManager
from core.utils.helpers import (
    SessionManager,
    afficher_calendrier_echeances_qt,
    afficher_fiche_detaillee_operation,
    afficher_piece_justificative,
    check_exercise_or_prompt,
)
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.components.stat_card import StatCard
from ui.dialogs.import_model_dialog import editer_modele_importation_dialog
from ui.dialogs.messages import (
    afficher_message_asbel,
    demander_fichier_asbel,
    traiter_importation_avec_doublons,
)
from ui.managers import TableManager
from ui.qt_compat import QFrame, QLabel, QPushButton, QVBoxLayout


class DashboardView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Tableau de Bord Général")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        # KPI Row
        self.card_bq = StatCard("Compte Bancaire (Banque)", "0,00 €", "Aucun extrait chargé", "building", "#059669")
        self.card_cs = StatCard("Caisse Espèces", "0,00 €", "Comptage initial", "banknote", "#059669")
        self.card_tot = StatCard("Trésorerie Totale", "0,00 €", "Solde d'exercice", "pie-chart", "#7c3aed")
        self.card_ech = StatCard("Prochaine Échéance", "—", "Aucun exercice ouvert", "calendar", "#d97706")

        self.kpi_grid = ResponsiveGrid([self.card_bq, self.card_cs, self.card_tot, self.card_ech], self.container)
        self.content_layout.addWidget(self.kpi_grid)

        # Quick Actions Row
        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        lbl_act = QLabel("<b>Actions Rapides :</b>")
        act_lay.addWidget(lbl_act)

        btn_enc = QPushButton(I18nManager.tr("import_statement"))
        btn_enc.setObjectName("secondaryBtn")
        icon_btn_enc = get_hd_action_icon("import")
        if icon_btn_enc:
            btn_enc.setIcon(icon_btn_enc)
        btn_caisse = QPushButton(I18nManager.tr("counter"))
        btn_caisse.setObjectName("secondaryBtn")
        icon_btn_caisse = get_hd_action_icon("counter")
        if icon_btn_caisse:
            btn_caisse.setIcon(icon_btn_caisse)
        btn_campagne = QPushButton(I18nManager.tr("campaigns"))
        btn_campagne.setObjectName("secondaryBtn")
        icon_btn_campagne = get_hd_action_icon("campaign")
        if icon_btn_campagne:
            btn_campagne.setIcon(icon_btn_campagne)
        btn_ech = QPushButton(I18nManager.tr("calendar"))
        btn_ech.setObjectName("secondaryBtn")
        icon_btn_ech = get_hd_action_icon("calendar")
        if icon_btn_ech:
            btn_ech.setIcon(icon_btn_ech)

        btn_enc.clicked.connect(self._on_import)
        btn_caisse.clicked.connect(self._on_caisse)
        btn_campagne.clicked.connect(self._on_campagnes)
        btn_ech.clicked.connect(lambda: afficher_calendrier_echeances_qt(self))

        btn_grid = ResponsiveGrid([btn_enc, btn_caisse, btn_campagne, btn_ech], act_frame)
        act_lay.addWidget(btn_grid)
        self.content_layout.addWidget(act_frame)

        # Recent transactions table
        lbl_rec = QLabel("<b>Dernières Écritures du Livre-Journal :</b>")
        self.content_layout.addWidget(lbl_rec)

        self.mat_tbl = MaterialTable(["Date", "Tiers / Contact", "Motif", "Sous-catégorie", "Montant (€)", "Note", "Statut PJ"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.journal_data or row < 0 or row >= len(self.journal_data):
            return
        item = self.journal_data[row]
        pj_name = item.get("pj")
        if col == 6 and pj_name and str(pj_name) not in ["—", "-", "None", "null"]:
            afficher_piece_justificative(self, str(pj_name))
        else:
            afficher_fiche_detaillee_operation(self, item, type_fiche="operation")

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("dashboard"))
        journal_data = []
        if SessionManager.get_path("journal.json").exists():
            try:
                with open(SessionManager.get_path("journal.json"), encoding="utf-8") as f:
                    journal_data = json.load(f)
            except Exception as err:
                with contextlib.suppress(Exception):
                    SessionManager.get_logger().debug(f"Incident ignoré dans dashboard_view.py: {err}")

        meta_data = {}
        if SessionManager.get_path("meta.json").exists():
            try:
                with open(SessionManager.get_path("meta.json"), encoding="utf-8") as f:
                    meta_data = json.load(f)
            except Exception as err:
                with contextlib.suppress(Exception):
                    SessionManager.get_logger().debug(f"Incident ignoré dans dashboard_view.py: {err}")

        has_ex = SessionManager.get_path("meta.json").exists() or SessionManager.get_path("journal.json").exists()
        self.journal_data = journal_data

        if has_ex:
            init_bq = float(meta_data.get("solde_initial_banque", 0.0))
            init_cs = float(meta_data.get("solde_initial_caisse", 0.0))

            tot_rec = sum(float(x.get("recette", 0)) for x in journal_data)
            tot_dep = sum(float(x.get("depense", 0)) for x in journal_data)
            res_net = tot_rec - tot_dep

            bank_ops = sum(
                float(x.get("recette", 0)) - float(x.get("depense", 0))
                for x in journal_data
                if "Espèces" not in str(x.get("mode", "")) and "Cash" not in str(x.get("mode", ""))
            )
            cash_ops = sum(
                float(x.get("recette", 0)) - float(x.get("depense", 0))
                for x in journal_data
                if "Espèces" in str(x.get("mode", "")) or "Cash" in str(x.get("mode", ""))
            )

            bank_tot = init_bq + bank_ops
            cash_tot = init_cs + cash_ops
            tot_tres = bank_tot + cash_tot

            b_str = f"{bank_tot:,.2f} €".replace(",", "").replace(".", ",")
            c_str = f"{cash_tot:,.2f} €".replace(",", "").replace(".", ",")
            t_str = f"{tot_tres:,.2f} €".replace(",", "").replace(".", ",")

            init_bq_str = f"{init_bq:,.2f} €".replace(",", "").replace(".", ",")
            init_cs_str = f"{init_cs:,.2f} €".replace(",", "").replace(".", ",")
            res_net_str = f"{res_net:+,.2f} €".replace(",", "").replace(".", ",")

            self.card_bq.update_card(b_str, f"Initial: {init_bq_str} | {len(journal_data)} ops")
            self.card_cs.update_card(c_str, f"Initial: {init_cs_str} | Caisse arrêtée")
            self.card_tot.update_card(t_str, f"Résultat net exercice: {res_net_str}")

            annee_active = int(meta_data.get("annee", 2026))
            summary_ech = LegalCalendarManager.get_summary(annee_active)
            if summary_ech["has_overdue"]:
                self.card_ech.update_card(summary_ech["next_date"], f"⚠️ RETARD ({summary_ech['overdue_count']}): {summary_ech['next_title']}")
            else:
                self.card_ech.update_card(summary_ech["next_date"], summary_ech["next_title"])

            if journal_data:
                rows = []
                for item in journal_data:
                    d_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                    t_item = TableManager.format_cell_item(item.get("tiers", item.get("libelle", "—")))
                    m_item = TableManager.format_cell_item(item.get("motif", "—"))
                    c_item = TableManager.format_cell_item(item.get("categorie", item.get("sous_categorie", "—")))
                    rec = float(item.get("recette", 0) or 0)
                    dep = float(item.get("depense", 0) or 0)
                    amt_val = rec if rec > 0 else -dep
                    amt_item = TableManager.format_amount_item(amt_val, show_sign=True)
                    n_item = TableManager.format_cell_item(item.get("note", "—") if item.get("note") else "—")
                    pj_str = f"{item.get('pj')}" if item.get("pj") and str(item.get("pj")) not in ["—", "-", "None", "null"] else "—"
                    pj_item = TableManager.format_cell_item(pj_str, align="center")
                    rows.append([d_item, t_item, m_item, c_item, amt_item, n_item, pj_item])
                TableManager.populate_table(self.mat_tbl, rows)
            else:
                TableManager.populate_table(self.mat_tbl, [], empty_message="Exercice ouvert, aucune écriture enregistrée pour le moment.")
        else:
            self.card_bq.update_card("0,00 €", "Aucun exercice chargé")
            self.card_cs.update_card("0,00 €", "Comptage initial")
            self.card_tot.update_card("0,00 €", "Solde d'exercice")
            self.card_ech.update_card("—", "Aucun exercice ouvert")
            TableManager.populate_table(
                self.mat_tbl, [], empty_message="Aucune écriture enregistrée dans cet exercice. Ouvrez un exercice .asbel ou créez-en un nouveau."
            )

    def _on_import(self):
        if not check_exercise_or_prompt(self, "Import d'extrait bancaire"):
            return

        fname = demander_fichier_asbel(self, "Importer Extrait Bancaire (CSV/OFX)", "Extraits Bancaires (*.csv *.ofx *.qfx *.txt)", mode="open")
        if fname and os.path.exists(fname):
            if fname.lower().endswith(".csv") or fname.lower().endswith(".txt"):
                ops, ok = editer_modele_importation_dialog(self, file_to_import=fname)
                if ok and ops:
                    j_path = SessionManager.get_path("journal.json")
                    j_data = []
                    if j_path.exists():
                        try:
                            with open(j_path, encoding="utf-8") as f:
                                j_data = json.load(f)
                        except Exception as err:
                            with contextlib.suppress(Exception):
                                SessionManager.get_logger().debug(f"Incident ignoré dans dashboard_view.py: {err}")

                    valid_ops = traiter_importation_avec_doublons(self, j_data, ops)
                    if valid_ops:
                        j_data.extend(valid_ops)
                        self.refresh_data()
                        afficher_message_asbel(
                            self, "Import Extrait CSV", f"<b>{len(valid_ops)} opération(s) importée(s)</b>dans le Livre-Journal !", "success"
                        )

    def _on_caisse(self):
        if hasattr(self.window(), "display_module"):
            self.window().display_module("counter")

    def _on_campagnes(self):
        if hasattr(self.window(), "display_module"):
            self.window().display_module("campaigns")
