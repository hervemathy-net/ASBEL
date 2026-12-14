"""
Budget dialogs — dialog to enter the forecast budget of the fiscal year.
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal

from core.managers.budget import BudgetManager
from core.managers.i18n import I18nManager
from core.utils.money import to_money
from ui.components.material_table import MaterialTable
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import QDoubleSpinBox, QHBoxLayout, QLabel, QVBoxLayout
from ui.utils.assets import apply_window_icon


def _format_euro(value: Decimal) -> str:
    """Format an amount as ``1 234,50 €``."""
    return f"{value:,.2f}".replace(",", " ").replace(".", ",") + " €"


def edit_budget(parent_widget, on_updated=None):
    """
    Enter the forecast budget: one planned amount per income or expense account.

    An amount of zero means that the account is not budgeted.

    Args:
        parent_widget: widget the dialog is attached to.
        on_updated: callback called once the budget has been saved.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("budget_forecast_title")):
        return

    dlg = DialogManager.create_dialog(
        parent_widget, I18nManager.tr("budget_forecast_title"), min_width=720, min_height=560
    )
    dlg.setWindowTitle(I18nManager.tr("bd_window"))
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("bd_header"))
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    hint = QLabel(I18nManager.tr("bd_hint"))
    hint.setObjectName("subText")
    hint.setWordWrap(True)
    lay.addWidget(hint)

    accounts = BudgetManager.get_accounts()
    amounts = BudgetManager.load_amounts()
    spinners = {}

    table = MaterialTable(
        [
            I18nManager.tr("col_account"),
            I18nManager.tr("bd_col_label"),
            I18nManager.tr("bd_col_type"),
            I18nManager.tr("bd_col_amount"),
        ]
    )
    table.setRowCount(len(accounts))

    lbl_totals = QLabel()
    lbl_totals.setObjectName("subText")

    def update_totals():
        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")
        for account in accounts:
            value = to_money(spinners[account["code"]].value())
            if account["kind"] == "income":
                total_income += value
            else:
                total_expense += value
        lbl_totals.setText(
            I18nManager.tr("bd_totals").format(
                income=_format_euro(total_income),
                expense=_format_euro(total_expense),
                balance=_format_euro(total_income - total_expense),
            )
        )

    for row, account in enumerate(accounts):
        table.setItem(row, 0, TableManager.format_cell_item(account["code"]))
        table.setItem(row, 1, TableManager.format_cell_item(account["label"]))
        kind_label = I18nManager.tr("income" if account["kind"] == "income" else "expense")
        table.setItem(row, 2, TableManager.format_cell_item(kind_label))

        spin = QDoubleSpinBox()
        spin.setRange(0.0, 1000000.0)
        spin.setDecimals(2)
        spin.setSuffix(" €")
        spin.setValue(float(amounts.get(account["code"], Decimal("0.00"))))
        spin.valueChanged.connect(lambda _value: update_totals())
        table.setCellWidget(row, 3, spin)
        spinners[account["code"]] = spin

        # The row must be as tall as the field (QSS minimum height included), otherwise the field is cut off
        spin.ensurePolished()
        table.setRowHeight(row, max(table.rowHeight(row), spin.sizeHint().height() + 6))

    lay.addWidget(table.get_widget(dlg), 1)
    lay.addWidget(lbl_totals)
    update_totals()

    def save_budget():
        BudgetManager.save_amounts({code: to_money(spin.value()) for code, spin in spinners.items()})
        if on_updated:
            on_updated()
        show_message(dlg, I18nManager.tr("budget_forecast_title"), I18nManager.tr("bd_saved"), "success")
        dlg.accept()

    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=save_budget)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()
