"""
ThemeManager — Centralized manager of the visual themes and color tokens
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
from pathlib import Path
from typing import ClassVar

from core.managers.session import SessionManager


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in theme.py: {err}")


class ThemeManager:
    current_theme = "light"

    THEME_PALETTES: ClassVar[dict[str, dict[str, str]]] = {
        "light": {
            "bg": "#ffffff",
            "card_bg": "#ffffff",
            "dialog_bg": "#ffffff",
            "text": "#0f172a",
            "subtext": "#64748b",
            "border": "#e2e8f0",
            "accent": "#059669",
            "primary": "#059669",
            "primary_hover": "#047857",
            "secondary_bg": "#ffffff",
            "secondary_text": "#0f172a",
            "secondary_border": "#cbd5e1",
            "danger_bg": "#dc2626",
            "danger_text": "#ffffff",
            "cancel_bg": "#f1f5f9",
            "cancel_text": "#334155",
            "cancel_border": "#cbd5e1",
            "header_bg": "#064e3b",
            "header_text": "#ffffff",
            "icon_neutral": "#475569",
            "icon_active": "#ffffff",
            "success": "#059669",
            "warning": "#d97706",
            "info": "#2563eb",
        },
        "dark": {
            "bg": "#0f172a",
            "card_bg": "#1e293b",
            "dialog_bg": "#1e293b",
            "text": "#f8fafc",
            "subtext": "#94a3b8",
            "border": "#334155",
            "accent": "#059669",
            "primary": "#059669",
            "primary_hover": "#047857",
            "secondary_bg": "#334155",
            "secondary_text": "#f8fafc",
            "secondary_border": "#475569",
            "danger_bg": "#dc2626",
            "danger_text": "#ffffff",
            "cancel_bg": "#334155",
            "cancel_text": "#f8fafc",
            "cancel_border": "#475569",
            "header_bg": "#064e3b",
            "header_text": "#ffffff",
            "icon_neutral": "#f8fafc",
            "icon_active": "#ffffff",
            "success": "#059669",
            "warning": "#d97706",
            "info": "#2563eb",
        },
        "contrast": {
            "bg": "#000000",
            "card_bg": "#121212",
            "dialog_bg": "#121212",
            "text": "#ffffff",
            "subtext": "#e2e8f0",
            "border": "#ffffff",
            "accent": "#10b981",
            "primary": "#10b981",
            "primary_hover": "#059669",
            "secondary_bg": "#121212",
            "secondary_text": "#ffffff",
            "secondary_border": "#ffffff",
            "danger_bg": "#dc2626",
            "danger_text": "#ffffff",
            "cancel_bg": "#222222",
            "cancel_text": "#ffffff",
            "cancel_border": "#ffffff",
            "header_bg": "#000000",
            "header_text": "#ffffff",
            "icon_neutral": "#ffffff",
            "icon_active": "#ffffff",
            "success": "#059669",
            "warning": "#d97706",
            "info": "#2563eb",
        },
    }

    @classmethod
    def get_theme_colors(cls, theme_name: str | None = None) -> dict:
        t = theme_name or cls.current_theme
        return cls.THEME_PALETTES.get(t, cls.THEME_PALETTES["light"])

    @classmethod
    def get_font_family(cls) -> str:
        """
        Real family name of the main font (the one registered by Qt from assets/fonts).
        The import is deferred to avoid a circular import with ui.utils.assets.
        """
        try:
            from ui.utils.assets import get_qss_font_family

            return get_qss_font_family("main")
        except Exception as err:
            _log_ignored(err)
        return "Andika"

    @classmethod
    def get_mono_font_family(cls) -> str:
        """Real family name of the monospaced font (Hack): fingerprints, code, plain text."""
        try:
            from ui.utils.assets import get_qss_font_family

            return get_qss_font_family("monospace")
        except Exception as err:
            _log_ignored(err)
        return "Hack"

    @classmethod
    def ensure_icon_assets(cls) -> Path:
        """Create the SVG icons used by the style sheet (checkboxes, radios, arrows) when missing."""
        base_dir = Path(__file__).resolve().parent.parent.parent
        icons_dir = base_dir / "assets" / "icons"
        icons_dir.mkdir(parents=True, exist_ok=True)

        def write_svg(filename, content):
            fpath = icons_dir / filename
            if not fpath.exists():
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(content.strip())

        # Checkbox and radio button SVGs
        chk_off_l = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="#ffffff" stroke="#334155" stroke-width="2"/></svg>'
        chk_hov_l = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="#ffffff" stroke="#059669" stroke-width="2"/></svg>'
        chk_on_l = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="#059669" stroke="#059669" stroke-width="2"/><path d="m4.5 10 4 4 7-8.5" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

        chk_off_d = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="#1e293b" stroke="#94a3b8" stroke-width="2"/></svg>'
        chk_hov_d = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="#1e293b" stroke="#34d399" stroke-width="2"/></svg>'
        chk_on_d = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="#059669" stroke="#059669" stroke-width="2"/><path d="m4.5 10 4 4 7-8.5" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

        write_svg("chk_off_light.svg", chk_off_l)
        write_svg("chk_hover_light.svg", chk_hov_l)
        write_svg("chk_on_light.svg", chk_on_l)
        write_svg("chk_off_dark.svg", chk_off_d)
        write_svg("chk_hover_dark.svg", chk_hov_d)
        write_svg("chk_on_dark.svg", chk_on_d)

        rad_off_l = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#ffffff" stroke="#334155" stroke-width="2"/></svg>'
        rad_hov_l = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#ffffff" stroke="#059669" stroke-width="2"/></svg>'
        rad_on_l = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#ffffff" stroke="#059669" stroke-width="2"/><circle cx="10" cy="10" r="4" fill="#059669"/></svg>'

        rad_off_d = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#1e293b" stroke="#94a3b8" stroke-width="2"/></svg>'
        rad_hov_d = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#1e293b" stroke="#34d399" stroke-width="2"/></svg>'
        rad_on_d = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8" fill="#1e293b" stroke="#34d399" stroke-width="2"/><circle cx="10" cy="10" r="4" fill="#34d399"/></svg>'

        write_svg("rad_off_light.svg", rad_off_l)
        write_svg("rad_hover_light.svg", rad_hov_l)
        write_svg("rad_on_light.svg", rad_on_l)
        write_svg("rad_off_dark.svg", rad_off_d)
        write_svg("rad_hover_dark.svg", rad_hov_d)
        write_svg("rad_on_dark.svg", rad_on_d)

        arr_d_l = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m3 5 4 4 4-4" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        arr_u_l = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m3 9 4-4 4 4" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        arr_l_l = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m9 3-4 4 4 4" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        arr_r_l = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m5 3 4 4-4 4" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

        arr_d_d = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m3 5 4 4 4-4" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        arr_u_d = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m3 9 4-4 4 4" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        arr_l_d = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m9 3-4 4 4 4" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        arr_r_d = '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14"><path d="m5 3 4 4-4 4" fill="none" stroke="#f8fafc" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

        write_svg("arrow_down_light.svg", arr_d_l)
        write_svg("arrow_up_light.svg", arr_u_l)
        write_svg("arrow_left_light.svg", arr_l_l)
        write_svg("arrow_right_light.svg", arr_r_l)
        write_svg("arrow_down_dark.svg", arr_d_d)
        write_svg("arrow_up_dark.svg", arr_u_d)
        write_svg("arrow_left_dark.svg", arr_l_d)
        write_svg("arrow_right_dark.svg", arr_r_d)

        return icons_dir

    @classmethod
    def apply_theme_palette(cls, app, theme_name: str = "light"):
        if not app or not hasattr(app, "setPalette"):
            return
        try:
            from ui.qt_compat import QColor, QPalette

            colors = cls.get_theme_colors(theme_name)
            p = QPalette()
            p.setColor(QPalette.Window, QColor(colors["bg"]))
            p.setColor(QPalette.WindowText, QColor(colors["text"]))
            p.setColor(QPalette.Base, QColor(colors["card_bg"]))
            p.setColor(QPalette.AlternateBase, QColor(colors["bg"]))
            p.setColor(QPalette.ToolTipBase, QColor(colors["bg"]))
            p.setColor(QPalette.ToolTipText, QColor(colors["text"]))
            p.setColor(QPalette.Text, QColor(colors["text"]))
            p.setColor(QPalette.Button, QColor(colors["secondary_bg"]))
            p.setColor(QPalette.ButtonText, QColor(colors["secondary_text"]))
            p.setColor(QPalette.Highlight, QColor(colors["accent"]))
            p.setColor(QPalette.HighlightedText, QColor("#ffffff"))
            app.setPalette(p)
        except Exception as err:
            _log_ignored(err)

    @classmethod
    def get_theme_qss(cls, theme_name: str = "light", font_size: int = 13, density: str = "comfortable") -> str:
        cls.current_theme = theme_name
        try:
            from ui.managers.icons import IconManager

            IconManager.clear_cache()
        except Exception as err:
            _log_ignored(err)

        # Reassert the embedded font on QApplication: protects against a later setFont()
        # that would have replaced it (no effect when no QApplication exists, e.g. in tests).
        try:
            from ui.utils.assets import reapply_app_font

            reapply_app_font()
        except Exception as err:
            _log_ignored(err)

        # Keep the Qt palette in sync with the theme so that widgets without a QSS rule
        # do not fall back to the system gray (no effect when no QApplication exists).
        try:
            from ui.qt_compat import QApplication

            cls.apply_theme_palette(QApplication.instance(), theme_name)
        except Exception as err:
            _log_ignored(err)

        # Keep the icons of the buttons readable on their real background (green, red, light...)
        try:
            from ui.managers.icons import install_icon_contrast
            from ui.qt_compat import QApplication

            install_icon_contrast(QApplication.instance())
        except Exception as err:
            _log_ignored(err)

        icons_dir = cls.ensure_icon_assets()
        palette = cls.get_theme_colors(theme_name)

        # Real family names of the embedded fonts (a single name, no fallback list:
        # a list such as "'Andika', sans-serif" is read by Qt as one nonexistent family name).
        font_family = cls.get_font_family()
        mono_font_family = cls.get_mono_font_family()

        if density == "compact":
            btn_padding = "4px 10px"
            btn_min_h = "28px"
            input_padding = "4px 8px"
            grp_padding = "8px"
            grp_margin_top = "8px"
        else:
            btn_padding = "6px 14px"
            btn_min_h = "34px"
            input_padding = "6px 10px"
            grp_padding = "12px"
            grp_margin_top = "12px"

        is_dark = theme_name in ["dark", "contrast"]
        chk_suffix = "dark" if is_dark else "light"

        chk_off = (icons_dir / f"chk_off_{chk_suffix}.svg").as_posix()
        chk_hover = (icons_dir / f"chk_hover_{chk_suffix}.svg").as_posix()
        chk_on = (icons_dir / f"chk_on_{chk_suffix}.svg").as_posix()
        rad_off = (icons_dir / f"rad_off_{chk_suffix}.svg").as_posix()
        rad_hover = (icons_dir / f"rad_hover_{chk_suffix}.svg").as_posix()
        rad_on = (icons_dir / f"rad_on_{chk_suffix}.svg").as_posix()
        arrow_down = (icons_dir / f"arrow_down_{chk_suffix}.svg").as_posix()
        arrow_up = (icons_dir / f"arrow_up_{chk_suffix}.svg").as_posix()

        qss = f"""
        * {{
            font-family: "{font_family}";
            font-size: {font_size}px;
            color: {palette["text"]};
        }}

        /* Widgets with a popup or sub-controls: family explicitly reasserted */
        QToolTip, QMenu, QHeaderView, QTableWidget, QListWidget,
        QComboBox QAbstractItemView, QMessageBox, QInputDialog, QFileDialog {{
            font-family: "{font_family}";
        }}

        /* Monospaced font (Hack): SHA-256 fingerprints, code, plain text */
        QLabel#monoLabel, QLineEdit#monoField, QTextEdit#monoText, QPlainTextEdit#monoText {{
            font-family: "{mono_font_family}";
        }}

        QMainWindow, QWidget#mainContainer {{
            background-color: {palette["bg"]};
        }}

        /* Scroll areas (views and dialogs): viewport and content widget share the theme background */
        QScrollArea {{
            background-color: {palette["bg"]};
            border: none;
        }}

        QScrollArea > QWidget > QWidget {{
            background-color: {palette["bg"]};
        }}

        QDialog QScrollArea,
        QDialog QScrollArea > QWidget > QWidget {{
            background-color: {palette["dialog_bg"]};
        }}

        QDialog {{
            background-color: {palette["dialog_bg"]} !important;
        }}

        /* Sidebar Navigation container and buttons */
        QScrollArea#sidebarScroll {{
            background-color: transparent !important;
            border: none !important;
            border-right: 1.5px solid {palette["border"]} !important;
        }}

        QScrollArea#sidebarScroll QWidget {{
            background-color: transparent !important;
        }}

        QPushButton#sidebarNavBtn {{
            background-color: transparent;
            color: {palette["text"]};
            font-weight: normal;
            border: none;
            border-radius: 6px;
            min-height: 36px;
            max-height: 36px;
            margin: 0px;
        }}

        QPushButton#sidebarNavBtn:hover {{
            background-color: {palette["cancel_bg"]};
            color: {palette["accent"]};
            border: none;
        }}

        /* Top banner header, emerald green */
        QFrame#headerFrame {{
            background-color: {palette["header_bg"]} !important;
            border-radius: 8px;
            padding: 6px 12px;
        }}

        QFrame#headerFrame QLabel,
        QLabel#headerTitle {{
            color: {palette["header_text"]} !important;
            font-size: 20px;
            font-weight: bold;
            background-color: transparent !important;
        }}

        QFrame#headerFrame QLabel#exerciseInfo,
        QLabel#exerciseInfo {{
            color: #f0fdf4 !important;
            font-size: 12.5px;
            background-color: transparent !important;
        }}

        /* Fiscal year management bar */
        QFrame#exerciseBar {{
            background-color: {palette["card_bg"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 8px;
            padding: 4px 8px;
        }}

        /* View title / header */
        QLabel#viewTitle {{
            font-size: 18px;
            font-weight: bold;
            color: {palette["accent"]};
            margin-bottom: 6px;
        }}

        /* Generic card frames */
        QFrame[class~="card-frame"] {{
            background-color: {palette["card_bg"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 8px;
            padding: 10px;
        }}

        QFrame#statCard {{
            background-color: {palette["card_bg"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 8px;
            padding: 10px;
        }}

        QGroupBox {{
            background-color: {palette["card_bg"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 8px;
            margin-top: {grp_margin_top};
            padding: {grp_padding};
            font-size: 13px;
            font-weight: bold;
        }}

        QGroupBox::title {{
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 12px;
            padding: 2px 8px;
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
            font-size: 13px;
            font-weight: bold;
            border-radius: 4px;
        }}

        QLabel {{
            background-color: transparent;
            color: {palette["text"]};
        }}

        QLabel#subText, QLabel#lblSub {{
            color: {palette["subtext"]};
            font-size: 11.5px;
            background-color: transparent;
        }}

        QPushButton {{
            background-color: {palette["secondary_bg"]};
            color: {palette["secondary_text"]};
            border: 1.5px solid {palette["secondary_border"]};
            border-radius: 6px;
            padding: {btn_padding};
            min-height: {btn_min_h};
            font-size: 12.5px;
            font-weight: bold;
            outline: none;
        }}

        QPushButton:focus {{
            background-color: {palette["secondary_bg"]};
            color: {palette["secondary_text"]};
            border: 1.5px solid {palette["accent"]};
            outline: none;
        }}

        QPushButton:hover, QPushButton:pressed {{
            background-color: {palette["cancel_bg"]};
            border-color: {palette["accent"]};
            color: {palette["accent"]};
            outline: none;
        }}

        QPushButton#primaryBtn,
        QGroupBox QPushButton#primaryBtn,
        QFrame QPushButton#primaryBtn,
        QDialog QPushButton#primaryBtn {{
            background-color: {palette["primary"]} !important;
            color: #ffffff !important;
            border: 1.5px solid {palette["primary"]} !important;
            border-radius: 6px;
            padding: {btn_padding};
            min-height: {btn_min_h};
            font-size: 12.5px;
            font-weight: bold;
            outline: none;
        }}

        QPushButton#primaryBtn:hover,
        QPushButton#primaryBtn:pressed {{
            background-color: {palette["primary_hover"]} !important;
            border-color: {palette["primary_hover"]} !important;
            color: #ffffff !important;
            outline: none;
        }}

        QPushButton#secondaryBtn,
        QGroupBox QPushButton#secondaryBtn,
        QFrame QPushButton#secondaryBtn,
        QDialog QPushButton#secondaryBtn {{
            background-color: {palette["secondary_bg"]} !important;
            color: {palette["secondary_text"]} !important;
            border: 1.5px solid {palette["secondary_border"]} !important;
            border-radius: 6px;
            padding: {btn_padding};
            min-height: {btn_min_h};
            font-size: 12.5px;
            font-weight: bold;
            outline: none;
        }}

        QPushButton#secondaryBtn:hover,
        QPushButton#secondaryBtn:pressed {{
            background-color: {palette["cancel_bg"]} !important;
            border-color: {palette["accent"]} !important;
            color: {palette["accent"]} !important;
            outline: none;
        }}

        QPushButton#dangerBtn,
        QGroupBox QPushButton#dangerBtn,
        QFrame QPushButton#dangerBtn,
        QDialog QPushButton#dangerBtn {{
            background-color: {palette["danger_bg"]} !important;
            color: {palette["danger_text"]} !important;
            border: 1.5px solid #b91c1c !important;
            border-radius: 6px;
            padding: {btn_padding};
            min-height: {btn_min_h};
            font-size: 12.5px;
            font-weight: bold;
            outline: none;
        }}

        QPushButton#cancelBtn,
        QGroupBox QPushButton#cancelBtn,
        QFrame QPushButton#cancelBtn,
        QDialog QPushButton#cancelBtn {{
            background-color: {palette["cancel_bg"]} !important;
            color: {palette["cancel_text"]} !important;
            border: 1.5px solid {palette["cancel_border"]} !important;
            border-radius: 6px;
            padding: {btn_padding};
            min-height: {btn_min_h};
            font-size: 12.5px;
            font-weight: bold;
            outline: none;
        }}

        QPushButton#sidebarToggleBtn {{
            max-width: 36px;
            max-height: 26px;
            padding: 0px;
            margin: 0px;
        }}

        QPushButton#sidebarToggleBtn:hover,
        QPushButton#sidebarToggleBtn:focus {{
            background-color: {palette["cancel_bg"]};
            border-color: {palette["accent"]};
        }}

        QCheckBox {{
            spacing: 8px;
            color: {palette["text"]};
        }}

        QCheckBox::indicator {{
            width: 18px;
            height: 18px;
        }}

        QCheckBox::indicator:unchecked {{
            image: url("{chk_off}");
        }}

        QCheckBox::indicator:unchecked:hover {{
            image: url("{chk_hover}");
        }}

        QCheckBox::indicator:checked {{
            image: url("{chk_on}");
        }}

        QRadioButton {{
            spacing: 8px;
            color: {palette["text"]};
        }}

        QRadioButton::indicator {{
            width: 18px;
            height: 18px;
        }}

        QRadioButton::indicator:unchecked {{
            image: url("{rad_off}");
        }}

        QRadioButton::indicator:unchecked:hover {{
            image: url("{rad_hover}");
        }}

        QRadioButton::indicator:checked {{
            image: url("{rad_on}");
        }}

        QComboBox {{
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 6px;
            padding: {input_padding};
            min-height: {btn_min_h};
        }}

        QComboBox QAbstractItemView {{
            background-color: {palette["card_bg"]} !important;
            color: {palette["text"]} !important;
            border: 1.5px solid {palette["border"]};
            selection-background-color: {palette["accent"]} !important;
            selection-color: #ffffff !important;
            outline: none;
        }}

        QComboBox QAbstractItemView::item {{
            background-color: {palette["card_bg"]} !important;
            color: {palette["text"]} !important;
            min-height: 28px;
            padding: 4px 8px;
        }}

        QComboBox QAbstractItemView::item:selected {{
            background-color: {palette["accent"]} !important;
            color: #ffffff !important;
        }}

        /* Drop-down menus: same spacing as the other controls */
        QMenu {{
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 6px;
            padding: 4px;
        }}

        QMenu::item {{
            background-color: transparent;
            color: {palette["text"]};
            padding: {input_padding};
            padding-left: 12px;
            padding-right: 28px;
            min-height: {btn_min_h};
            border-radius: 4px;
        }}

        QMenu::item:selected {{
            background-color: {palette["accent"]};
            color: #ffffff;
        }}

        QMenu::icon {{
            padding-left: 8px;
        }}

        QMenu::separator {{
            height: 1px;
            background-color: {palette["border"]};
            margin: 4px 8px;
        }}

        QSpinBox, QDoubleSpinBox {{
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 6px;
            padding: {input_padding};
            min-height: {btn_min_h};
        }}

        QLineEdit, QTextEdit {{
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
            border: 1.5px solid {palette["border"]};
            border-radius: 6px;
            padding: {input_padding};
            min-height: {btn_min_h};
        }}

        QSpinBox::up-button, QDoubleSpinBox::up-button {{
            subcontrol-origin: border;
            subcontrol-position: top right;
            width: 18px;
            border-left: 1px solid {palette["border"]};
            border-bottom: 1px solid {palette["border"]};
            border-top-right-radius: 5px;
        }}

        QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{
            image: url("{arrow_up}");
            width: 10px;
            height: 10px;
        }}

        QSpinBox::down-button, QDoubleSpinBox::down-button {{
            subcontrol-origin: border;
            subcontrol-position: bottom right;
            width: 18px;
            border-left: 1px solid {palette["border"]};
            border-bottom-right-radius: 5px;
        }}

        QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
            image: url("{arrow_down}");
            width: 10px;
            height: 10px;
        }}

        QHeaderView::section {{
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
            font-weight: bold;
            border-top: none;
            border-left: none;
            border-right: 1px solid {palette["border"]};
            border-bottom: 2px solid {palette["border"]};
            padding: 6px;
        }}

        QTableWidget {{
            gridline-color: {palette["border"]};
            background-color: {palette["card_bg"]};
            color: {palette["text"]};
        }}

        QScrollBar:vertical {{
            background: transparent;
            width: 8px;
            margin: 2px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical {{
            background: {palette["cancel_border"]};
            min-height: 24px;
            border-radius: 4px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {palette["subtext"]};
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
            background: none;
        }}
        """
        return qss

    @classmethod
    def get_color_hex(cls, color_key: str, theme_name: str | None = None) -> str:
        colors = cls.get_theme_colors(theme_name)
        key_map = {
            "success": colors.get("success", colors.get("accent", "#059669")),
            "danger": colors.get("danger_bg", "#dc2626"),
            "warning": colors.get("warning", "#d97706"),
            "info": colors.get("info", "#2563eb"),
            "accent": colors.get("accent", "#059669"),
            "subtext": colors.get("subtext", "#64748b"),
            "text": colors.get("text", "#0f172a"),
            "primary": colors.get("primary", "#059669"),
        }
        return key_map.get(color_key, colors.get(color_key, "#0f172a"))

    @classmethod
    def get_button_background(cls, role: str, theme_name: str | None = None) -> str:
        """
        Background color of a button for the given role (primary, secondary, danger, cancel).

        Unknown roles fall back to the secondary background.
        """
        keys = {
            "primary": "primary",
            "secondary": "secondary_bg",
            "danger": "danger_bg",
            "cancel": "cancel_bg",
        }
        colors = cls.get_theme_colors(theme_name)
        return colors[keys.get(role, "secondary_bg")]

    @staticmethod
    def _get_luminance(hex_color: str) -> float:
        """Relative luminance (WCAG) of a ``#rgb`` or ``#rrggbb`` color."""
        value = hex_color.strip().lstrip("#")
        if len(value) == 3:
            value = "".join(char * 2 for char in value)
        channels = [int(value[i : i + 2], 16) / 255 for i in (0, 2, 4)]
        linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    @classmethod
    def get_contrast_ratio(cls, foreground_hex: str, background_hex: str) -> float:
        """Contrast ratio (1 to 21) between two colors, as defined by WCAG."""
        lum_fg = cls._get_luminance(foreground_hex)
        lum_bg = cls._get_luminance(background_hex)
        lighter, darker = max(lum_fg, lum_bg), min(lum_fg, lum_bg)
        return (lighter + 0.05) / (darker + 0.05)

    @classmethod
    def ensure_contrast(cls, foreground_hex: str, background_hex: str, min_ratio: float = 3.0) -> str:
        """
        Return the foreground color when it stands out enough from the background,
        otherwise white or dark slate, whichever contrasts best.

        Args:
            foreground_hex: Wanted color (for example the color of an icon).
            background_hex: Color of the surface the foreground is drawn on.
            min_ratio: Minimum contrast ratio (3.0 is the WCAG level for graphics).
        """
        try:
            if cls.get_contrast_ratio(foreground_hex, background_hex) >= min_ratio:
                return foreground_hex
            light, dark = "#ffffff", "#0f172a"
            if cls.get_contrast_ratio(light, background_hex) >= cls.get_contrast_ratio(dark, background_hex):
                return light
            return dark
        except (ValueError, TypeError) as err:
            _log_ignored(err)
        return foreground_hex
