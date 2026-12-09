from core.managers.i18n import I18nManager
from ui.managers import ThemeManager
"""
️ Fiscalité et Satellites Métier View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json
from ui.qt_compat import (
    QLabel, QPushButton, QFrame, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QDoubleSpinBox, QSpinBox, QDialog, QTableWidgetItem, Qt
)
from ui.components.responsive_scroll import BaseResponsiveView
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.material_table import MaterialTable
from core.managers.i18n import I18nManager
from ui.managers import TableManager, HelpManager, create_button
from core.utils.helpers import SessionManager, check_exercise_or_prompt, afficher_fiche_detaillee_operation, afficher_calendrier_echeances_qt
from ui.dialogs.messages import afficher_message_asbel
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from core.calculators.regulatory import VATCalculator, HeritageTaxCalculator, VolunteerExpenseCalculator, DepreciationCalculator

class SatellitesView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.satellites_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("️ Fiscalité et Satellites Métier")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)
        
        lbl_sub = QLabel("<b>Calculateurs Réglementaires Belges :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = QPushButton(I18nManager.tr("vat_franchise_calc"))
        b1.setObjectName("secondaryBtn")
        ic_b1 = get_hd_action_icon("calculator")
        if ic_b1: b1.setIcon(ic_b1)
        icon_b1 = get_hd_action_icon("satellite")
        if icon_b1: b1.setIcon(icon_b1)
        b2 = QPushButton(I18nManager.tr("patrimony_tax_calc"))
        b2.setObjectName("secondaryBtn")
        ic_b2 = get_hd_action_icon("building")
        if ic_b2: b2.setIcon(ic_b2)
        icon_b2 = get_hd_action_icon("reports")
        if icon_b2: b2.setIcon(icon_b2)
        b3 = QPushButton(I18nManager.tr("volunteers_calc"))
        b3.setObjectName("secondaryBtn")
        ic_b3 = get_hd_action_icon("members")
        if ic_b3: b3.setIcon(ic_b3)
        icon_b3 = get_hd_action_icon("calendar")
        if icon_b3: b3.setIcon(icon_b3)
        b4 = QPushButton(I18nManager.tr("depreciation_calc"))
        b4.setObjectName("secondaryBtn")
        ic_b4 = get_hd_action_icon("calendar")
        if ic_b4: b4.setIcon(ic_b4)
        icon_b4 = get_hd_action_icon("reports")
        if icon_b4: b4.setIcon(icon_b4)

        b1.clicked.connect(self._calculateur_tva_dialog)
        b2.clicked.connect(self._calculateur_ipm_dialog)
        b3.clicked.connect(self._suivi_volontaires_dialog)
        b4.clicked.connect(self._calculateur_amortissements_dialog)

        grid = ResponsiveGrid([b1, b2, b3, b4], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        self.mat_tbl = MaterialTable(["Module / Outil Réglementaire", "Plafond Légitime", "Description / Base de calcul", "Seuil / Montant (€)", "Conformité Légale"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.satellites_data or row < 0 or row >= len(self.satellites_data):
            return
        item = self.satellites_data[row]
        afficher_fiche_detaillee_operation(self, item, type_fiche="satellites")

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _calculateur_tva_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L —  Calculateur Régime Franchise TVA (Art. 56bis)")
        dlg.resize(500, 360)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Seuil de Franchise TVA Petite Entreprise</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        f_lay = QFormLayout()
        spn_turnover = QDoubleSpinBox()
        spn_turnover.setRange(0.0, 1000000.0)
        spn_turnover.setValue(5380.0)
        spn_turnover.setSuffix("€")

        f_lay.addRow("Chiffre d'affaires annuel soumis :", spn_turnover)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lay.addWidget(lbl_res)

        def calculer():
            res = VATCalculator.check_threshold(spn_turnover.value())
            st_color = "#dc2626"if res['exceeded'] else "#059669"
            lbl_res.setText(
                f"<b>Résultat de la vérification :</b><br><br>"
                f"• Plafond légal : <b>25 000,00 € / an</b><br>"
                f"• Statut : <b><font color='{st_color}'>{res['status']}</font></b>"
            )

        spn_turnover.valueChanged.connect(calculer)
        calculer()

        btn_help = HelpManager.create_help_button(dlg, "tva", text="Guide TVA", tooltip="Consulter le guide du régime de franchise TVA")
        btn_close = create_button("Fermer", role="cancel", icon="close", on_click=dlg.accept)
        b_lay = QHBoxLayout()
        b_lay.addWidget(btn_help)
        b_lay.addStretch()
        b_lay.addWidget(btn_close)
        lay.addLayout(b_lay)

        dlg.exec()

    def _calculateur_ipm_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L — ️ Calculateur Taxe sur le Patrimoine (IPM)")
        dlg.resize(500, 360)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>️ Simulation Taxe sur le Patrimoine des ASBL (IPM)</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        f_lay = QFormLayout()
        spn_assets = QDoubleSpinBox()
        spn_assets.setRange(0.0, 10000000.0)
        spn_assets.setValue(3264.50)
        spn_assets.setSuffix("€")

        f_lay.addRow("Avoir net global au 31/12 :", spn_assets)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lay.addWidget(lbl_res)

        def calculer():
            res = HeritageTaxCalculator.calculate_tax(spn_assets.value())
            if res['is_exempt']:
                lbl_res.setText("<b>Statut IPM :</b><font color='{ThemeManager.get_color_hex('success')}'>Exonéré de Taxe sur le Patrimoine (Avoir < 50 000,00 €)</font>")
            else:
                lbl_res.setText(f"<b>Statut IPM :</b>Taxe due = <b><font color='{ThemeManager.get_color_hex('danger')}'>{res['tax_due']:,.2f} €</font></b>(Taux de 0,15% sur la tranche >50k€)".replace(",", "").replace(".", ","))

        spn_assets.valueChanged.connect(calculer)
        calculer()

        btn_help = HelpManager.create_help_button(dlg, "ipm", text="Guide IPM", tooltip="Consulter le guide de la taxe sur le patrimoine des ASBL")
        btn_close = create_button("Fermer", role="cancel", icon="close", on_click=dlg.accept)
        b_lay = QHBoxLayout()
        b_lay.addWidget(btn_help)
        b_lay.addStretch()
        b_lay.addWidget(btn_close)
        lay.addLayout(b_lay)

        dlg.exec()

    def _suivi_volontaires_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L —  Suivi des Plafonds d'Indemnités Volontaires")
        dlg.resize(520, 380)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Vérification des Plafonds Légaux pour Volontaires</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        f_lay = QFormLayout()
        spn_daily = QDoubleSpinBox()
        spn_daily.setRange(0.0, 500.0)
        spn_daily.setValue(41.48)
        spn_daily.setSuffix("€")

        spn_annual = QDoubleSpinBox()
        spn_annual.setRange(0.0, 10000.0)
        spn_annual.setValue(1659.29)
        spn_annual.setSuffix("€")

        f_lay.addRow("Montant forfaitaire journalier (€) :", spn_daily)
        f_lay.addRow("Total cumulé annuel (€) :", spn_annual)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lay.addWidget(lbl_res)

        def calculer():
            res = VolunteerExpenseCalculator.validate_allowance(spn_daily.value(), spn_annual.value())
            if res['compliant']:
                lbl_res.setText("<b>Conformité Légale :</b><font color='{ThemeManager.get_color_hex('success')}'>Total conforme aux plafonds ONSS/Fisc (Max 41,48 €/jour et 1 659,29 €/an)</font>")
            else:
                lbl_res.setText("<b>Conformité Légale :</b><font color='{ThemeManager.get_color_hex('danger')}'>Plafond légal dépassé ! Soumis aux cotisations sociales ONSS.</font>")

        spn_daily.valueChanged.connect(calculer)
        spn_annual.valueChanged.connect(calculer)
        calculer()

        btn_help = HelpManager.create_help_button(dlg, "volontaires", text="Guide Volontaires", tooltip="Consulter les plafonds légaux des défraiements de volontaires")
        btn_close = create_button("Fermer", role="cancel", icon="close", on_click=dlg.accept)
        b_lay = QHBoxLayout()
        b_lay.addWidget(btn_help)
        b_lay.addStretch()
        b_lay.addWidget(btn_close)
        lay.addLayout(b_lay)

        dlg.exec()

    def _calculateur_amortissements_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L —  Calculateur d'Amortissements Linéaires")
        dlg.resize(500, 360)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Tableau d'Amortissement du Matériel et Équipements</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        f_lay = QFormLayout()
        spn_val = QDoubleSpinBox()
        spn_val.setRange(1.0, 100000.0)
        spn_val.setValue(1500.0)
        spn_val.setSuffix("€")

        spn_dur = QSpinBox()
        spn_dur.setRange(1, 30)
        spn_dur.setValue(5)
        spn_dur.setSuffix("ans")

        f_lay.addRow("Valeur d'acquisition (€) :", spn_val)
        f_lay.addRow("Durée d'amortissement :", spn_dur)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lay.addWidget(lbl_res)

        def calculer():
            ann = DepreciationCalculator.linear_annual(spn_val.value(), spn_dur.value())
            lbl_res.setText(f"<b>Dotation annuelle aux amortissements :</b><font color='{ThemeManager.get_color_hex('info')}'><b>{ann:,.2f} € / an</b></font>".replace(",", "").replace(".", ","))

        spn_val.valueChanged.connect(calculer)
        spn_dur.valueChanged.connect(calculer)
        calculer()

        btn_close = QPushButton(I18nManager.tr("close"))
        btn_close.setObjectName("cancelBtn")
        icon_btn_close = get_hd_action_icon("close")
        if icon_btn_close: btn_close.setIcon(icon_btn_close)
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)

        dlg.exec()

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("satellites"))
        has_ex = SessionManager.get_path("meta.json").exists() or SessionManager.get_path("journal.json").exists()
        if has_ex:
            satellites = [
                {"nom": "Régime Franchise TVA (Art. 56bis)", "plafond": "25 000,00 € / an", "desc": "Chiffre d'affaires annuel soumis", "montant": 5380.00, "statut": "Régime Franchise Appliqué"},
                {"nom": "Taxe sur le Patrimoine (IPM)", "plafond": "50 000,00 € exonéré", "desc": "Avoir net global au 31/12", "montant": 3264.50, "statut": "Exonéré (Avoir < 50k€)"},
                {"nom": "Plafond Indemnités Volontaires", "plafond": "1 659,29 € / an", "desc": "Maximum annuel par volontaire", "montant": 41.48, "statut": "Conforme (Max 41,48€/jour)"}
            ]
            self.satellites_data = satellites
            rows = []
            for item in satellites:
                nom_item = TableManager.format_cell_item(item.get("nom", "—"))
                plaf_item = TableManager.format_cell_item(item.get("plafond", "—"), align="center")
                desc_item = TableManager.format_cell_item(item.get("desc", "—"))
                amt_item = TableManager.format_amount_item(item.get("montant", 0))
                st_item = TableManager.format_status_item(item.get("statut", "—"), align="center")
                rows.append([nom_item, plaf_item, desc_item, amt_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            self.satellites_data = []
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun exercice ouvert. Ouvrez un exercice .asbel pour afficher les calculs.")