"""
Badge de statut (Conforme / En attente / Attention).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.managers.theme import ThemeManager
from ui.qt_compat import QLabel


class StatusBadge(QLabel):
    def __init__(self, text: str, status_type: str = "success", parent=None):
        super().__init__(text, parent)
        self.status_type = status_type
        self.update_style()

    def update_style(self):
        cur_theme = getattr(ThemeManager, "current_theme", "light")
        is_dark = cur_theme in ["dark", "contrast"]

        if self.status_type == "success":
            bg, fg = ("#064e3b", "#34d399") if is_dark else ("#dcfce7", "#15803d")
        elif self.status_type == "warning":
            bg, fg = ("#78350f", "#fcd34d") if is_dark else ("#fef3c7", "#b45309")
        elif self.status_type == "danger":
            bg, fg = ("#7f1d1d", "#fca5a5") if is_dark else ("#fee2e2", "#b91c1c")
        else:
            bg, fg = ("#334155", "#cbd5e1") if is_dark else ("#f1f5f9", "#475569")

        self.setStyleSheet(f"""
            background-color: {bg};
            color: {fg};
            border-radius: 12px;
            padding: 4px 10px;
            font-weight: bold;
            font-size: 11px;
        """)
