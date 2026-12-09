"""
Fiscalité et Satellites Métier View — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from core.calculators.regulatory import (
    DepreciationCalculator,
    HeritageTaxCalculator,
    VATCalculator,
    VolunteerExpenseCalculator,
)
from core.managers.i18n import I18nManager
from core.utils.helpers import SessionManager, afficher_fiche_detaillee_operation
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.managers import (
    DialogManager,
    HelpManager,
    TableManager,
    ThemeManager,
    create_button,
)
from ui.qt_compat import (
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QVBoxLayout,
)


def _dec(value) -> Decimal:
    """Convertit une valeur en Decimal exact (0 si la conversion échoue)."""
    try:
        return Decimal(str(value if value not in (None, "") else 0))
    except (InvalidOperation, ValueError):
        return Decimal(0)


def _q(value: Decimal) -> Decimal:
    """Quantize à 2 décimales (ROUND_HALF_UP)."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _fmt_eur(value) -> str:
    """Formate un montant en euros : 1 234,50 €."""
    return f"{_q(_dec(value)):,.2f} €".replace(",", " ").replace(".", ",")


class SatellitesView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.satellites_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Fiscalité et Satellites Métier")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        lbl_sub = QLabel("<b>Calculateurs Réglementaires Belges :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = create_button(I18nManager.tr("vat_franchise_calc"), role="secondary", icon="calculator", on_click=self._calculateur_tva_dialog)
        b2 = create_button(I18nManager.tr("patrimony_tax_calc"), role="secondary", icon="reports", on_click=self._calculateur_ipm_dialog)
        b3 = create_button(I18nManager.tr("volunteers_calc"), role="secondary", icon="members", on_click=self._suivi_volontaires_dialog)
        b4 = create_button(I18nManager.tr("depreciation_calc"), role="secondary", icon="calendar", on_click=self._calculateur_amortissements_dialog)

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

    # ------------------------------------------------------------------
    # Données de l'exercice actif
    # ------------------------------------------------------------------
    @staticmethod
    def _lire_json(nom: str, defaut):
        p = SessionManager.get_path(nom)
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as err:
                try:
                    SessionManager.get_logger().debug(f"Incident ignoré dans satellites_view.py: {err}")
                except Exception:
                    pass
        return defaut

    def _charger_chiffres_exercice(self):
        """Retourne (chiffre d'affaires annuel, avoir net global) calculés depuis l'exercice actif."""
        journal = self._lire_json("journal.json", [])
        meta = self._lire_json("meta.json", {})
        if not isinstance(journal, list):
            journal = []
        if not isinstance(meta, dict):
            meta = {}

        recettes = sum((_dec(x.get("recette")) for x in journal if isinstance(x, dict)), Decimal(0))
        depenses = sum((_dec(x.get("depense")) for x in journal if isinstance(x, dict)), Decimal(0))
        initial = _dec(meta.get("solde_initial_banque")) + _dec(meta.get("solde_initial_caisse"))
        return _q(recettes), _q(initial + recettes - depenses)

    # ------------------------------------------------------------------
    # Fabrique commune des dialogues
    # ------------------------------------------------------------------
    def _creer_dialogue(self, titre_fenetre: str, titre_entete: str, largeur: int, hauteur: int):
        dlg = DialogManager.create_dialog(self, titre_fenetre, min_width=largeur)
        dlg.resize(largeur, hauteur)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel(f"<b>{titre_entete}</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)
        return dlg, lay

    def _ajouter_pied(self, dlg, lay, topic_key: str = None, help_text: str = "", tooltip: str = ""):
        b_lay = QHBoxLayout()
        if topic_key:
            btn_help = HelpManager.create_help_button(dlg, topic_key, text=help_text, tooltip=tooltip)
            b_lay.addWidget(btn_help)
        b_lay.addStretch()
        btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
        b_lay.addWidget(btn_close)
        lay.addLayout(b_lay)

    # ------------------------------------------------------------------
    # Calculateurs
    # ------------------------------------------------------------------
    def _calculateur_tva_dialog(self):
        ca, _ = self._charger_chiffres_exercice()
        dlg, lay = self._creer_dialogue(
            "Calculateur Régime Franchise TVA (Art. 56bis)",
            "Seuil de Franchise TVA Petite Entreprise", 500, 360
        )

        f_lay = QFormLayout()
        spn_turnover = QDoubleSpinBox()
        spn_turnover.setRange(0.0, 1000000.0)
        spn_turnover.setValue(float(ca))
        spn_turnover.setSuffix(" €")

        f_lay.addRow("Chiffre d'affaires annuel soumis :", spn_turnover)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        def calculer():
            res = VATCalculator.check_threshold(spn_turnover.value())
            st_color = ThemeManager.get_color_hex("danger" if res["exceeded"] else "success")
            lbl_res.setText(
                f"<b>Résultat de la vérification :</b><br><br>"
                f"• Plafond légal : <b>{_fmt_eur(VATCalculator.VAT_EXEMPTION_THRESHOLD)} / an</b><br>"
                f"• Statut : <b><font color='{st_color}'>{res['status']}</font></b>"
            )

        spn_turnover.valueChanged.connect(calculer)
        calculer()

        self._ajouter_pied(dlg, lay, "tva", "Guide TVA", "Consulter le guide du régime de franchise TVA")
        dlg.exec()

    def _calculateur_ipm_dialog(self):
        _, avoir = self._charger_chiffres_exercice()
        dlg, lay = self._creer_dialogue(
            "Calculateur Taxe sur le Patrimoine (IPM)",
            "Simulation Taxe sur le Patrimoine des ASBL (IPM)", 500, 360
        )

        f_lay = QFormLayout()
        spn_assets = QDoubleSpinBox()
        spn_assets.setRange(0.0, 10000000.0)
        spn_assets.setValue(float(max(avoir, Decimal(0))))
        spn_assets.setSuffix(" €")

        f_lay.addRow("Avoir net global au 31/12 :", spn_assets)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        seuil_str = _fmt_eur(HeritageTaxCalculator.EXEMPTION_THRESHOLD)

        def calculer():
            res = HeritageTaxCalculator.calculate_tax(spn_assets.value())
            if res["is_exempt"]:
                lbl_res.setText(
                    f"<b>Statut IPM :</b> <font color='{ThemeManager.get_color_hex('success')}'>"
                    f"Exonéré de Taxe sur le Patrimoine (Avoir inférieur à {seuil_str})</font>"
                )
            else:
                lbl_res.setText(
                    f"<b>Statut IPM :</b> Taxe due = <b><font color='{ThemeManager.get_color_hex('danger')}'>"
                    f"{_fmt_eur(res['tax_due'])}</font></b> "
                    f"(taux de 0,15 % sur la tranche au-delà de {seuil_str})"
                )

        spn_assets.valueChanged.connect(calculer)
        calculer()

        self._ajouter_pied(dlg, lay, "ipm", "Guide IPM", "Consulter le guide de la taxe sur le patrimoine des ASBL")
        dlg.exec()

    def _suivi_volontaires_dialog(self):
        dlg, lay = self._creer_dialogue(
            "Suivi des Plafonds d'Indemnités Volontaires",
            "Vérification des Plafonds Légaux pour Volontaires", 520, 380
        )

        f_lay = QFormLayout()
        spn_daily = QDoubleSpinBox()
        spn_daily.setRange(0.0, 500.0)
        spn_daily.setValue(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)
        spn_daily.setSuffix(" €")

        spn_annual = QDoubleSpinBox()
        spn_annual.setRange(0.0, 10000.0)
        spn_annual.setValue(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)
        spn_annual.setSuffix(" €")

        f_lay.addRow("Montant forfaitaire journalier (€) :", spn_daily)
        f_lay.addRow("Total cumulé annuel (€) :", spn_annual)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        max_j = _fmt_eur(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)
        max_a = _fmt_eur(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)

        def calculer():
            res = VolunteerExpenseCalculator.validate_allowance(spn_daily.value(), spn_annual.value())
            if res["compliant"]:
                lbl_res.setText(
                    f"<b>Conformité Légale :</b> <font color='{ThemeManager.get_color_hex('success')}'>"
                    f"Total conforme aux plafonds ONSS/Fisc (max {max_j} par jour et {max_a} par an)</font>"
                )
            else:
                lbl_res.setText(
                    f"<b>Conformité Légale :</b> <font color='{ThemeManager.get_color_hex('danger')}'>"
                    f"Plafond légal dépassé ! Soumis aux cotisations sociales ONSS.</font>"
                )

        spn_daily.valueChanged.connect(calculer)
        spn_annual.valueChanged.connect(calculer)
        calculer()

        self._ajouter_pied(dlg, lay, "volontaires", "Guide Volontaires", "Consulter les plafonds légaux des défraiements de volontaires")
        dlg.exec()

    def _calculateur_amortissements_dialog(self):
        dlg, lay = self._creer_dialogue(
            "Calculateur d'Amortissements Linéaires",
            "Tableau d'Amortissement du Matériel et Équipements", 500, 360
        )

        f_lay = QFormLayout()
        spn_val = QDoubleSpinBox()
        spn_val.setRange(1.0, 100000.0)
        spn_val.setValue(1500.0)
        spn_val.setSuffix(" €")

        spn_dur = QSpinBox()
        spn_dur.setRange(1, 30)
        spn_dur.setValue(5)
        spn_dur.setSuffix(" ans")

        f_lay.addRow("Valeur d'acquisition (€) :", spn_val)
        f_lay.addRow("Durée d'amortissement :", spn_dur)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        def calculer():
            ann = DepreciationCalculator.linear_annual(spn_val.value(), spn_dur.value())
            lbl_res.setText(
                f"<b>Dotation annuelle aux amortissements :</b> "
                f"<font color='{ThemeManager.get_color_hex('info')}'><b>{_fmt_eur(ann)} / an</b></font>"
            )

        spn_val.valueChanged.connect(calculer)
        spn_dur.valueChanged.connect(calculer)
        calculer()

        self._ajouter_pied(dlg, lay)
        dlg.exec()

    # ------------------------------------------------------------------
    # Rafraîchissement
    # ------------------------------------------------------------------
    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("satellites"))
        has_ex = SessionManager.get_path("meta.json").exists() or SessionManager.get_path("journal.json").exists()
        if has_ex:
            ca, avoir = self._charger_chiffres_exercice()
            tva = VATCalculator.check_threshold(float(ca))
            ipm = HeritageTaxCalculator.calculate_tax(float(max(avoir, Decimal(0))))

            seuil_ipm = _fmt_eur(HeritageTaxCalculator.EXEMPTION_THRESHOLD)
            if ipm["is_exempt"]:
                statut_ipm = f"Exonéré (Avoir inférieur à {seuil_ipm})"
            else:
                statut_ipm = f"Taxe due : {_fmt_eur(ipm['tax_due'])}"

            satellites = [
                {
                    "nom": "Régime Franchise TVA (Art. 56bis)",
                    "plafond": f"{_fmt_eur(VATCalculator.VAT_EXEMPTION_THRESHOLD)} / an",
                    "desc": "Chiffre d'affaires annuel soumis (recettes de l'exercice)",
                    "montant": float(ca),
                    "statut": tva["status"]
                },
                {
                    "nom": "Taxe sur le Patrimoine (IPM)",
                    "plafond": f"{seuil_ipm} exonéré",
                    "desc": "Avoir net global (soldes initiaux + résultat de l'exercice)",
                    "montant": float(avoir),
                    "statut": statut_ipm
                },
                {
                    "nom": "Plafond Indemnités Volontaires",
                    "plafond": f"{_fmt_eur(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)} / an",
                    "desc": "Maximum journalier par volontaire",
                    "montant": VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE,
                    "statut": f"Plafond : {_fmt_eur(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)} / jour"
                }
            ]
            self.satellites_data = satellites
            rows = []
            for item in satellites:
                nom_item = TableManager.format_cell_item(item.get("nom", "—"))
                plaf_item = TableManager.format_cell_item(item.get("plafond", "—"), align="center")
                desc_item = TableManager.format_cell_item(item.get("desc", "—"))
                amt_item = TableManager.format_amount_item(item.get("montant", 0), prefix_sign=False)
                st_item = TableManager.format_status_item(item.get("statut", "—"), align="center")
                rows.append([nom_item, plaf_item, desc_item, amt_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            self.satellites_data = []
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun exercice ouvert. Ouvrez un exercice .asbel pour afficher les calculs.")
