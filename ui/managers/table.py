"""
TableManager — Gestionnaire Centralisé des Tableaux et Grilles de Données
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from ui.components.material_table import MaterialTable
from ui.managers.factory import create_button
from ui.managers.theme import ThemeManager
from ui.qt_compat import QColor, QPushButton, Qt, QTableWidgetItem


class TableManager:
    """
    Gestionnaire centralisé pour la création, la configuration et le peuplement
    de tous les tableaux de données de l'application (MaterialTable).
    """

    @staticmethod
    def get_widget(table, parent=None):
        if table is None:
            return None
        if hasattr(table, "get_widget"):
            return table.get_widget(parent)
        return table

    @staticmethod
    def create_table(headers: list[str], parent=None) -> MaterialTable:
        tbl = MaterialTable(headers=headers, parent=parent)
        return tbl

    @staticmethod
    def format_cell_item(text: str, align: str = "left", flags=None, tooltip: str | None = None) -> QTableWidgetItem:
        item = QTableWidgetItem(str(text or "—"))
        if hasattr(Qt, "ItemIsSelectable") and hasattr(Qt, "ItemIsEnabled"):
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)

        if align == "center" and hasattr(Qt, "AlignCenter"):
            item.setTextAlignment(Qt.AlignCenter)
        elif align == "right" and hasattr(Qt, "AlignRight") and hasattr(Qt, "AlignVCenter"):
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        elif hasattr(Qt, "AlignLeft") and hasattr(Qt, "AlignVCenter"):
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        if tooltip and hasattr(item, "setToolTip"):
            item.setToolTip(str(tooltip))

        return item

    @staticmethod
    def format_amount_item(amount: float, is_recipe: bool | None = None, prefix_sign: bool = True, show_sign: bool | None = None) -> QTableWidgetItem:
        amt = float(amount or 0.0)
        formatted = f"{amt:,.2f} €".replace(",", " ").replace(".", ",")

        use_sign = show_sign if show_sign is not None else prefix_sign

        if use_sign and amt != 0:
            if is_recipe is True or (is_recipe is None and amt > 0):
                formatted = f"+{formatted}"
            elif is_recipe is False or (is_recipe is None and amt < 0):
                formatted = f"-{abs(amt):,.2f} €".replace(",", " ").replace(".", ",")

        item = TableManager.format_cell_item(formatted, align="right")
        return item

    @staticmethod
    def format_status_item(status_text: str, status_type: str = "info", align: str = "center") -> QTableWidgetItem:
        """
        Build a status cell whose text color follows the active theme.

        Args:
            status_text: Text displayed in the cell.
            status_type: ``success``, ``warning``, ``danger`` or ``info``; any other value uses the neutral text color.
            align: ``left``, ``center`` or ``right``.
        """
        item = TableManager.format_cell_item(status_text, align=align)
        item.setForeground(QColor(ThemeManager.get_color_hex(status_type)))
        return item

    @staticmethod
    def mark_row(items: list, tooltip: str | None = None):
        """
        Highlight the cells of a row with the danger color of the active theme.

        Args:
            items: Cells of the row (``None`` entries are skipped).
            tooltip: Text shown when hovering a cell.
        """
        color = QColor(ThemeManager.get_color_hex("danger"))
        for item in items:
            if item is None:
                continue
            item.setForeground(color)
            if tooltip:
                item.setToolTip(tooltip)

    @staticmethod
    def create_cell_action_button(text: str, role: str = "secondary", icon: str | None = None, on_click=None) -> QPushButton:
        btn = create_button(text, role=role, icon=icon, on_click=on_click)
        btn.setStyleSheet("min-height: 24px; max-height: 26px; padding: 2px 8px; font-size: 11px;")
        return btn

    @staticmethod
    def populate_table(table: MaterialTable, rows_data: list, empty_message: str | None = None):
        if not table:
            return

        table.clearContents()
        empty_message = empty_message or I18nManager.tr("tb_empty")

        if rows_data:
            table.setRowCount(len(rows_data))
            for r, row_items in enumerate(rows_data):
                for c, item in enumerate(row_items):
                    if item is not None:
                        table.setItem(r, c, item)
            table.fit_columns_to_content()
        else:
            table.setRowCount(1)
            cols = table.columnCount()
            for c in range(cols):
                if c == cols // 2 or cols == 1 or c == 2:
                    table.setItem(0, c, TableManager.format_cell_item(empty_message, align="center"))
                else:
                    table.setItem(0, c, TableManager.format_cell_item("—", align="center"))
