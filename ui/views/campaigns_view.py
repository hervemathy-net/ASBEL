"""
Campaigns View — ASB€L v0.7.64
Gestion des Campagnes de Vente et Précommandes par lot avec catalogue structuré et VCS unique.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime, shutil
from pathlib import Path
from ui.qt_compat import (
    QLabel, QPushButton, QFrame, QVBoxLayout, QHBoxLayout, QTableWidgetItem,
    QDialog, QFormLayout, QLineEdit, QTextEdit, QComboBox, QDoubleSpinBox,
    QFileDialog, QSpinBox, QMessageBox, QTableWidget, QHeaderView, QApplication, QGroupBox, QRadioButton, QProgressBar, QScrollArea, QWidget, Qt
)
from ui.components.responsive_scroll import BaseResponsiveView
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.material_table import MaterialTable
from core.managers.i18n import I18nManager
from ui.managers import TableManager
from core.utils.helpers import SessionManager, check_exercise_or_prompt, afficher_fiche_detaillee_operation, generer_prochaine_vcs_asbel, get_asbl_metadata
from ui.dialogs.messages import afficher_message_asbel, demander_confirmation_asbel, demander_fichier_asbel, saisir_texte_asbel, afficher_visuel_modele_dialog
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from core.modules.bon_commande import BonCommandePdfExporter


from ui.dialogs.campaign_dialogs import (
    editer_commande_rendu_dialog, lancer_campagne_csv_dialog, rapprocher_paiements_vcs_dialog,
    synthese_fournisseur_dialog, cloturer_operation_dialog, supprimer_campagne_ou_bon_dialog,
    exporter_nomade_dialog, fusionner_nomade_dialog
)


class CampaignsView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.campaigns_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Campagnes de Vente et Précommandes")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)
        
        lbl_sub = QLabel("<b>Gestion des Campagnes de Vente, Bons de Commande et Rapprochements :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = QPushButton(I18nManager.tr("launch_campaign"))
        b1.setObjectName("secondaryBtn")
        icon_b1 = get_hd_action_icon("campaign")
        if icon_b1: b1.setIcon(icon_b1)
        b2 = QPushButton(I18nManager.tr("reconcile_payments"))
        b2.setObjectName("secondaryBtn")
        icon_b2 = get_hd_action_icon("refresh")
        if icon_b2: b2.setIcon(icon_b2)
        b3 = QPushButton(I18nManager.tr("supplier_summary"))
        b3.setObjectName("secondaryBtn")
        icon_b3 = get_hd_action_icon("reports")
        if icon_b3: b3.setIcon(icon_b3)
        b4 = QPushButton(I18nManager.tr("close_campaign"))
        b4.setObjectName("secondaryBtn")
        icon_b4 = get_hd_action_icon("lock")
        if icon_b4: b4.setIcon(icon_b4)
        b5 = QPushButton(I18nManager.tr("delete_campaign"))
        b5.setObjectName("secondaryBtn")
        icon_b5 = get_hd_action_icon("delete")
        if icon_b5: b5.setIcon(icon_b5)
        b6 = QPushButton(I18nManager.tr("nomad_export"))
        b6.setObjectName("secondaryBtn")
        icon_b6 = get_hd_action_icon("export")
        if icon_b6: b6.setIcon(icon_b6)
        b7 = QPushButton(I18nManager.tr("nomad_merge"))
        b7.setObjectName("secondaryBtn")
        icon_b7 = get_hd_action_icon("import")
        if icon_b7: b7.setIcon(icon_b7)

        b1.clicked.connect(self._lancer_campagne_csv)
        b2.clicked.connect(self._rapprocher_paiements_vcs)
        b3.clicked.connect(self._synthese_fournisseur)
        b4.clicked.connect(self._cloturer_operation)
        b5.clicked.connect(self._supprimer_campagne_ou_bon)
        b6.clicked.connect(self._exporter_nomade)
        b7.clicked.connect(self._fusionner_nomade)

        grid = ResponsiveGrid([b1, b2, b3, b4, b5, b6, b7], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        # Barre de filtrage par Statut de Campagne
        filter_frame = QFrame()
        filter_lay = QHBoxLayout(filter_frame)
        filter_lay.setContentsMargins(4, 2, 4, 2)
        filter_lay.setSpacing(8)

        lbl_f = QLabel("<b>Affichage des Campagnes :</b>")
        self.combo_status_filter = QComboBox()
        self.combo_status_filter.addItems([
            "Campagnes Actives (En cours)",
            "Campagnes Clôturées (Archivées)",
            "Toutes les Campagnes"
        ])
        self.combo_status_filter.currentIndexChanged.connect(lambda _: self.refresh_data())

        filter_lay.addWidget(lbl_f)
        filter_lay.addWidget(self.combo_status_filter, 1)
        self.content_layout.addWidget(filter_frame)

        self.mat_tbl = MaterialTable(["Référence", "Date", "Client / Contact", "Motif", "Montant (€)", "Bon Rendu", "Statut Paiement"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        data_src = getattr(self, 'filtered_campaigns_data', self.campaigns_data)
        if not data_src or row < 0 or row >= len(data_src):
            return
        item = data_src[row]
        
        if col in (4, 5): # Double click on Montant or Bon Rendu opens order return builder
            editer_commande_rendu_dialog(self, item, all_campaigns=self.campaigns_data, on_updated_cb=self._on_commande_updated)
            return
        elif col == 6: # Toggle payment status
            cur = item.get("statut", "En attente")
            item["statut"] = "Payé (Virement)"if ""in cur or "En attente"in cur else "En attente"
            self._sauvegarder_campagnes()
            self.refresh_data()
            return

        afficher_fiche_detaillee_operation(self, item, type_fiche="vente", on_delete=self._supprimer_commande)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _on_commande_updated(self):
        self._sauvegarder_campagnes()
        self.refresh_data()

    def _supprimer_commande(self, item):
        if item in self.campaigns_data:
            self.campaigns_data.remove(item)
            self._sauvegarder_campagnes()
            self.refresh_data()
            afficher_message_asbel(self, "Suppression", "La commande a été supprimée avec succès.", "success")

    def _sauvegarder_campagnes(self):
        v_path = SessionManager.get_path("campagnes.json")
        try:
            with open(v_path, "w", encoding="utf-8") as f:
                json.dump(self.campaigns_data, f, indent=2, ensure_ascii=False)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans campaigns_view.py: {err}")

            except Exception:

                pass

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("campaigns"))
        data = []
        c_path = SessionManager.get_path("campagnes.json")
        v_path = SessionManager.get_path("ventes.json")
        
        if c_path.exists():
            try:
                with open(c_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans campaigns_view.py: {err}")

                except Exception:

                    pass
        elif v_path.exists():
            try:
                with open(v_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans campaigns_view.py: {err}")

                except Exception:

                    pass

        self.campaigns_data = data

        filter_idx = self.combo_status_filter.currentIndex() if hasattr(self, 'combo_status_filter') else 0
        if filter_idx == 0:
            visible_data = [x for x in data if not x.get("cloturee")]
        elif filter_idx == 1:
            visible_data = [x for x in data if x.get("cloturee")]
        else:
            visible_data = data

        self.filtered_campaigns_data = visible_data

        if visible_data:
            rows = []
            for item in visible_data:
                ref_item = TableManager.format_cell_item(item.get("reference", "—"), align="center")
                date_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                client_str = str(item.get("client", "—"))
                if item.get("classe"):
                    client_str += f" ({item.get('classe')})"
                client_item = TableManager.format_cell_item(client_str)
                motif_item = TableManager.format_cell_item(item.get("motif", "—"))
                montant_item = TableManager.format_amount_item(item.get("montant", 0))
                bon_item = TableManager.format_status_item(item.get("bon_rendu", "En attente"), align="center")
                st_str = str(item.get("statut", "En attente"))
                if item.get("cloturee"):
                    st_str += " (Clôturée)"
                st_item = TableManager.format_status_item(st_str, align="center")
                rows.append([ref_item, date_item, client_item, motif_item, montant_item, bon_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            msg_empty = "Aucune campagne active. Clôturez vos précommandes ou basculez le filtre sur 'Toutes'." if filter_idx == 0 else ("Aucune campagne clôturée." if filter_idx == 1 else "Aucune campagne enregistrée.")
            TableManager.populate_table(self.mat_tbl, [], empty_message=msg_empty)

    def _lancer_campagne_csv(self):
        if not check_exercise_or_prompt(self, "Lancement d'une Campagne de Précommandes"):
            return
        lancer_campagne_csv_dialog(self, on_success_cb=self.refresh_data)

    def _rapprocher_paiements_vcs(self):
        if not check_exercise_or_prompt(self, "Rapprochement bancaire VCS"):
            return
        rapprocher_paiements_vcs_dialog(self, on_updated_cb=self.refresh_data)

    def _synthese_fournisseur(self):
        synthese_fournisseur_dialog(self)

    def _cloturer_operation(self):
        if not check_exercise_or_prompt(self, "Clôture d'opération"):
            return
        cloturer_operation_dialog(self, on_updated_cb=self.refresh_data)

    def _supprimer_campagne_ou_bon(self):
        supprimer_campagne_ou_bon_dialog(self, on_updated_cb=self.refresh_data)

    def _exporter_nomade(self):
        exporter_nomade_dialog(self)

    def _fusionner_nomade(self):
        fusionner_nomade_dialog(self, on_updated_cb=self.refresh_data)
