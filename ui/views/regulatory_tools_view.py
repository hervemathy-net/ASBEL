"""
Regulatory Tools View — ASB€L
Belgian regulatory calculators: VAT franchise, heritage tax, volunteer allowances and depreciation.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from decimal import Decimal

from core.calculators.regulatory import (
    DepreciationCalculator,
    HeritageTaxCalculator,
    VATCalculator,
    VolunteerExpenseCalculator,
)
from core.managers.fixed_assets import FixedAssetManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.fixed_asset import FixedAsset
from core.utils.filenames import JOURNAL_FILE, META_FILE
from core.utils.money import quantize_money, to_decimal
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_entry_details
from ui.dialogs.messages import ask_confirmation, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.help import HelpManager
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QVBoxLayout,
)


def _format_eur(value) -> str:
    """Format an amount in euros: 1 234,50 €."""
    return f"{quantize_money(to_decimal(value)):,.2f} €".replace(",", " ").replace(".", ",")


class RegulatoryToolsView(BaseResponsiveView):
    """View listing the Belgian regulatory calculators (VAT, heritage tax, volunteers, depreciation)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.tools_data = []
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

        self.vat_button = create_button(I18nManager.tr("vat_franchise_calc"), role="secondary", icon="calculator", on_click=self._vat_dialog)
        self.heritage_button = create_button(I18nManager.tr("patrimony_tax_calc"), role="secondary", icon="reports", on_click=self._heritage_tax_dialog)
        self.volunteer_button = create_button(I18nManager.tr("volunteers_calc"), role="secondary", icon="members", on_click=self._volunteer_dialog)
        self.depreciation_button = create_button(I18nManager.tr("depreciation_calc"), role="secondary", icon="calendar", on_click=self._depreciation_dialog)
        self.assets_button = create_button(I18nManager.tr("rt_assets_button"), role="secondary", icon="reports", on_click=self._assets_dialog)

        buttons = [self.vat_button, self.heritage_button, self.volunteer_button, self.depreciation_button, self.assets_button]
        actions_layout.addWidget(ResponsiveGrid(buttons, actions_frame))
        self.content_layout.addWidget(actions_frame)

        self.material_table = MaterialTable(self._get_headers())
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the regulatory modules table."""
        keys = ("rt_col_module", "rt_col_ceiling", "rt_col_description", "rt_col_amount", "rt_col_status")
        return [I18nManager.tr(key) for key in keys]

    def _per_year(self, value) -> str:
        """Return an amount followed by the translated "per year" mention."""
        return I18nManager.tr("rt_per_year").format(amount=_format_eur(value))

    def _get_vat_status(self, exceeded: bool) -> str:
        """Return the translated status of the VAT franchise threshold."""
        return I18nManager.tr("rt_vat_exceeded" if exceeded else "rt_vat_ok")

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("satellites"))
        self.subtitle_label.setText(I18nManager.tr("rt_subtitle"))

        buttons = (
            (self.vat_button, "vat_franchise_calc", "rt_vat_tooltip"),
            (self.heritage_button, "patrimony_tax_calc", "rt_heritage_tooltip"),
            (self.volunteer_button, "volunteers_calc", "rt_volunteer_tooltip"),
            (self.depreciation_button, "depreciation_calc", "rt_depreciation_tooltip"),
            (self.assets_button, "rt_assets_button", "rt_assets_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            button.setToolTip(I18nManager.tr(tooltip_key))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _on_cell_double_clicked(self, row, col):
        if not self.tools_data or row < 0 or row >= len(self.tools_data):
            return
        tool = self.tools_data[row]
        show_entry_details(self, tool, sheet_type="regulatory_tools")

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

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

        total_income = sum((to_decimal(x.get("income")) for x in journal if isinstance(x, dict)), Decimal(0))
        total_expense = sum((to_decimal(x.get("expense")) for x in journal if isinstance(x, dict)), Decimal(0))
        initial_treasury = to_decimal(meta.get("initial_bank_balance")) + to_decimal(meta.get("initial_cash_balance"))
        return quantize_money(total_income), quantize_money(initial_treasury + total_income - total_expense)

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
        dlg, lay = self._create_dialog(I18nManager.tr("rt_vat_window"), I18nManager.tr("rt_vat_header"), 500, 360)

        f_lay = QFormLayout()
        spn_turnover = QDoubleSpinBox()
        spn_turnover.setRange(0.0, 1000000.0)
        spn_turnover.setValue(float(turnover))
        spn_turnover.setSuffix(" €")

        f_lay.addRow(I18nManager.tr("rt_vat_turnover"), spn_turnover)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        result_title = I18nManager.tr("rt_result_title")
        ceiling_label = I18nManager.tr("rt_legal_ceiling")
        status_label = I18nManager.tr("rt_status_label")
        ceiling_text = self._per_year(VATCalculator.VAT_EXEMPTION_THRESHOLD)

        def recompute():
            res = VATCalculator.check_threshold(spn_turnover.value())
            status_color = ThemeManager.get_color_hex("danger" if res["exceeded"] else "success")
            status_text = self._get_vat_status(res["exceeded"])
            lbl_res.setText(
                f"<b>{result_title}</b><br><br>"
                f"• {ceiling_label} <b>{ceiling_text}</b><br>"
                f"• {status_label} <b><font color='{status_color}'>{status_text}</font></b>"
            )

        spn_turnover.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay, "tva", I18nManager.tr("rt_help_vat"), I18nManager.tr("rt_help_vat_tooltip"))
        dlg.exec()

    def _heritage_tax_dialog(self):
        _, net_assets = self._load_figures()
        dlg, lay = self._create_dialog(I18nManager.tr("rt_heritage_window"), I18nManager.tr("rt_heritage_header"), 500, 360)

        f_lay = QFormLayout()
        spn_assets = QDoubleSpinBox()
        spn_assets.setRange(0.0, 10000000.0)
        spn_assets.setValue(float(max(net_assets, Decimal(0))))
        spn_assets.setSuffix(" €")

        f_lay.addRow(I18nManager.tr("rt_heritage_assets"), spn_assets)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        threshold_str = _format_eur(HeritageTaxCalculator.EXEMPTION_THRESHOLD)
        status_label = I18nManager.tr("rt_heritage_status")
        exempt_text = I18nManager.tr("rt_heritage_exempt").format(threshold=threshold_str)
        due_label = I18nManager.tr("rt_tax_due_label")
        rate_text = I18nManager.tr("rt_tax_rate").format(threshold=threshold_str)

        def recompute():
            res = HeritageTaxCalculator.calculate_tax(spn_assets.value())
            if res["is_exempt"]:
                lbl_res.setText(f"<b>{status_label}</b> <font color='{ThemeManager.get_color_hex('success')}'>{exempt_text}</font>")
            else:
                lbl_res.setText(
                    f"<b>{status_label}</b> {due_label} <b><font color='{ThemeManager.get_color_hex('danger')}'>"
                    f"{_format_eur(res['tax_due'])}</font></b> {rate_text}"
                )

        spn_assets.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay, "ipm", I18nManager.tr("rt_help_ipm"), I18nManager.tr("rt_help_ipm_tooltip"))
        dlg.exec()

    def _volunteer_dialog(self):
        dlg, lay = self._create_dialog(I18nManager.tr("rt_volunteer_window"), I18nManager.tr("rt_volunteer_header"), 520, 380)

        f_lay = QFormLayout()
        spn_daily = QDoubleSpinBox()
        spn_daily.setRange(0.0, 500.0)
        spn_daily.setValue(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)
        spn_daily.setSuffix(" €")

        spn_annual = QDoubleSpinBox()
        spn_annual.setRange(0.0, 10000.0)
        spn_annual.setValue(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)
        spn_annual.setSuffix(" €")

        f_lay.addRow(I18nManager.tr("rt_volunteer_daily"), spn_daily)
        f_lay.addRow(I18nManager.tr("rt_volunteer_annual"), spn_annual)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        max_daily = _format_eur(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)
        max_annual = _format_eur(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE)
        compliance_label = I18nManager.tr("rt_compliance_label")
        ok_text = I18nManager.tr("rt_volunteer_ok").format(daily=max_daily, annual=max_annual)
        exceeded_text = I18nManager.tr("rt_volunteer_exceeded")

        def recompute():
            res = VolunteerExpenseCalculator.validate_allowance(spn_daily.value(), spn_annual.value())
            if res["compliant"]:
                lbl_res.setText(f"<b>{compliance_label}</b> <font color='{ThemeManager.get_color_hex('success')}'>{ok_text}</font>")
            else:
                lbl_res.setText(f"<b>{compliance_label}</b> <font color='{ThemeManager.get_color_hex('danger')}'>{exceeded_text}</font>")

        spn_daily.valueChanged.connect(recompute)
        spn_annual.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay, "volontaires", I18nManager.tr("rt_help_volunteer"), I18nManager.tr("rt_help_volunteer_tooltip"))
        dlg.exec()

    def _depreciation_dialog(self):
        dlg, lay = self._create_dialog(I18nManager.tr("rt_depreciation_window"), I18nManager.tr("rt_depreciation_header"), 500, 360)

        f_lay = QFormLayout()
        spn_value = QDoubleSpinBox()
        spn_value.setRange(1.0, 100000.0)
        spn_value.setValue(1500.0)
        spn_value.setSuffix(" €")

        spn_duration = QSpinBox()
        spn_duration.setRange(1, 30)
        spn_duration.setValue(5)
        spn_duration.setSuffix(I18nManager.tr("rt_years_suffix"))

        f_lay.addRow(I18nManager.tr("rt_dep_value"), spn_value)
        f_lay.addRow(I18nManager.tr("rt_dep_duration"), spn_duration)
        lay.addLayout(f_lay)

        lbl_res = QLabel()
        lbl_res.setWordWrap(True)
        lay.addWidget(lbl_res)

        result_label = I18nManager.tr("rt_dep_result")

        def recompute():
            annual = DepreciationCalculator.linear_annual(spn_value.value(), spn_duration.value())
            lbl_res.setText(f"<b>{result_label}</b> <font color='{ThemeManager.get_color_hex('info')}'><b>{self._per_year(annual)}</b></font>")

        spn_value.valueChanged.connect(recompute)
        spn_duration.valueChanged.connect(recompute)
        recompute()

        self._add_footer(dlg, lay)
        dlg.exec()

    # ------------------------------------------------------------------
    # Fixed assets register
    # ------------------------------------------------------------------
    def _has_fiscal_year(self) -> bool:
        """Return True when a fiscal year is open in the session."""
        return SessionManager.get_path(META_FILE).exists() or SessionManager.get_path(JOURNAL_FILE).exists()

    def _active_year(self) -> int:
        """Return the year of the active fiscal year, or the current year when none is open."""
        meta = read_session_json(META_FILE, {})
        try:
            return int(meta["year"])
        except (KeyError, TypeError, ValueError):
            return datetime.date.today().year

    def _ensure_editable(self) -> bool:
        """Return True when the fiscal year is open and not frozen; otherwise explain why the register is locked."""
        if not self._has_fiscal_year():
            show_message(self, I18nManager.tr("fw_required_dialog"), I18nManager.tr("rt_empty_table"), "warning")
            return False
        meta = read_session_json(META_FILE, {})
        if isinstance(meta, dict) and meta.get("frozen"):
            action = I18nManager.tr("rt_assets_action")
            show_message(self, I18nManager.tr("mw_freeze_title"), I18nManager.tr("fw_frozen_text").format(action=action), "warning")
            return False
        return True

    def _assets_dialog(self):
        """Open the register of the fixed assets: add, edit and delete assets, with their residual value."""
        if not self._has_fiscal_year():
            show_message(self, I18nManager.tr("fw_required_dialog"), I18nManager.tr("rt_empty_table"), "warning")
            return

        year = self._active_year()
        dlg, lay = self._create_dialog(I18nManager.tr("rt_assets_window"), I18nManager.tr("rt_assets_header").format(year=year), 900, 560)

        hint = QLabel(I18nManager.tr("rt_assets_hint"))
        hint.setWordWrap(True)
        lay.addWidget(hint)

        header_keys = (
            "rt_assets_col_name",
            "rt_assets_col_date",
            "rt_assets_col_value",
            "rt_assets_col_years",
            "rt_assets_col_depreciation",
            "rt_assets_col_residual",
        )
        table = MaterialTable([I18nManager.tr(key) for key in header_keys])
        lay.addWidget(table)

        totals_label = QLabel()
        totals_label.setWordWrap(True)
        lay.addWidget(totals_label)

        assets = FixedAssetManager.load_assets()

        def refresh():
            rows = [
                [
                    TableManager.format_cell_item(asset.name),
                    TableManager.format_cell_item(asset.acquisition_date, align="center"),
                    TableManager.format_amount_item(float(asset.acquisition_value), prefix_sign=False),
                    TableManager.format_cell_item(str(asset.depreciation_years), align="center"),
                    TableManager.format_amount_item(float(asset.depreciation_for_year(year)), prefix_sign=False),
                    TableManager.format_amount_item(float(asset.residual_value(year)), prefix_sign=False),
                ]
                for asset in assets
            ]
            TableManager.populate_table(table, rows, empty_message=I18nManager.tr("rt_assets_empty"))
            summary = FixedAssetManager.summarize(assets, year)
            totals_label.setText(
                I18nManager.tr("rt_assets_totals").format(
                    opening=_format_eur(summary["opening"]),
                    acquisitions=_format_eur(summary["acquisitions"]),
                    depreciation=_format_eur(summary["depreciation"]),
                    closing=_format_eur(summary["closing"]),
                )
            )

        def persist():
            if not FixedAssetManager.save_assets(assets):
                show_message(dlg, I18nManager.tr("error"), I18nManager.tr("rt_assets_save_failed"), "error")
            refresh()

        def selected_index() -> int | None:
            row = table.currentRow()
            if 0 <= row < len(assets):
                return row
            show_message(dlg, I18nManager.tr("jr_select_title"), I18nManager.tr("rt_assets_select"), "info")
            return None

        def add_asset():
            if not self._ensure_editable():
                return
            asset = self._asset_form(year)
            if asset is not None:
                assets.append(asset)
                persist()

        def edit_asset():
            if not self._ensure_editable():
                return
            index = selected_index()
            if index is None:
                return
            asset = self._asset_form(year, assets[index])
            if asset is not None:
                assets[index] = asset
                persist()

        def delete_asset():
            if not self._ensure_editable():
                return
            index = selected_index()
            if index is None:
                return
            message = I18nManager.tr("rt_assets_delete_confirm").format(name=assets[index].name)
            if ask_confirmation(dlg, I18nManager.tr("rt_assets_delete_title"), message):
                del assets[index]
                persist()

        b_lay = QHBoxLayout()
        b_lay.addWidget(create_button(I18nManager.tr("add"), role="secondary", on_click=add_asset))
        b_lay.addWidget(create_button(I18nManager.tr("edit"), role="secondary", on_click=edit_asset))
        b_lay.addWidget(create_button(I18nManager.tr("delete"), role="secondary", on_click=delete_asset))
        b_lay.addStretch()
        b_lay.addWidget(create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept))
        lay.addLayout(b_lay)

        refresh()
        dlg.exec()
        self.refresh_data()

    def _asset_form(self, year: int, asset: FixedAsset | None = None) -> FixedAsset | None:
        """Ask for the details of an asset (new one or edition); return it, or None when cancelled."""
        dlg, lay = self._create_dialog(I18nManager.tr("rt_asset_form_window"), I18nManager.tr("rt_asset_form_header"), 460, 320)

        today = datetime.date.today()
        default_date = today if today.year == year else datetime.date(year, 1, 1)

        form = QFormLayout()
        edt_name = QLineEdit(asset.name if asset else "")
        edt_date = QLineEdit(asset.acquisition_date if asset else default_date.isoformat())
        edt_date.setPlaceholderText(I18nManager.tr("sr_date_hint"))

        spn_value = QDoubleSpinBox()
        spn_value.setRange(0.01, 10000000.0)
        spn_value.setValue(float(asset.acquisition_value) if asset else 1500.0)
        spn_value.setSuffix(" €")

        spn_years = QSpinBox()
        spn_years.setRange(1, 50)
        spn_years.setValue(asset.depreciation_years if asset else 5)
        spn_years.setSuffix(I18nManager.tr("rt_years_suffix"))

        form.addRow(I18nManager.tr("rt_asset_field_name"), edt_name)
        form.addRow(I18nManager.tr("rt_asset_field_date"), edt_date)
        form.addRow(I18nManager.tr("rt_dep_value"), spn_value)
        form.addRow(I18nManager.tr("rt_dep_duration"), spn_years)
        lay.addLayout(form)

        result: list[FixedAsset] = []

        def validate_and_accept():
            name = edt_name.text().strip()
            if not name:
                show_message(dlg, I18nManager.tr("gov_required_title"), I18nManager.tr("rt_asset_name_required"), "warning")
                return
            try:
                acquired = datetime.date.fromisoformat(edt_date.text().strip())
            except ValueError:
                show_message(dlg, I18nManager.tr("ld_date_invalid_title"), I18nManager.tr("rt_asset_date_invalid"), "warning")
                return
            result.append(
                FixedAsset(
                    name=name,
                    acquisition_date=acquired.isoformat(),
                    acquisition_value=quantize_money(to_decimal(spn_value.value())),
                    depreciation_years=spn_years.value(),
                    pcmn_code=asset.pcmn_code if asset else "240000",
                )
            )
            dlg.accept()

        b_lay = QHBoxLayout()
        b_lay.addStretch()
        b_lay.addWidget(create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject))
        b_lay.addWidget(create_button(I18nManager.tr("save"), role="primary", on_click=validate_and_accept))
        lay.addLayout(b_lay)

        dlg.exec()
        return result[0] if result else None

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------
    def refresh_data(self):
        """Rebuild the table of regulatory modules from the active fiscal year (empty table when none is open)."""
        self.retranslate_ui()
        has_fiscal_year = SessionManager.get_path(META_FILE).exists() or SessionManager.get_path(JOURNAL_FILE).exists()
        if has_fiscal_year:
            turnover, net_assets = self._load_figures()
            vat = VATCalculator.check_threshold(float(turnover))
            heritage = HeritageTaxCalculator.calculate_tax(float(max(net_assets, Decimal(0))))

            fixed_assets = FixedAssetManager.load_assets()
            assets_summary = FixedAssetManager.summarize(fixed_assets, self._active_year())

            heritage_threshold = _format_eur(HeritageTaxCalculator.EXEMPTION_THRESHOLD)
            if heritage["is_exempt"]:
                heritage_status = I18nManager.tr("rt_status_exempt").format(threshold=heritage_threshold)
            else:
                heritage_status = I18nManager.tr("rt_status_tax_due").format(amount=_format_eur(heritage["tax_due"]))

            tools = [
                {
                    "name": I18nManager.tr("rt_tool_vat"),
                    "ceiling": self._per_year(VATCalculator.VAT_EXEMPTION_THRESHOLD),
                    "description": I18nManager.tr("rt_desc_vat"),
                    "amount": float(turnover),
                    "status": self._get_vat_status(vat["exceeded"]),
                },
                {
                    "name": I18nManager.tr("rt_tool_heritage"),
                    "ceiling": I18nManager.tr("rt_exempt_ceiling").format(amount=heritage_threshold),
                    "description": I18nManager.tr("rt_desc_heritage"),
                    "amount": float(net_assets),
                    "status": heritage_status,
                },
                {
                    "name": I18nManager.tr("rt_tool_volunteer"),
                    "ceiling": self._per_year(VolunteerExpenseCalculator.MAX_ANNUAL_ALLOWANCE),
                    "description": I18nManager.tr("rt_desc_volunteer"),
                    "amount": VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE,
                    "status": I18nManager.tr("rt_status_daily_cap").format(amount=_format_eur(VolunteerExpenseCalculator.MAX_DAILY_ALLOWANCE)),
                },
                {
                    "name": I18nManager.tr("rt_tool_assets"),
                    "ceiling": "—",
                    "description": I18nManager.tr("rt_desc_assets"),
                    "amount": float(assets_summary["closing"]),
                    "status": I18nManager.tr("rt_status_assets").format(
                        count=len(fixed_assets), depreciation=_format_eur(assets_summary["depreciation"])
                    ),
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
            TableManager.populate_table(self.material_table, rows)
        else:
            self.tools_data = []
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("rt_empty_table"))
