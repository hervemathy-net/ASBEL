"""
Tableau de données propre, 100% réactif (responsive) ET redimensionnable à la souris.
Avec support du glisser-déposer (Glisser-déposer) de fichiers.

Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import inspect

from core.storage.session import SessionManager
from ui.qt_compat import QHeaderView, Qt, QTableWidget, QTableWidgetItem


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans material_table.py: {err}")


class MaterialTable(QTableWidget):
    def __init__(self, headers=None, parent=None):
        super().__init__(parent)
        if headers:
            self.setColumnCount(len(headers))
            self.setHorizontalHeaderLabels(headers)

        # Activer le glisser-déposer de fichiers
        self.setAcceptDrops(True)
        self._file_drop_callback = None

        # Désactiver l'édition directe de cellules au double clic ou frappe
        if hasattr(self, "setEditTriggers") and hasattr(QTableWidget, "NoEditTriggers"):
            self.setEditTriggers(QTableWidget.NoEditTriggers)

        # Désactiver le bouton d'angle (carré noir)
        if hasattr(self, "setCornerButtonEnabled"):
            self.setCornerButtonEnabled(False)

        header = self.horizontalHeader()
        # Interactive : Permet le glisser-déplacer manuel à la souris sur TOUTES les bordures
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setStretchLastSection(False)

        self.setAlternatingRowColors(True)
        self.setMinimumHeight(180)

    def set_file_drop_callback(self, callback):
        """Définit la fonction de rappel appelée lors du glisser-déposer de fichiers sur le tableau."""
        self._file_drop_callback = callback

    def dragEnterEvent(self, event):
        if event.mimeData() and event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData() and event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if event.mimeData() and event.mimeData().hasUrls():
            event.acceptProposedAction()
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
                        pos = event.position().toPoint() if hasattr(event, "position") else event.pos()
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
        cols = self.columnCount()
        if cols == 0:
            return

        vp = self.viewport()
        vw = vp.width() if vp else self.width()
        if vw <= 50:
            return

        min_w = 60
        total_min = min_w * cols

        col_widths = [self.columnWidth(c) for c in range(cols)]
        current_sum = sum(col_widths)

        if current_sum <= 0:
            # Première attribution : répartition égale
            col_w = max(min_w, vw // cols)
            for c in range(cols):
                self.setColumnWidth(c, col_w)
            return

        if vw <= total_min:
            # Fenêtre trop étroite : chaque colonne à min_w, défilement horizontal automatique
            for c in range(cols):
                self.setColumnWidth(c, min_w)
            return

        # Calcul des proportions réactives sans débordement
        raw = [(w / float(current_sum)) * vw for w in col_widths]
        new_widths = [max(min_w, int(r)) for r in raw]

        # Ajustement précis au pixel près pour que la somme soit EXACTEMENT égale à vw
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
