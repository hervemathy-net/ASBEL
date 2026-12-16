"""
Clean data table, fully responsive AND resizable with the mouse.
Supports file drag and drop.

Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import inspect

from core.managers.session import SessionManager
from ui.qt_compat import QHeaderView, Qt, QTableWidget, QTableWidgetItem


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in material_table.py: {err}")


MIN_COLUMN_WIDTH = 60
MAX_AUTO_COLUMN_WIDTH = 360
CELL_PADDING = 16


class MaterialTable(QTableWidget):
    def __init__(self, headers=None, parent=None):
        super().__init__(parent)
        # True while the table itself changes column widths (not the user)
        self._is_adapting = False
        # True once the user has resized a column with the mouse
        self._has_manual_widths = False
        # True once a view has set explicit column ratios
        self._has_ratios = False
        # True while the columns are wider than the viewport (horizontal scrolling)
        self._is_scrolling = False
        # Row currently highlighted as the target of a file drag (-1 when none)
        self._drop_row = -1
        if headers:
            self.setColumnCount(len(headers))
            self.setHorizontalHeaderLabels(headers)

        # Enable file drag and drop
        self.setAcceptDrops(True)
        self._file_drop_callback = None

        # Disable direct cell editing (double click or typing)
        if hasattr(self, "setEditTriggers") and hasattr(QTableWidget, "NoEditTriggers"):
            self.setEditTriggers(QTableWidget.NoEditTriggers)

        # Disable the corner button (black square)
        if hasattr(self, "setCornerButtonEnabled"):
            self.setCornerButtonEnabled(False)

        header = self.horizontalHeader()
        # Interactive: allows manual resizing with the mouse on ALL borders
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setStretchLastSection(False)
        header.sectionResized.connect(self._on_section_resized)

        # Smooth horizontal scrolling when the columns are wider than the viewport
        if hasattr(self, "setHorizontalScrollMode") and hasattr(QTableWidget, "ScrollPerPixel"):
            self.setHorizontalScrollMode(QTableWidget.ScrollPerPixel)

        self.setAlternatingRowColors(True)
        self.setMinimumHeight(180)

    def set_file_drop_callback(self, callback):
        """Set the callback called when files are dropped on the table."""
        self._file_drop_callback = callback

    def set_column_ratios(self, ratios):
        """
        Set the relative width of each column.

        The table keeps these proportions when it is resized, so a small value gives a narrow column.

        Args:
            ratios: One positive number per column, in column order.
        """
        self._has_ratios = True
        self._is_adapting = True
        try:
            for col, ratio in enumerate(ratios[: self.columnCount()]):
                self.setColumnWidth(col, max(1, int(ratio)))
        finally:
            self._is_adapting = False

    def fit_columns_to_content(self):
        """
        Give each column a width based on its header and content, then fill the viewport.

        Wide columns get more room and narrow ones (dates, amounts) less. Columns stay
        resizable with the mouse. Nothing is done once the user has resized a column or
        a view has set explicit ratios.
        """
        if self._has_ratios or self._has_manual_widths:
            return
        cols = self.columnCount()
        if cols == 0 or self.rowCount() == 0:
            return

        header = self.horizontalHeader()
        self._is_adapting = True
        try:
            for c in range(cols):
                if self.isColumnHidden(c):
                    continue
                hint = max(self.sizeHintForColumn(c), header.sectionSizeHint(c)) + CELL_PADDING
                self.setColumnWidth(c, min(max(hint, MIN_COLUMN_WIDTH), MAX_AUTO_COLUMN_WIDTH))
        finally:
            self._is_adapting = False
        self._adapt_column_widths()

    def _on_section_resized(self, _column, old_size, new_size):
        """
        Remember that the user resized a column by hand.

        When the columns become wider than the viewport, the table switches to horizontal
        scrolling and keeps the widths chosen by the user.
        """
        if self._is_adapting or old_size == new_size:
            return
        self._has_manual_widths = True
        viewport = self.viewport()
        viewport_width = viewport.width() if viewport else self.width()
        total_width = sum(self.columnWidth(c) for c in range(self.columnCount()))
        self._is_scrolling = total_width > viewport_width

    @staticmethod
    def _event_position(event):
        """Return the position of a drag or drop event as a QPoint (Qt5/Qt6 compatible)."""
        return event.position().toPoint() if hasattr(event, "position") else event.pos()

    def _highlight_drop_row(self, event):
        """
        Highlight the row under the cursor as the target of the file drag.

        Args:
            event: The drag enter or drag move event.
        """
        row = self.rowAt(self._event_position(event).y())
        if row == self._drop_row:
            return
        self._drop_row = row
        if row >= 0:
            self.selectRow(row)
        else:
            self.clearSelection()

    def _clear_drop_highlight(self):
        """Remove the drop target highlight, if any."""
        if self._drop_row != -1:
            self._drop_row = -1
            self.clearSelection()

    def dragEnterEvent(self, event):
        if event.mimeData() and event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._highlight_drop_row(event)
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData() and event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._highlight_drop_row(event)
        else:
            super().dragMoveEvent(event)

    def dragLeaveEvent(self, event):
        self._clear_drop_highlight()
        super().dragLeaveEvent(event)

    def dropEvent(self, event):
        if event.mimeData() and event.mimeData().hasUrls():
            event.acceptProposedAction()
            self._clear_drop_highlight()
            urls = event.mimeData().urls()
            file_paths = []
            for u in urls:
                p = u.toLocalFile()
                if p:
                    file_paths.append(p)

            if file_paths and callable(self._file_drop_callback):
                try:
                    sig = inspect.signature(self._file_drop_callback)
                    params = len(sig.parameters)
                    if params == 3:
                        pos = self._event_position(event)
                        row = self.rowAt(pos.y())
                        col = self.columnAt(pos.x())
                        self._file_drop_callback(file_paths, row, col)
                    else:
                        self._file_drop_callback(file_paths)
                except Exception:
                    try:
                        self._file_drop_callback(file_paths)
                    except Exception as err:
                        _log_ignored(err)
        else:
            super().dropEvent(event)

    def showEvent(self, event):
        super().showEvent(event)
        self._adapt_column_widths()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._adapt_column_widths()

    def _adapt_column_widths(self):
        if self._is_scrolling:
            return
        self._is_adapting = True
        try:
            self._scale_widths()
        finally:
            self._is_adapting = False

    def _scale_widths(self):
        cols = self.columnCount()
        if cols == 0:
            return

        vp = self.viewport()
        vw = vp.width() if vp else self.width()
        if vw <= 50:
            return

        min_w = MIN_COLUMN_WIDTH
        total_min = min_w * cols

        col_widths = [self.columnWidth(c) for c in range(cols)]
        current_sum = sum(col_widths)

        if current_sum <= 0:
            # First assignment: equal split
            col_w = max(min_w, vw // cols)
            for c in range(cols):
                self.setColumnWidth(c, col_w)
            return

        if vw <= total_min:
            # Window too narrow: every column at min_w, automatic horizontal scrolling
            for c in range(cols):
                self.setColumnWidth(c, min_w)
            return

        # Proportional widths without overflow
        raw = [(w / float(current_sum)) * vw for w in col_widths]
        new_widths = [max(min_w, int(r)) for r in raw]

        # Pixel-exact adjustment so that the sum is EXACTLY equal to vw
        diff = vw - sum(new_widths)
        if diff > 0:
            remainders = [(raw[i] - new_widths[i], i) for i in range(cols)]
            remainders.sort(key=lambda x: x[0], reverse=True)
            idx = 0
            while diff > 0:
                c = remainders[idx % cols][1]
                new_widths[c] += 1
                diff -= 1
                idx += 1
        elif diff < 0:
            idx = 0
            attempts = 0
            while diff < 0 and attempts < cols * 10:
                c = idx % cols
                if new_widths[c] > min_w:
                    new_widths[c] -= 1
                    diff += 1
                idx += 1
                attempts += 1

        for c in range(cols):
            self.setColumnWidth(c, new_widths[c])

    def clear_cell_focus(self):
        self.clearSelection()
        self.setCurrentCell(-1, -1)
        self.clearFocus()

    def set_cell_item(self, row: int, col: int, text: str):
        item = QTableWidgetItem(str(text))
        if hasattr(Qt, "ItemIsSelectable") and hasattr(Qt, "ItemIsEnabled"):
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
        self.setItem(row, col, item)
        return item

    def get_widget(self, parent=None):
        return self
