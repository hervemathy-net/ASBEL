"""
Conteneur de défilement vertical réactif sans défilement horizontal.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.qt_compat import QScrollArea, Qt, QVBoxLayout, QWidget


class BaseResponsiveView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(0, 0, 0, 0)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        if hasattr(Qt, 'ScrollBarAlwaysOff'):
            self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        elif hasattr(Qt, 'ScrollBarPolicy'):
            self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        

        self.container = QWidget()
        
        self.content_layout = QVBoxLayout(self.container)
        self.content_layout.setContentsMargins(12, 12, 12, 12)
        self.content_layout.setSpacing(16)

        self.scroll_area.setWidget(self.container)
        main_lay.addWidget(self.scroll_area)
