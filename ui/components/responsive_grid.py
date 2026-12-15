"""
Responsive grid component (4 -> 3 -> 2 -> 1 columns) without horizontal scrolling.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import math
import re

from core.managers.session import SessionManager
from ui.qt_compat import QGridLayout, QSize, QSizePolicy, QTimer, QWidget


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in responsive_grid.py: {err}")


class ResponsiveGrid(QWidget):
    def __init__(self, items=None, min_item_width=None, parent=None):
        # Compatibility: the views call ResponsiveGrid(items, container).
        # A QWidget given in 2nd position is therefore the parent, not a minimum width.
        if isinstance(min_item_width, QWidget):
            if parent is None:
                parent = min_item_width
            min_item_width = None
        super().__init__(parent)
        self.grid_layout = QGridLayout(self)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(10)
        self.items = items or []
        self.custom_min_item_width = min_item_width
        self._current_cols = -1
        self.setMinimumWidth(0)
        self._rearrange()

    def minimumSizeHint(self):
        return QSize(50, self.minimumHeight() or 38)

    def sizeHint(self):
        return QSize(100, self.minimumHeight() or 38)

    def set_items(self, items):
        self.items = items
        self._rearrange(force=True)

    def add_item(self, widget):
        self.items.append(widget)
        self._rearrange(force=True)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._rearrange()

    def showEvent(self, event):
        super().showEvent(event)
        # The window geometry is final only once the event loop runs: recompute then.
        QTimer.singleShot(0, self.refresh_layout)

    def refresh_layout(self):
        """Recompute the columns and the height, e.g. after the content of an item changed."""
        try:
            self._rearrange(force=True)
        except RuntimeError as err:
            # The underlying Qt object may already be deleted when the timer fires.
            _log_ignored(err)

    def _get_available_width(self):
        if self.window() and hasattr(self.window(), "width"):
            try:
                win_w = self.window().width()
                if isinstance(win_w, (int, float)) and win_w > 100:
                    return max(100, win_w - 280)
            except Exception as err:
                _log_ignored(err)

        curr = self.parentWidget()
        while curr:
            if hasattr(curr, "viewport") and callable(curr.viewport):
                try:
                    vw = curr.viewport().width()
                    if isinstance(vw, (int, float)) and vw > 100:
                        return vw
                except Exception as err:
                    _log_ignored(err)
            elif hasattr(curr, "width"):
                try:
                    pw = curr.width()
                    if isinstance(pw, (int, float)) and pw > 100:
                        return max(100, pw - 20)
                except Exception as err:
                    _log_ignored(err)
            curr = curr.parentWidget()

        return self.width() if self.width() > 100 else 600

    def _get_dynamic_min_col_w(self, valid_items):
        if self.custom_min_item_width and isinstance(self.custom_min_item_width, (int, float)):
            return int(self.custom_min_item_width)

        max_req = 150
        for w in valid_items:
            txt = ""
            if hasattr(w, "text") and callable(w.text):
                try:
                    txt = w.text()
                except Exception as err:
                    _log_ignored(err)
            elif hasattr(w, "title") and isinstance(w.title, str):
                txt = w.title

            if txt:
                clean = re.sub(r"<[^>]+>", "", str(txt))
                req = len(clean) * 8.5 + 36
                max_req = max(max_req, req)

        return max(150, min(int(max_req), 230))

    def _rearrange(self, force=False):
        valid_items = [w for w in self.items if w]
        if not valid_items:
            return

        num_items = len(valid_items)
        avail_w = self._get_available_width()
        min_col_w = self._get_dynamic_min_col_w(valid_items)

        spacing = self.grid_layout.spacing() or 10
        max_cols = max(1, int((avail_w + spacing) / (min_col_w + spacing)))
        cols = max(1, min(max_cols, num_items, 4))

        if cols == self._current_cols and not force:
            self._update_height(valid_items, cols, avail_w, spacing)
            return

        self._current_cols = cols

        while self.grid_layout.count():
            self.grid_layout.takeAt(0)

        for idx, widget in enumerate(valid_items):
            if hasattr(widget, "setMinimumWidth"):
                widget.setMinimumWidth(0)
            if hasattr(widget, "minimumHeight") and hasattr(widget, "setMinimumHeight"):
                try:
                    if widget.minimumHeight() < 38:
                        widget.setMinimumHeight(38)
                except Exception as err:
                    _log_ignored(err)
            if hasattr(widget, "setSizePolicy") and hasattr(QSizePolicy, "Preferred"):
                widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

            row = idx // cols
            col = idx % cols
            self.grid_layout.addWidget(widget, row, col)

        self._update_height(valid_items, cols, avail_w, spacing)

    def _get_item_height(self, widget, width):
        """Return the height an item needs at the given width (wrapped texts included)."""
        h = 0
        if hasattr(widget, "minimumHeight"):
            try:
                h = widget.minimumHeight()
            except Exception as err:
                _log_ignored(err)
        if not h and hasattr(widget, "sizeHint"):
            try:
                h = widget.sizeHint().height()
            except Exception as err:
                _log_ignored(err)

        layout = widget.layout() if hasattr(widget, "layout") and callable(widget.layout) else None
        if layout is not None and layout.hasHeightForWidth():
            try:
                h = max(h, layout.totalHeightForWidth(width))
            except Exception as err:
                _log_ignored(err)
        return h

    def _update_height(self, valid_items, cols, avail_w, spacing):
        """Set the minimum height so that every row fits its tallest item at the real column width."""
        rows = math.ceil(len(valid_items) / cols)
        grid_w = self.width() if self.width() > 100 else avail_w
        col_w = max(1, int((grid_w - spacing * (cols - 1)) / cols))

        max_item_h = 38
        for w in valid_items:
            max_item_h = max(max_item_h, self._get_item_height(w, col_w))

        margins = self.grid_layout.contentsMargins()
        top_m = margins.top() if hasattr(margins, "top") else 0
        bot_m = margins.bottom() if hasattr(margins, "bottom") else 0

        total_h = rows * max_item_h + max(0, rows - 1) * spacing + top_m + bot_m
        self.setMinimumWidth(0)
        if self.minimumHeight() != total_h:
            self.setMinimumHeight(total_h)
        if hasattr(QSizePolicy, "Preferred"):
            self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
