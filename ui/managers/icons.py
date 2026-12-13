"""
IconManager — Centralized engine for the vector icons (Lucide SVG)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
from typing import ClassVar

from core.managers.session import SessionManager
from ui.qt_compat import QColor, QEvent, QIcon, QObject, QPainter, QPalette, QPushButton, QToolButton


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in icons.py: {err}")


class IconKey:
    """Typed and normalized icon keys for the whole ASB€L interface."""

    VIEW = "eye"
    DELETE = "trash-2"
    CLOSE = "x"
    ADD = "plus"
    EDIT = "pencil"
    SAVE = "save"
    SEARCH = "search"
    NEW = "plus"
    OPEN = "folder"
    IMPORT = "download"
    EXPORT = "upload"
    IDENTITY = "building"
    CALENDAR = "calendar"
    LOCK = "lock"
    UNFREEZE = "unlock"
    FREEZE = "lock"
    COUNTER = "shopping-bag"
    CAMPAIGN = "rocket"
    JOURNAL = "book-open"
    MEMBERS = "users"
    SATELLITE = "shield-check"
    GOVERNANCE = "file-check"
    REPORTS = "pie-chart"
    SETTINGS = "settings"
    REFRESH = "refresh-cw"
    QR = "qr-code"
    CASH = "banknote"
    CLOUD = "cloud"
    FINGERPRINT = "fingerprint"
    NAV_BACK = "arrow-left"
    NAV_FORWARD = "arrow-right"
    NAV_UP = "arrow-up"
    NAV_NEW_FOLDER = "folder-plus"
    NAV_LIST = "list"
    NAV_DETAILS = "layout-grid"
    FOLDER = "folder"
    FILE = "file-text"
    ZIP = "archive"
    IMAGE = "image"
    DOC = "file-text"
    PDF = "file-text"
    DRIVE = "hard-drive"
    COMPUTER = "monitor"
    CHECK = "check"
    OK = "check"
    CANCEL = "x"
    CALCULATOR = "pie-chart"
    BUDGET = "pie-chart"


LUCIDE_ACTION_MAP = {
    "view": ("eye", "#059669"),
    "delete": ("trash-2", "#dc2626"),
    "close": ("x", "#475569"),
    "add": ("plus", "#059669"),
    "edit": ("pencil", "#d97706"),
    "save": ("save", "#2563eb"),
    "search": ("search", "#475569"),
    "new": ("plus", "#059669"),
    "open": ("folder", "#d97706"),
    "import": ("download", "#2563eb"),
    "export": ("upload", "#2563eb"),
    "identity": ("building", "#059669"),
    "calendar": ("calendar", "#d97706"),
    "lock": ("lock", "#d97706"),
    "freeze": ("lock", "#d97706"),
    "unlock": ("unlock", "#059669"),
    "unfreeze": ("unlock", "#059669"),
    "counter": ("shopping-bag", "#059669"),
    "campaign": ("rocket", "#059669"),
    "journal": ("book-open", "#059669"),
    "members": ("users", "#059669"),
    "satellite": ("shield-check", "#059669"),
    "governance": ("file-check", "#059669"),
    "reports": ("pie-chart", "#059669"),
    "settings": ("settings", "#475569"),
    "refresh": ("refresh-cw", "#059669"),
    "qr": ("qr-code", "#059669"),
    "cash": ("banknote", "#059669"),
    "cloud": ("cloud", "#2563eb"),
    "fingerprint": ("fingerprint", "#475569"),
    "pdf": ("file-text", "#dc2626"),
    "doc": ("file-text", "#2563eb"),
    "check": ("check", "#059669"),
    "ok": ("check", "#059669"),
    "cancel": ("x", "#475569"),
    "calculator": ("pie-chart", "#059669"),
    "budget": ("pie-chart", "#059669"),
    "browse": ("folder", "#d97706"),
}

ALT_MAP = {
    "view": "eye",
    "delete": "trash-2",
    "close": "x",
    "add": "plus",
    "edit": "pencil",
    "save": "save",
    "search": "search",
    "new": "plus",
    "open": "folder",
    "import": "download",
    "export": "upload",
    "identity": "building",
    "calendar": "calendar",
    "freeze": "lock",
    "lock": "lock",
    "unlock": "unlock",
    "unfreeze": "unlock",
    "counter": "shopping-bag",
    "campaign": "rocket",
    "journal": "book-open",
    "members": "users",
    "satellite": "shield-check",
    "governance": "file-check",
    "reports": "pie-chart",
    "settings": "settings",
    "refresh": "refresh-cw",
    "qr": "qr-code",
    "cash": "banknote",
    "cloud": "cloud",
    "fingerprint": "fingerprint",
    "nav_back": "arrow-left",
    "nav_forward": "arrow-right",
    "nav_up": "arrow-up",
    "nav_new_folder": "folder-plus",
    "nav_list": "list",
    "nav_details": "layout-grid",
    "folder": "folder",
    "file": "file-text",
    "asbel": "file-check",
    "zip": "archive",
    "image": "image",
    "doc": "file-text",
    "pdf": "file-text",
    "drive": "hard-drive",
    "computer": "monitor",
    "check": "check",
    "ok": "check",
    "cancel": "x",
    "calculator": "pie-chart",
    "budget": "pie-chart",
    "browse": "folder",
}


class IconManager:
    """
    Singleton-like manager with an in-memory cache and automatic contrast adaptation
    to the active theme (light / dark / high contrast).
    """

    _cache: ClassVar[dict] = {}

    @classmethod
    def clear_cache(cls):
        """Empty the icon cache (to call when the theme changes)."""
        cls._cache.clear()

    @classmethod
    def get_icon(cls, name_or_key: str, color_hex: str | None = None, size: int = 24, background_hex: str | None = None):
        """
        Build the Lucide icon matching a name or an ``IconKey``.

        Args:
            name_or_key: Action name or Lucide file name (without extension).
            color_hex: Stroke color; defaults to the color of the action for the active theme.
            size: Side of the icon, in pixels.
            background_hex: Color of the surface the icon is drawn on; when given, the stroke
                color is replaced by white or dark slate if it would not stand out enough.

        Returns:
            A ``QIcon``, or None when the icon cannot be built.
        """
        cur_theme = "light"
        try:
            from ui.managers.theme import ThemeManager

            cur_theme = getattr(ThemeManager, "current_theme", "light")
        except Exception as err:
            _log_ignored(err)

        is_dark = cur_theme in ["dark", "contrast"]

        target_name = ALT_MAP.get(name_or_key, name_or_key)
        default_color = "#f8fafc" if is_dark else "#0f172a"

        if name_or_key in LUCIDE_ACTION_MAP:
            target_name, action_color = LUCIDE_ACTION_MAP[name_or_key]
            if is_dark:
                if action_color in ["#475569", "#0f172a", "#334155"]:
                    default_color = "#f8fafc"
                elif action_color == "#2563eb":
                    default_color = "#60a5fa"
                elif action_color == "#d97706":
                    default_color = "#fbbf24"
                else:
                    default_color = action_color
            else:
                default_color = action_color

        final_color = color_hex or default_color
        if background_hex:
            try:
                from ui.managers.theme import ThemeManager

                final_color = ThemeManager.ensure_contrast(final_color, background_hex)
            except Exception as err:
                _log_ignored(err)
        cache_key = (target_name, final_color, size, cur_theme)

        if cache_key in cls._cache:
            return cls._cache[cache_key]

        try:
            from ui.qt_compat import QIcon, QPainter, QPixmap, QSvgRenderer, Qt
            from ui.utils.assets import get_base_dir

            base_dir = get_base_dir()
            svg_file = base_dir / "assets" / "icons" / "lucide" / f"{target_name}.svg"

            if not svg_file.exists():
                svg_file = base_dir / "assets" / "icons" / "lucide" / "file-text.svg"
                if not svg_file.exists():
                    return None

            with open(svg_file, encoding="utf-8") as f:
                svg_content = f.read()

            if final_color:
                svg_content = svg_content.replace('stroke="currentColor"', f'stroke="{final_color}"')
                svg_content = svg_content.replace('fill="currentColor"', f'fill="{final_color}"')

            icon_obj = None
            if QSvgRenderer is not None:
                try:
                    renderer = QSvgRenderer(svg_content.encode("utf-8"))
                    pixmap = QPixmap(size, size)
                    pixmap.fill(Qt.transparent)
                    painter = QPainter(pixmap)
                    renderer.render(painter)
                    painter.end()
                    if not pixmap.isNull():
                        icon_obj = QIcon(pixmap)
                except Exception as err:
                    _log_ignored(err)

            if not icon_obj:
                icon_obj = QIcon(str(svg_file))

            cls._cache[cache_key] = icon_obj
            return icon_obj

        except Exception as err:
            _log_ignored(err)
        return None


def get_icon(name_or_key: str, color_hex: str | None = None, size: int = 24, background_hex: str | None = None):
    """Shortcut for ``IconManager.get_icon``."""
    return IconManager.get_icon(name_or_key, color_hex=color_hex, size=size, background_hex=background_hex)


def get_hd_action_icon(action_name: str):
    """HD vector Lucide icon of an action, with the color of the active theme."""
    return IconManager.get_icon(action_name)


def get_lucide_icon(name: str, color_hex: str | None = None, size: int = 24):
    """Vector Lucide icon by name."""
    return IconManager.get_icon(name, color_hex=color_hex, size=size)


# Button object name -> role understood by ThemeManager.get_button_background
BUTTON_ROLES = {
    "": "secondary",
    "secondaryBtn": "secondary",
    "primaryBtn": "primary",
    "dangerBtn": "danger",
    "cancelBtn": "cancel",
}

# Buttons whose text is white: their icon is white too
WHITE_ICON_BUTTONS = ("primaryBtn", "dangerBtn")

_icon_filter = None


def get_icon_color(pixmap) -> str | None:
    """
    Color of the stroke of a single-colored icon (its most opaque pixel).

    Returns:
        A ``#rrggbb`` string, or None when the pixmap is fully transparent.
    """
    image = pixmap.toImage()
    best_alpha, best = 0, None
    for y in range(image.height()):
        for x in range(image.width()):
            color = image.pixelColor(x, y)
            if color.alpha() > best_alpha:
                best_alpha, best = color.alpha(), color
                if best_alpha == 255:
                    return best.name()
    return best.name() if best is not None else None


def get_surface_color(button) -> str | None:
    """
    Background color of a button, or None when it cannot be known
    (buttons with a custom object name are left untouched).
    """
    if isinstance(button, QToolButton):
        return button.palette().color(QPalette.ColorRole.Button).name()
    role = BUTTON_ROLES.get(button.objectName() or "")
    if role is None:
        return None
    from ui.managers.theme import ThemeManager

    return ThemeManager.get_button_background(role)


def adjust_icon(button) -> bool:
    """
    Recolor the icon of a button when it does not stand out from the button background.

    Returns:
        True when the icon has been replaced.
    """
    icon = button.icon()
    if icon.isNull():
        return False
    background = get_surface_color(button)
    if background is None:
        return False

    sizes = icon.availableSizes()
    pixmap = icon.pixmap(sizes[0] if sizes else button.iconSize())
    current = get_icon_color(pixmap)
    if current is None:
        return False

    if button.objectName() in WHITE_ICON_BUTTONS:
        target = "#ffffff"
    else:
        from ui.managers.theme import ThemeManager

        target = ThemeManager.ensure_contrast(current, background)
    if target.lower() == current.lower():
        return False

    painter = QPainter(pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    painter.fillRect(pixmap.rect(), QColor(target))
    painter.end()
    button.setIcon(QIcon(pixmap))
    return True


class IconContrastFilter(QObject):
    """
    Application-wide event filter applying ``adjust_icon`` to every button shown, re-iconed
    or restyled (a theme change restyles the buttons that are already displayed).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_busy = False

    def eventFilter(self, obj, event):
        if self._is_busy or not isinstance(obj, (QPushButton, QToolButton)):
            return False
        if event.type() in (QEvent.Type.Show, QEvent.Type.IconTextChange, QEvent.Type.StyleChange):
            self._is_busy = True
            try:
                adjust_icon(obj)
            except Exception as err:
                _log_ignored(err)
            finally:
                self._is_busy = False
        return False


def install_icon_contrast(app) -> None:
    """Install the filter once on the application (no effect without a QApplication)."""
    global _icon_filter
    if app is None or _icon_filter is not None:
        return
    _icon_filter = IconContrastFilter(app)
    app.installEventFilter(_icon_filter)
