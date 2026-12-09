"""
Composant de grille réactive (4 ->3 ->2 ->1 colonne) sans défilement horizontal.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import math, re
from ui.qt_compat import QWidget, QGridLayout, QSize, QSizePolicy

class ResponsiveGrid(QWidget):
    def __init__(self, items=None, min_item_width=None, parent=None):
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

    def _get_available_width(self):
        if self.window() and hasattr(self.window(), 'width'):
            try:
                win_w = self.window().width()
                if isinstance(win_w, (int, float)) and win_w >100:
                    return max(100, win_w - 280)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                except Exception:

                    pass

        curr = self.parentWidget()
        while curr:
            if hasattr(curr, 'viewport') and callable(curr.viewport):
                try:
                    vw = curr.viewport().width()
                    if isinstance(vw, (int, float)) and vw >100:
                        return vw
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                    except Exception:

                        pass
            elif hasattr(curr, 'width'):
                try:
                    pw = curr.width()
                    if isinstance(pw, (int, float)) and pw >100:
                        return max(100, pw - 20)
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                    except Exception:

                        pass
            curr = curr.parentWidget()

        return self.width() if self.width() >100 else 600

    def _get_dynamic_min_col_w(self, valid_items):
        if self.custom_min_item_width and isinstance(self.custom_min_item_width, (int, float)):
            return int(self.custom_min_item_width)

        max_req = 150
        for w in valid_items:
            txt = ""
            if hasattr(w, 'text') and callable(w.text):
                try:
                    txt = w.text()
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                    except Exception:

                        pass
            elif hasattr(w, 'title') and isinstance(w.title, str):
                txt = w.title

            if txt:
                clean = re.sub(r'<[^>]+>', '', str(txt))
                req = len(clean) * 8.5 + 36
                if req >max_req:
                    max_req = req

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
            return

        self._current_cols = cols

        while self.grid_layout.count():
            self.grid_layout.takeAt(0)

        for idx, widget in enumerate(valid_items):
            if hasattr(widget, 'setMinimumWidth'):
                widget.setMinimumWidth(0)
            if hasattr(widget, 'minimumHeight') and hasattr(widget, 'setMinimumHeight'):
                try:
                    if widget.minimumHeight() < 38:
                        widget.setMinimumHeight(38)
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                    except Exception:

                        pass
            if hasattr(widget, 'setSizePolicy') and hasattr(QSizePolicy, 'Preferred'):
                widget.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

            row = idx // cols
            col = idx % cols
            self.grid_layout.addWidget(widget, row, col)

        rows = math.ceil(num_items / cols)

        max_item_h = 38
        for w in valid_items:
            h = 0
            if hasattr(w, 'minimumHeight'):
                try:
                    h = w.minimumHeight()
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                    except Exception:

                        pass
            if not h and hasattr(w, 'sizeHint'):
                try:
                    h = w.sizeHint().height()
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans responsive_grid.py: {err}")

                    except Exception:

                        pass
            if h >max_item_h:
                max_item_h = h

        top_m = self.grid_layout.contentsMargins().top() if hasattr(self.grid_layout.contentsMargins(), 'top') else 0
        bot_m = self.grid_layout.contentsMargins().bottom() if hasattr(self.grid_layout.contentsMargins(), 'bottom') else 0

        total_h = rows * max_item_h + max(0, rows - 1) * spacing + top_m + bot_m
        self.setMinimumWidth(0)
        self.setMinimumHeight(total_h)
        if hasattr(QSizePolicy, 'Preferred'):
            self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
