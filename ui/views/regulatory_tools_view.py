"""
Regulatory Tools View — ASB€L v0.7.64
Belgian regulatory calculators: VAT franchise, heritage tax, volunteer allowances and depreciation.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from core.calculators.regulatory import (
    DepreciationCalculator,
    HeritageTaxCalculator,
    VATCalculator,
    VolunteerExpenseCalculator,
)
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import JOURNAL_FILE, META_FILE
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_entry_details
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


def _to_decimal(value) -> Decimal:
    """Convert a value to an exact ``Decimal`` (0 when the conversion fails)."""
    try:
        return Decimal(str(value if value not in (None, "") else 0))
    except (InvalidOperation, ValueError):
        return Decimal(0)


def _quantize(value: Decimal) -> Decimal:
    """Quantize to 2 decimals (ROUND_HALF_UP)."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _format_eur(value) -> str:
    """Format an amount in euros: 1 234,50 €."""
    return f"{_quantize(_to_decimal(value)):,.2f} €".replace(",", " ").replace(".", ",")


class RegulatoryToolsView(BaseResponsiveView):
    """View listing the Belgian regulatory calculators (VAT, heritage tax, volunteers, depreciation)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tools_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Fiscalité et Satellites Métier")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        subtitle = QLabel("<b>Calculateurs Réglementaires Belges :</b>")
        actions_layout.addWidget(subtitle)

        btn_vat = create_button(I18nManager.tr("vat_franchise_calc"), role="secondary", icon="calculator", on_click=self._vat_dialog)
        btn_heritage = create_button(I18nManager.tr("patrimony_tax_calc"), role="secondary", icon="reports", on_click=self._heritage_tax_dialog)
        btn_volunteers = create_button(I18nManager.tr("volunteers_calc"), role="secondary", icon="members", on_click=self._volunteer_dialog)
        btn_depreciation = create_button(I18nManager.tr("depreciation_calc"), role="secondary", icon="calendar", on_click=self._depreciation_dialog)

        grid = ResponsiveGrid([btn_vat, btn_heritage, btn_volunteers, btn_depreciation], actions_frame)
        actions_layout.addWidget(grid)
        self.content_layout.addWidget(actions_frame)

        self.mat_tbl = MaterialTable(
            ["Module / Outil Réglementaire", "Plafond Légitime", "Description / Base de calcul", "Seuil / Montant (€)", "Conformité Légale"]
        )
        table_widget = self.mat_tbl.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.tools_data or row < 0 or row >= len(self.tools_data):
            return
        tool = self.tools_data[row]
        show_entry_details(self, tool, sheet_type="regulatory_tools")

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    # ------------------------------------------------------------------
    # Data of the active fiscal year
    # ------------------------------------------------------------------
    def _load_figures(self):
        """Return ``(annual turnover, global net assets)`` computed from the active fiscal year."""
        journal = read_session_json(JOURNAL_FILE, [])
        meta = read_session_json(META_FILE, {})
        if not isinstance(journal, list):
            journal = []
        if not isinstance(meta, dict):
            meta = {}

        total_income = sum((_to_decimal(x.get("income")) for x in journal if isinstance(x, dict)), Decimal(0))
        total_expense = sum((_to_decimal(x.get("expense")) for x in journal if isinstance(x, dict)), Decimal(0))
        initial_treasury = _to_decimal(meta.get("initial_bank_balance")) + _to_decimal(meta.get("initial_cash_balance"))
        return _quantize(total_income), _quantize(initial_treasury + total_income - total_expense)

    # ------------------------------------------------------------------
    # Shared dialog factory
    # ------------------------------------------------------------------
    def _create_dialog(self, window_title: str, header_title: str, width: int, height: int):
        """Create a themed dialog with its title header; return ``(dialog, main layout)``."""
        dlg = DialogManager.create_dialog(self, window_title, min_width=width)
        dlg.resize(width, height)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel(f"<b>{header_title}</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)
        return dlg, lay

    def _add_footer(self, dlg, lay, topic_key: str | None = None, help_text: str = "", tooltip: str = ""):
        """Add the footer of a dialog: optional help button on the left, close button on the right."""
        b_lay = QHBoxLayout()
        if topic_key:
            btn_help = HelpManager.create_help_button(dlg, topic_key, text=help_text, tooltip=tooltip)
            b_lay.addWidget(btn_help)
        b_lay.addStretch()
        btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
        b_lay.addWidget(btn_close)
        lay.addLayout(b_lay)

    # ------------------------------------------------------------------
    # Calculators
    # ------------------------------------------------------------------
    def _vat_dialog(self):
        turnover, _ = self._load_figures()
        dlg, lay = self._create_dialog("Calculateur Régime Franchise TVA (Art. 56bis)", "Seuil de Franchise TVA Petite Entreprise", 500, 360)

        f_lay = QFormLayout()
        spn_turnover = QDoubleSpinBox()
        spn_turnover.setRange(0.0, 1000000.0)
        spn_turnover.setValue(float(turnover))
        spn_turnover.setSuffix(" €")

        f_lay.addRow("Chiffre d'affaires annuel soumis :", spn_turnover)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        def recompute():
            res = VATCalculator.check_threshold(spn_turnover.value())
            status_color = ThemeManager.get_color_hex("danger" if res["exceeded"] else "success")
            lbl_res.setText(
                f"<b>Résultat de la vérification :</b><br><br>"
                f"• Plafond légal : <b>{_format_eur(VATCalculator.VAT_EXEMPTION_THRESHOLD)} / an</b><br>"
                f"• Statut : <b><font color='{status_color}'>{res['status']}</font></b>"
            )

        spn_turnover.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay, "tva", "Guide TVA", "Consulter le guide du régime de franchise TVA")
        dlg.exec()

    def _heritage_tax_dialog(self):
        _, net_assets = self._load_figures()
        dlg, lay = self._create_dialog("Calculateur Taxe sur le Patrimoine (IPM)", "Simulation Taxe sur le Patrimoine des ASBL (IPM)", 500, 360)

        f_lay = QFormLayout()
        spn_assets = QDoubleSpinBox()
        spn_assets.setRange(0.0, 10000000.0)
        spn_assets.setValue(float(max(net_assets, Decimal(0))))
        spn_assets.setSuffix(" €")

        f_lay.addRow("Avoir net global au 31/12 :", spn_assets)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        threshold_str = _format_eur(HeritageTaxCalculator.EXEMPTION_THRESHOLD)

        def recompute():
            res = HeritageTaxCalculator.calculate_tax(spn_assets.value())
            if res["is_exempt"]:
                lbl_res.setText(
                    f"<b>Statut IPM :</b> <font color='{ThemeManager.get_color_hex('success')}'>"
                    f"Exonéré de Taxe sur le Patrimoine (Avoir inférieur à {threshold_str})</font>"
                )
            else:
                lbl_res.setText(
                    f"<b>Statut IPM :</b> Taxe due = <b><font color='{ThemeManager.get_color_hex('danger')}'>"
                    f"{_format_eur(res['tax_due'])}</font></b> "
                    f"(taux de 0,15 % sur la tranche au-delà de {threshold_str})"
                )

        spn_assets.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay, "ipm", "Guide IPM", "Consulter le guide de la taxe sur le patrimoine des ASBL")
        dlg.exec()

    def _volunteer_dialog(self):
        dlg, lay = self._create_dialog("Suivi des Plafonds d'Indemnités Volontaires", "Vérification des Plafonds Légaux pour Volontaires", 520, 380)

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

        max_daily = _format_eur(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)
        max_annual = _format_eur(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)

        def recompute():
            res = VolunteerExpenseCalculator.validate_allowance(spn_daily.value(), spn_annual.value())
            if res["compliant"]:
                lbl_res.setText(
                    f"<b>Conformité Légale :</b> <font color='{ThemeManager.get_color_hex('success')}'>"
                    f"Total conforme aux plafonds ONSS/Fisc (max {max_daily} par jour et {max_annual} par an)</font>"
                )
            else:
                lbl_res.setText(
                    f"<b>Conformité Légale :</b> <font color='{ThemeManager.get_color_hex('danger')}'>"
                    f"Plafond légal dépassé ! Soumis aux cotisations sociales ONSS.</font>"
                )

        spn_daily.valueChanged.connect(recompute)
        spn_annual.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay, "volontaires", "Guide Volontaires", "Consulter les plafonds légaux des défraiements de volontaires")
        dlg.exec()

    def _depreciation_dialog(self):
        dlg, lay = self._create_dialog("Calculateur d'Amortissements Linéaires", "Tableau d'Amortissement du Matériel et Équipements", 500, 360)

        f_lay = QFormLayout()
        spn_value = QDoubleSpinBox()
        spn_value.setRange(1.0, 100000.0)
        spn_value.setValue(1500.0)
        spn_value.setSuffix(" €")

        spn_duration = QSpinBox()
        spn_duration.setRange(1, 30)
        spn_duration.setValue(5)
        spn_duration.setSuffix(" ans")

        f_lay.addRow("Valeur d'acquisition (€) :", spn_value)
        f_lay.addRow("Durée d'amortissement :", spn_duration)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        def recompute():
            annual = DepreciationCalculator.linear_annual(spn_value.value(), spn_duration.value())
            lbl_res.setText(
                f"<b>Dotation annuelle aux amortissements :</b> <font color='{ThemeManager.get_color_hex('info')}'><b>{_format_eur(annual)} / an</b></font>"
            )

        spn_value.valueChanged.connect(recompute)
        spn_duration.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay)
        dlg.exec()

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------
    def refresh_data(self):
        """Rebuild the table of regulatory modules from the active fiscal year (empty table when none is open)."""
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("satellites"))
        has_fiscal_year = SessionManager.get_path(META_FILE).exists() or SessionManager.get_path(JOURNAL_FILE).exists()
        if has_fiscal_year:
            turnover, net_assets = self._load_figures()
            vat = VATCalculator.check_threshold(float(turnover))
            heritage = HeritageTaxCalculator.calculate_tax(float(max(net_assets, Decimal(0))))

            heritage_threshold = _format_eur(HeritageTaxCalculator.EXEMPTION_THRESHOLD)
            heritage_status = f"Exonéré (Avoir inférieur à {heritage_threshold})" if heritage["is_exempt"] else f"Taxe due : {_format_eur(heritage['tax_due'])}"

            tools = [
                {
                    "name": "Régime Franchise TVA (Art. 56bis)",
                    "ceiling": f"{_format_eur(VATCalculator.VAT_EXEMPTION_THRESHOLD)} / an",
                    "description": "Chiffre d'affaires annuel soumis (recettes de l'exercice)",
                    "amount": float(turnover),
                    "status": vat["status"],
                },
                {
                    "name": "Taxe sur le Patrimoine (IPM)",
                    "ceiling": f"{heritage_threshold} exonéré",
                    "description": "Avoir net global (soldes initiaux + résultat de l'exercice)",
                    "amount": float(net_assets),
                    "status": heritage_status,
                },
                {
                    "name": "Plafond Indemnités Volontaires",
                    "ceiling": f"{_format_eur(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)} / an",
                    "description": "Maximum journalier par volontaire",
                    "amount": VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE,
                    "status": f"Plafond : {_format_eur(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)} / jour",
                },
            ]
            self.tools_data = tools
            rows = []
            for tool in tools:
                rows.append(
                    [
                        TableManager.format_cell_item(tool.get("name", "—")),
                        TableManager.format_cell_item(tool.get("ceiling", "—"), align="center"),
                        TableManager.format_cell_item(tool.get("description", "—")),
                        TableManager.format_amount_item(tool.get("amount", 0), prefix_sign=False),
                        TableManager.format_status_item(tool.get("status", "—"), align="center"),
                    ]
                )
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            self.tools_data = []
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun exercice ouvert. Ouvrez un exercice .asbel pour afficher les calculs.")
