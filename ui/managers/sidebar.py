"""
SidebarManager — Gestionnaire de la Barre Latérale de Navigation
ASB€L v0.7.73
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from ui.managers.icons import get_icon
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    Qt,
    QVBoxLayout,
    QWidget,
)


class SidebarManager(QWidget):
    """
    Gestionnaire autonome encapsulant la barre latérale réductible,
    les onglets pilules et la synchronisation avec la navigation.
    """

    def __init__(self, main_win=None, modules: list | None = None, on_select_cb=None, parent=None):
        super().__init__(parent)
        self.main_win = main_win
        self.modules = modules or []
        self.on_select_cb = on_select_cb if callable(on_select_cb) else None
        self.stacked_widget = getattr(main_win, "stacked_widget", None) if main_win else None

        self.sidebar_buttons = []
        self.collapsed = False
        self.current_index = 0

        self._init_ui()

    @property
    def buttons(self):
        return self.sidebar_buttons

    @buttons.setter
    def buttons(self, val):
        if isinstance(val, list):
            self.sidebar_buttons = val

    def get_widget(self):
        return self.scroll_area

    def _init_ui(self):
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setObjectName("sidebarScroll")
        self.scroll_area.setFixedWidth(240)
        self.scroll_area.setWidgetResizable(True)
        if hasattr(Qt, "ScrollBarAlwaysOff"):
            self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        elif hasattr(Qt, "ScrollBarPolicy"):
            self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(6, 8, 6, 8)
        lay.setSpacing(6)

        hdr_lay = QHBoxLayout()
        hdr_lay.setContentsMargins(0, 0, 0, 0)
        hdr_lay.setSpacing(4)

        mod_title = I18nManager.tr("modules")
        self.lbl_title = QLabel(f"<b>{mod_title}</b>")
        self.lbl_title.setObjectName("navTitle")
        hdr_lay.addWidget(self.lbl_title)
        hdr_lay.addStretch()

        self.btn_toggle = QPushButton()
        self.btn_toggle.setObjectName("sidebarToggleBtn")
        self.btn_toggle.setToolTip(I18nManager.tr("collapse_sidebar") or "Réduire la barre latérale (icônes uniquement)")
        self.btn_toggle.setFixedSize(26, 24)
        if hasattr(Qt, "PointingHandCursor"):
            self.btn_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_collapse)
        hdr_lay.addWidget(self.btn_toggle)

        lay.addLayout(hdr_lay)

        def make_switcher(idx):
            return lambda: self.select_module(idx)

        for idx, item in enumerate(self.modules):
            if len(item) >= 3:
                _mod_key, _icon_key, _label = item[0], item[1], item[2]
            else:
                _mod_key, _icon_key, _label = str(idx), "layout-grid", f"Module {idx + 1}"

            btn = QPushButton()
            btn.setObjectName("sidebarNavBtn")
            if hasattr(Qt, "PointingHandCursor"):
                btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(make_switcher(idx))
            lay.addWidget(btn)
            self.sidebar_buttons.append(btn)

        lay.addStretch()
        self.scroll_area.setWidget(container)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.addWidget(self.scroll_area)

        self.update_toggle_icon()
        if self.modules:
            self.select_module(0)

    def update_toggle_icon(self):
        try:
            ic_key = "nav_forward" if self.collapsed else "nav_back"
            cur_theme = getattr(ThemeManager, "current_theme", "light")
            color = "#f8fafc" if cur_theme in ["dark", "contrast"] else "#059669"
            ic = get_icon(ic_key, color_hex=color, size=18)
            if ic:
                self.btn_toggle.setIcon(ic)
            self.btn_toggle.setText("")
        except Exception as err:
            try:
                from core.storage.session import SessionManager

                SessionManager.get_logger().debug(f"Incident ignoré dans sidebar.py: {err}")
            except Exception:
                pass

    def set_collapsed(self, collapsed: bool):
        self.collapsed = bool(collapsed)
        w = 72 if self.collapsed else 240
        self.setFixedWidth(w)
        self.scroll_area.setFixedWidth(w)
        self.lbl_title.setVisible(not self.collapsed)
        mod_title = I18nManager.tr("modules")
        if not self.collapsed:
            self.lbl_title.setText(f"<b>{mod_title}</b>")
            self.btn_toggle.setToolTip(I18nManager.tr("collapse_sidebar") or "Réduire la barre latérale (icônes uniquement)")
        else:
            self.btn_toggle.setToolTip(I18nManager.tr("expand_sidebar") or "Développer la barre latérale (avec libellés)")

        self.update_toggle_icon()
        self.select_module(self.current_index)

    def toggle_collapse(self):
        self.set_collapsed(not self.collapsed)

    def select_module(self, index: int):
        self.switch_view(index)

    def switch_view(self, index: int):
        if 0 <= index < len(self.modules):
            self.current_index = index
            if self.stacked_widget:
                self.stacked_widget.setCurrentIndex(index)

            if self.on_select_cb and callable(self.on_select_cb):
                try:
                    self.on_select_cb(index)
                except Exception as err:
                    try:
                        from core.storage.session import SessionManager

                        SessionManager.get_logger().debug(f"Incident ignoré dans sidebar.py: {err}")
                    except Exception:
                        pass

            cur_theme = getattr(ThemeManager, "current_theme", "light")
            colors = ThemeManager.get_theme_colors(cur_theme)

            mod_title = I18nManager.tr("modules")
            if not self.collapsed:
                self.lbl_title.setText(f"<b>{mod_title}</b>")

            for idx, item in enumerate(self.modules):
                if idx >= len(self.sidebar_buttons):
                    break
                btn = self.sidebar_buttons[idx]
                mod_key = item[0] if len(item) > 0 else ""
                icon_key = item[1] if len(item) > 1 else "layout-grid"
                nav_key = f"nav_{mod_key}" if mod_key else ""

                label = (
                    I18nManager.tr(nav_key)
                    if (nav_key and I18nManager.tr(nav_key) != nav_key)
                    else (I18nManager.tr(mod_key) if mod_key else (item[2] if len(item) > 2 else f"Module {idx + 1}"))
                )

                if idx == index:
                    icon_color = "#000000" if cur_theme == "contrast" else "#ffffff"
                    bg_act = colors["primary"]
                    bd_act = colors["primary_hover"]
                    fg_act = "#ffffff"

                    align_style = "text-align: center; padding: 4px 0px;" if self.collapsed else "text-align: left; padding: 8px 12px; font-size: 12.5px;"

                    btn.setStyleSheet(f"""
                        QPushButton {{
                            background-color: {bg_act} !important;
                            color: {fg_act} !important;
                            font-weight: bold;
                            border: 1.5px solid {bd_act} !important;
                            border-radius: 6px;
                            min-height: 36px;
                            max-height: 36px;
                            margin: 0px;
                            {align_style}
                        }}
                    """)
                else:
                    icon_color = colors["icon_neutral"]
                    align_style = "text-align: center; padding: 4px 0px;" if self.collapsed else "text-align: left; padding: 8px 12px; font-size: 12.5px;"

                    btn.setStyleSheet(f"""
                        QPushButton {{
                            background-color: transparent !important;
                            color: {colors["text"]} !important;
                            font-weight: normal;
                            border: none !important;
                            border-radius: 6px;
                            min-height: 36px;
                            max-height: 36px;
                            margin: 0px;
                            {align_style}
                        }}
                        QPushButton:hover {{
                            background-color: {colors["cancel_bg"]} !important;
                            color: {colors["accent"]} !important;
                            border: none !important;
                        }}
                    """)

                ic = get_icon(icon_key, color_hex=icon_color, size=20)
                if ic:
                    btn.setIcon(ic)

                if self.collapsed:
                    btn.setText("")
                    btn.setToolTip(label)
                else:
                    btn.setText(f"  {label}")
                    btn.setToolTip(label)

            self.update_toggle_icon()
