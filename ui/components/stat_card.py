"""
Carte d'indicateur financier (KPI Card).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.managers.icons import get_icon
from ui.managers.theme import ThemeManager
from ui.qt_compat import QFrame, QHBoxLayout, QLabel, QSize, QSizePolicy, QVBoxLayout


class StatCard(QFrame):
    def __init__(self, title: str, value: str, subtext: str = "", icon: str = "", color: str | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("statCard")
        self.setMinimumHeight(92)
        if hasattr(QSizePolicy, "Preferred"):
            self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)

        colors = ThemeManager.get_theme_colors()
        card_color = color or colors["accent"]

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 8, 12, 8)
        lay.setSpacing(2)

        hdr_lay = QHBoxLayout()
        hdr_lay.setContentsMargins(0, 0, 0, 0)
        hdr_lay.setSpacing(6)

        self.lbl_icon = QLabel()
        if icon:
            ic = get_icon(icon, color_hex=card_color, size=20)
            if ic and hasattr(ic, "pixmap"):
                pix = ic.pixmap(20, 20)
                if not pix.isNull():
                    self.lbl_icon.setPixmap(pix)
            elif isinstance(icon, str) and not icon.isalnum():
                self.lbl_icon.setText(icon)

        self.lbl_title = QLabel(f"<b>{title}</b>")
        self.lbl_title.setObjectName("lblTitle")
        self.lbl_title.setWordWrap(True)

        hdr_lay.addWidget(self.lbl_icon)
        hdr_lay.addWidget(self.lbl_title, 1)
        lay.addLayout(hdr_lay)

        self.lbl_val = QLabel(value)
        self.lbl_val.setObjectName("lblValue")
        self.lbl_val.setWordWrap(True)
        lay.addWidget(self.lbl_val)

        self.lbl_sub = QLabel(subtext)
        self.lbl_sub.setObjectName("lblSub")
        self.lbl_sub.setWordWrap(True)
        lay.addWidget(self.lbl_sub)

    def update_card(self, value: str | None = None, subtext: str | None = None, title: str | None = None):
        if value is not None and hasattr(self, "lbl_val"):
            self.lbl_val.setText(value)
        if subtext is not None and hasattr(self, "lbl_sub"):
            self.lbl_sub.setText(subtext)
        if title is not None and hasattr(self, "lbl_title"):
            self.lbl_title.setText(f"<b>{title}</b>")

    def minimumSizeHint(self):
        return QSize(100, 92)

    def sizeHint(self):
        return QSize(180, 96)

    def get_widget(self, parent=None):
        return self
