"""
UI Assets — Loading of the Lucide SVG icons, fonts and interface resources.
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import importlib
import os
import re
import sys
from pathlib import Path

from core.storage.session import SessionManager

# Embedded fonts: Andika (interface) and Hack (monospaced text: fingerprints, code).
FONTS_CONFIG = {"main": "Andika", "monospace": "Hack"}

# Families actually registered with Qt during the last loading.
FONTS_LOADED: list[str] = []

# Family names that can really be used (resolved from FONTS_LOADED): role -> Qt family.
FONTS_RESOLVED: dict[str, str] = {}

_FONT_EXTENSIONS = {".ttf", ".otf"}

# Font size for each scale: in points (QFont) and in pixels (QSS style sheet).
FONT_SCALE_PT = {"normal": 10.0, "large": 11.5, "xlarge": 13.0}
FONT_SCALE_PX = {"normal": 13, "large": 15, "xlarge": 17}


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in assets.py: {err}")


def _log_font_problem(message: str):
    """Report a font loading problem (stderr and log), in a visible way."""
    with contextlib.suppress(Exception):
        print(f"[ASBEL fonts] {message}", file=sys.stderr, flush=True)
    with contextlib.suppress(Exception):
        SessionManager.get_logger().warning(message)


def _log_font_info(message: str):
    """Print a diagnostic information about the fonts (standard output)."""
    with contextlib.suppress(Exception):
        print(f"[ASBEL fonts] {message}", flush=True)


def _normalize_family(name: str) -> str:
    """Remove the foundry suffix that Qt sometimes adds: "Hack [Source]" becomes "Hack"."""
    return re.sub(r"\s*\[[^\]]*\]\s*$", "", str(name or "")).strip()


def _qtgui_module(name: str):
    """
    Return the Qt module (ui.qt_compat, otherwise PySide6.QtGui / PyQt6.QtGui) exposing
    the class `name`, or None. Calls are then made by attribute: module.QFont(...).
    """
    try:
        from ui import qt_compat

        if getattr(qt_compat, name, None) is not None:
            return qt_compat
    except Exception as err:
        _log_ignored(err)

    for module_name in ("PySide6.QtGui", "PyQt6.QtGui"):
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            continue
        if getattr(module, name, None) is not None:
            return module
    return None


def _effective_family(family: str) -> str | None:
    """Family that Qt really uses when `family` is requested (None when it cannot be determined)."""
    mod = _qtgui_module("QFontInfo")
    if mod is None or getattr(mod, "QFont", None) is None:
        return None
    try:
        return mod.QFontInfo(mod.QFont(family)).family()
    except Exception as err:
        _log_ignored(err)
        return None


def get_qss_font_px(font_scale: str = "normal") -> int:
    """Font size (in pixels) to pass to ThemeManager.get_theme_qss for the chosen scale."""
    return FONT_SCALE_PX.get(font_scale, FONT_SCALE_PX["normal"])


def get_qss_font_family(role: str = "main") -> str:
    """
    Real family name (as known by Qt) of the font of a role ('main' or 'monospace').
    Before any loading, return the expected default name.
    """
    return FONTS_RESOLVED.get(role) or FONTS_CONFIG.get(role, FONTS_CONFIG["main"])


def _resolve_family(wanted: str) -> str | None:
    """
    Find among the loaded families the one matching the wanted name
    (exact match, then prefix, then inclusion, case-insensitive).
    """
    loaded = sorted(set(FONTS_LOADED))
    wl = wanted.lower()
    for fam in loaded:
        if fam.lower() == wl:
            return fam
    for fam in loaded:
        if fam.lower().startswith(wl):
            return fam
    for fam in loaded:
        if wl in fam.lower():
            return fam
    return None


def get_base_dir() -> Path:
    """Return the absolute root folder of ASB€L (works in development and in a PyInstaller executable)."""
    if hasattr(sys, "_MEIPASS") and sys._MEIPASS:
        return Path(sys._MEIPASS).resolve()
    return Path(__file__).resolve().parent.parent.parent


def get_hd_action_icon(action_name: str):
    """HD vector Lucide icon of an action (deferred import: avoids a circular import with ui.managers)."""
    from ui.managers.icons import get_hd_action_icon as _fn

    return _fn(action_name)


def get_lucide_icon(name: str, color_hex: str | None = None, size: int = 24):
    """Vector Lucide icon by name (deferred import: avoids a circular import with ui.managers)."""
    from ui.managers.icons import get_lucide_icon as _fn

    return _fn(name, color_hex=color_hex, size=size)


def get_icon_paths():
    """Return the paths ``(png, ico)`` of the application icon, each one being None when not found."""
    base_dir = get_base_dir()
    pkg_dir = Path(__file__).resolve().parent
    cwd = Path.cwd()

    png_path = None
    ico_path = None

    candidate_dirs = [base_dir, pkg_dir, cwd, base_dir / "ui", base_dir / "assets"]
    for d in candidate_dirs:
        if d.exists():
            p_png = d / "icon.png"
            p_png_alt = d / "asbel_icon.png"
            p_ico = d / "icon.ico"
            if not png_path and p_png.exists():
                png_path = str(p_png)
            elif not png_path and p_png_alt.exists():
                png_path = str(p_png_alt)
            if not ico_path and p_ico.exists():
                ico_path = str(p_ico)

    return png_path, ico_path


def get_icon_path():
    """Return the path of the application icon (PNG first, then ICO), or an empty string."""
    png_p, ico_p = get_icon_paths()
    return png_p or ico_p or ""


def get_qicon():
    """Return the application icon as a ``QIcon``, or None when it cannot be loaded."""
    png_p, ico_p = get_icon_paths()
    icon_file = ico_p if (sys.platform == "win32" and ico_p) else (png_p or ico_p)
    if icon_file and os.path.exists(icon_file):
        try:
            from ui.qt_compat import QIcon, QPixmap

            pix = QPixmap(icon_file)
            if not pix.isNull():
                return QIcon(pix)
        except Exception as err:
            _log_ignored(err)
        try:
            from ui.qt_compat import QIcon

            return QIcon(icon_file)
        except Exception as err:
            _log_ignored(err)
    return None


def apply_window_icon(dialog):
    """Set the application icon on a window or dialog (does nothing when the icon is not available)."""
    icon = get_qicon()
    if icon and hasattr(dialog, "setWindowIcon"):
        try:
            dialog.setWindowIcon(icon)
        except Exception as err:
            _log_ignored(err)


def apply_font_scale(app, font_scale: str = "normal"):
    """Apply the main family (Andika) and the chosen size to the default font of the application."""
    if not app:
        return
    try:
        pt_size = FONT_SCALE_PT.get(font_scale, FONT_SCALE_PT["normal"])
        main_family = get_qss_font_family("main")

        font = app.font()
        font.setFamily(main_family)

        if hasattr(font, "setPointSizeF"):
            font.setPointSizeF(float(pt_size))
        else:
            font.setPointSize(int(pt_size))
        app.setFont(font)
    except Exception as err:
        _log_font_problem(f"Unable to apply the font scale '{font_scale}': {err}")


def reapply_application_font():
    """
    Reassert the main family on the default font of QApplication (size unchanged).
    Called at each theme generation: protects against any later setFont() that would have
    replaced the embedded font with the system one.
    """
    if not FONTS_RESOLVED.get("main"):
        return
    try:
        from ui.qt_compat import QApplication

        app = QApplication.instance()
        if not app or not hasattr(app, "font"):
            return
        family = FONTS_RESOLVED["main"]
        font = app.font()
        if font.family() != family:
            font.setFamily(family)
            app.setFont(font)
    except Exception as err:
        _log_ignored(err)


def _get_font_database():
    """Return the QFontDatabase class (through qt_compat, otherwise directly PySide6 / PyQt6)."""
    try:
        from ui.qt_compat import QFontDatabase

        return QFontDatabase
    except Exception as err:
        _log_ignored(err)

    for module_name in ("PySide6.QtGui", "PyQt6.QtGui"):
        try:
            return importlib.import_module(module_name).QFontDatabase
        except (ImportError, AttributeError):
            continue
    return None


def _verify_fonts(db, app=None):
    """
    Diagnostic: for each role, report the selected family and what Qt really uses.
    The test relies on QFontInfo (effective font) and ignores the foundry suffixes
    that QFontDatabase.families() may add ("Hack [Source]").
    """
    try:
        installed = {_normalize_family(f).casefold() for f in db.families()}
    except Exception as err:
        _log_ignored(err)
        installed = set()

    for role in ("main", "monospace"):
        family = FONTS_RESOLVED.get(role)
        if not family:
            _log_font_problem(f"{role}: no family resolved (expected: {FONTS_CONFIG[role]}).")
            continue

        effective = _effective_family(family)
        listed = family.casefold() in installed
        effective_ok = bool(effective) and _normalize_family(effective).casefold() == family.casefold()

        if effective_ok:
            _log_font_info(f"{role}: {family} (OK, Qt really uses this family)")
        elif effective:
            _log_font_problem(f"{role}: {family} requested, but Qt uses '{effective}' instead (fallback font).")
        elif listed:
            _log_font_info(f"{role}: {family} (present in QFontDatabase, effective font cannot be determined)")
        else:
            _log_font_problem(f"{role}: {family} is MISSING from QFontDatabase after loading.")

    if app is not None:
        with contextlib.suppress(Exception):
            _log_font_info(f"active font of the application: {app.font().family()}")


def diagnose_widget_font(widget, label: str = "widget"):
    """
    Print the requested family and the family really used by Qt for a displayed widget.
    Tells whether the style sheet (or a setFont) did apply the embedded font.
    """
    if widget is None:
        return
    try:
        mod = _qtgui_module("QFontInfo")
        font = widget.font()
        requested = font.family()
        effective = mod.QFontInfo(font).family() if mod is not None else "undeterminable"
        _log_font_info(f"widget '{label}': requested = {requested}, effective Qt = {effective}")
    except Exception as err:
        _log_ignored(err)


def load_custom_fonts(app, font_scale: str = "normal"):
    """
    Register the embedded fonts (assets/fonts: .ttf and .otf, subfolders included)
    with Qt, resolve the family names that are really available, then apply the font
    scale. Any problem is reported explicitly. Emoji fonts are ignored.
    """
    _log_font_info("loading the embedded fonts...")
    if not app:
        _log_font_problem("no QApplication provided: fonts not loaded.")
        return FONTS_CONFIG

    FONTS_LOADED.clear()
    FONTS_RESOLVED.clear()

    db = _get_font_database()
    if db is None:
        _log_font_problem("QFontDatabase is not available: custom fonts cannot be loaded.")
        return FONTS_CONFIG

    fonts_dir = get_base_dir() / "assets" / "fonts"
    if not fonts_dir.is_dir():
        _log_font_problem(f"Fonts folder not found: {fonts_dir}")
        return FONTS_CONFIG

    font_files = sorted(p for p in fonts_dir.rglob("*") if p.is_file() and p.suffix.lower() in _FONT_EXTENSIONS and "emoji" not in p.name.lower())
    if not font_files:
        _log_font_problem(f"No .ttf / .otf file found in {fonts_dir}")

    for font_file in font_files:
        try:
            font_id = db.addApplicationFont(str(font_file.resolve()))
        except Exception as err:
            _log_font_problem(f"Error while loading the font {font_file.name}: {err}")
            continue

        if font_id < 0:
            _log_font_problem(f"Qt rejected the font {font_file.name} (invalid or corrupted file).")
            continue

        try:
            FONTS_LOADED.extend(db.applicationFontFamilies(font_id))
        except Exception as err:
            _log_ignored(err)

    # Resolution of the real names: the name declared in the file may differ from the expected one.
    for role in ("main", "monospace"):
        wanted = FONTS_CONFIG[role]
        resolved = _resolve_family(wanted)
        if resolved:
            FONTS_RESOLVED[role] = resolved
        elif font_files:
            _log_font_problem(f"The family '{wanted}' was not found. Loaded families: {sorted(set(FONTS_LOADED)) or 'none'}")

    apply_font_scale(app, font_scale)
    _verify_fonts(db, app)
    return FONTS_CONFIG


def get_asbel_file_icon_provider():
    """Return a ``QFileIconProvider`` drawing the Lucide icons of the active theme in file pickers, or None."""
    try:
        from ui.managers import IconKey, ThemeManager, get_icon
        from ui.qt_compat import QFileIconProvider

        cur_theme = getattr(ThemeManager, "current_theme", "light")
        is_dark = cur_theme in ["dark", "contrast"]
        neutral_color = "#f8fafc" if is_dark else "#334155"

        icons_map = {
            "folder": get_icon(IconKey.FOLDER, color_hex="#fbbf24" if is_dark else "#d97706"),
            "file": get_icon(IconKey.FILE, color_hex=neutral_color),
            "asbel": get_icon("file-check", color_hex="#059669"),
            "zip": get_icon(IconKey.ZIP, color_hex="#60a5fa" if is_dark else "#2563eb"),
            "image": get_icon(IconKey.IMAGE, color_hex="#60a5fa" if is_dark else "#2563eb"),
            "doc": get_icon(IconKey.DOC, color_hex=neutral_color),
            "drive": get_icon(IconKey.DRIVE, color_hex=neutral_color),
            "computer": get_icon(IconKey.COMPUTER, color_hex=neutral_color),
        }

        class AsbelFileIconProvider(QFileIconProvider):
            # Mapping: name of the Qt enumeration -> icon key
            _TYPE_KEYS = (
                ("Folder", "folder"),
                ("File", "file"),
                ("Drive", "drive"),
                ("Computer", "computer"),
            )

            def __init__(self, icons_dict):
                super().__init__()
                self.icons_dict = {k: v for k, v in icons_dict.items() if v is not None}

            def _icon_for_file_info(self, arg):
                if arg.isDir():
                    return self.icons_dict.get("folder")
                fn = str(arg.fileName()).lower()
                if fn.endswith(".asbel") and "asbel" in self.icons_dict:
                    return self.icons_dict["asbel"]
                if fn.endswith(".zip") and "zip" in self.icons_dict:
                    return self.icons_dict["zip"]
                if fn.endswith((".png", ".jpg", ".jpeg", ".ico", ".bmp")) and "image" in self.icons_dict:
                    return self.icons_dict["image"]
                if fn.endswith((".pdf", ".txt", ".csv", ".json", ".md")) and "doc" in self.icons_dict:
                    return self.icons_dict["doc"]
                return self.icons_dict.get("file")

            def icon(self, arg):
                try:
                    if hasattr(arg, "isDir") and callable(arg.isDir):
                        found = self._icon_for_file_info(arg)
                        if found is not None:
                            return found

                    icon_type_enum = getattr(QFileIconProvider, "IconType", None)
                    for enum_name, key in self._TYPE_KEYS:
                        if key not in self.icons_dict:
                            continue
                        legacy = getattr(QFileIconProvider, enum_name, None)
                        if legacy is not None and arg == legacy:
                            return self.icons_dict[key]
                        modern = getattr(icon_type_enum, enum_name, None) if icon_type_enum is not None else None
                        if modern is not None and arg == modern:
                            return self.icons_dict[key]
                except Exception as err:
                    _log_ignored(err)

                return super().icon(arg)

        return AsbelFileIconProvider(icons_map)
    except Exception:
        return None


def install_linux_desktop_file():
    """Create the ``asbel.desktop`` launcher in ``~/.local/share/applications`` (Linux only)."""
    if not sys.platform.startswith("linux"):
        return
    try:
        icon_path = get_icon_path()
        if not icon_path or not os.path.exists(icon_path):
            return

        icon_path = os.path.abspath(icon_path)
        base_dir = get_base_dir()
        main_py = str((base_dir / "main.py").resolve())
        exec_cmd = f"{sys.executable} {main_py}"

        desktop_dir = Path.home() / ".local" / "share" / "applications"
        desktop_dir.mkdir(parents=True, exist_ok=True)
        desktop_file = desktop_dir / "asbel.desktop"

        content = f"""[Desktop Entry]
Type=Application
Name=ASB€L
Comment=Comptabilité et Gestion simplifiée pour Nano-ASBL Belges
Exec={exec_cmd}
Icon={icon_path}
StartupWMClass=asbel
Terminal=false
Categories=Office;Finance;
"""
        with open(desktop_file, "w", encoding="utf-8") as f:
            f.write(content)
    except Exception as err:
        _log_ignored(err)


def get_asset_path(filename: str) -> str:
    """Look for a resource file (e.g. layout_1.png, icon.png) in the root, assets/ or assets/models/."""
    base = get_base_dir()
    candidates = [
        base / filename,
        base / "assets" / filename,
        base / "assets" / "models" / filename,
        base / "assets" / "icons" / filename,
        Path.cwd() / filename,
        Path.cwd() / "assets" / filename,
        Path.cwd() / "assets" / "models" / filename,
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return ""


# Temporary aliases: former French names, kept until every caller uses the English ones.
# To be removed at the end of the renaming.
appliquer_icone = apply_window_icon
appliquer_echelle_police = apply_font_scale
reappliquer_police_application = reapply_application_font
diagnostiquer_police_widget = diagnose_widget_font
charger_polices_custom = load_custom_fonts
installer_fichier_desktop_linux = install_linux_desktop_file
