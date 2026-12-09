"""
UI Assets — Chargement des icônes Lucide SVG, polices et ressources d'interface.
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

# Polices embarquées : Andika (interface) et Hack (texte à chasse fixe : empreintes, code).
FONTS_CONFIG = {"main": "Andika", "monospace": "Hack"}

# Familles réellement enregistrées auprès de Qt lors du dernier chargement.
FONTS_LOADED: list[str] = []

# Noms de familles effectivement utilisables (résolus depuis FONTS_LOADED) : rôle -> famille Qt.
FONTS_RESOLVED: dict[str, str] = {}

_FONT_EXTENSIONS = {".ttf", ".otf"}

# Taille de police selon l'échelle choisie : en points (QFont) et en pixels (feuille de style QSS).
FONT_SCALE_PT = {"normal": 10.0, "large": 11.5, "xlarge": 13.0}
FONT_SCALE_PX = {"normal": 13, "large": 15, "xlarge": 17}


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")


def _log_font_problem(message: str):
    """Signale un problème de chargement de police (stderr + journal), de façon visible."""
    with contextlib.suppress(Exception):
        print(f"[ASBEL polices] {message}", file=sys.stderr, flush=True)
    with contextlib.suppress(Exception):
        SessionManager.get_logger().warning(message)


def _log_font_info(message: str):
    """Affiche une information de diagnostic sur les polices (sortie standard)."""
    with contextlib.suppress(Exception):
        print(f"[ASBEL polices] {message}", flush=True)


def _normaliser_famille(nom: str) -> str:
    """Retire le suffixe de fonderie que Qt ajoute parfois : « Hack [Source] » devient « Hack »."""
    return re.sub(r"\s*\[[^\]]*\]\s*$", "", str(nom or "")).strip()


def _qtgui_module(name: str):
    """
    Retourne le module Qt (ui.qt_compat, sinon PySide6.QtGui / PyQt6.QtGui) qui expose
    la classe `name`, ou None. Les appels se font ensuite par attribut : module.QFont(...).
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


def _famille_effective(famille: str) -> str | None:
    """Famille que Qt utilise réellement quand on demande `famille` (None si indéterminable)."""
    mod = _qtgui_module("QFontInfo")
    if mod is None or getattr(mod, "QFont", None) is None:
        return None
    try:
        return mod.QFontInfo(mod.QFont(famille)).family()
    except Exception as err:
        _log_ignored(err)
        return None


def get_qss_font_px(font_scale: str = "normal") -> int:
    """Taille de police (en pixels) à passer à ThemeManager.get_theme_qss selon l'échelle choisie."""
    return FONT_SCALE_PX.get(font_scale, FONT_SCALE_PX["normal"])


def get_qss_font_family(role: str = "main") -> str:
    """
    Nom de famille réel (tel que connu de Qt) de la police d'un rôle ('main' ou 'monospace').
    Avant tout chargement, retourne le nom attendu par défaut.
    """
    return FONTS_RESOLVED.get(role) or FONTS_CONFIG.get(role, FONTS_CONFIG["main"])


def _resolve_family(wanted: str) -> str | None:
    """
    Trouve parmi les familles chargées celle qui correspond au nom souhaité
    (exacte, puis préfixe, puis inclusion, sans tenir compte de la casse).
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
    """Retourne le dossier racine absolu d'ASB€L (compatibilité développement et exécutable PyInstaller)."""
    if hasattr(sys, "_MEIPASS") and sys._MEIPASS:
        return Path(sys._MEIPASS).resolve()
    return Path(__file__).resolve().parent.parent.parent


def get_hd_action_icon(action_name: str):
    """Icône vectorielle Lucide HD d'une action (import différé : évite un import circulaire avec ui.managers)."""
    from ui.managers.icons import get_hd_action_icon as _fn

    return _fn(action_name)


def get_lucide_icon(name: str, color_hex: str | None = None, size: int = 24):
    """Icône vectorielle Lucide par nom (import différé : évite un import circulaire avec ui.managers)."""
    from ui.managers.icons import get_lucide_icon as _fn

    return _fn(name, color_hex=color_hex, size=size)


def get_icon_paths():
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
    png_p, ico_p = get_icon_paths()
    return png_p or ico_p or ""


def get_qicon():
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


def appliquer_icone(dialog):
    icon = get_qicon()
    if icon and hasattr(dialog, "setWindowIcon"):
        try:
            dialog.setWindowIcon(icon)
        except Exception as err:
            _log_ignored(err)


def appliquer_echelle_police(app, font_scale: str = "normal"):
    """Applique la famille principale (Andika) et la taille choisie à la police par défaut de l'application."""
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
        _log_font_problem(f"Impossible d'appliquer l'échelle de police '{font_scale}' : {err}")


def reappliquer_police_application():
    """
    Réaffirme la famille principale sur la police par défaut de QApplication (taille inchangée).
    Appelée à chaque génération de thème : protège contre tout setFont() ultérieur qui aurait
    remplacé la police embarquée par celle du système.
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
    """Retourne la classe QFontDatabase (via qt_compat, sinon directement PySide6 / PyQt6)."""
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


def _verifier_polices(db, app=None):
    """
    Diagnostic : pour chaque rôle, indique la famille retenue et ce que Qt utilise réellement.
    Le test s'appuie sur QFontInfo (police effective) et ignore les suffixes de fonderie
    que QFontDatabase.families() peut ajouter (« Hack [Source] »).
    """
    try:
        installees = {_normaliser_famille(f).casefold() for f in db.families()}
    except Exception as err:
        _log_ignored(err)
        installees = set()

    for role in ("main", "monospace"):
        famille = FONTS_RESOLVED.get(role)
        if not famille:
            _log_font_problem(f"{role} : aucune famille résolue (attendue : {FONTS_CONFIG[role]}).")
            continue

        effective = _famille_effective(famille)
        listee = famille.casefold() in installees
        effective_ok = bool(effective) and _normaliser_famille(effective).casefold() == famille.casefold()

        if effective_ok:
            _log_font_info(f"{role} : {famille} (OK, Qt utilise bien cette famille)")
        elif effective:
            _log_font_problem(f"{role} : {famille} demandée, mais Qt utilise « {effective} » à la place (police de remplacement).")
        elif listee:
            _log_font_info(f"{role} : {famille} (présente dans QFontDatabase, police effective indéterminable)")
        else:
            _log_font_problem(f"{role} : {famille} est ABSENTE de QFontDatabase après chargement.")

    if app is not None:
        with contextlib.suppress(Exception):
            _log_font_info(f"police active de l'application : {app.font().family()}")


def diagnostiquer_police_widget(widget, libelle: str = "widget"):
    """
    Affiche la famille demandée et la famille réellement utilisée par Qt pour un widget affiché.
    Permet de savoir si la feuille de style (ou un setFont) a bien appliqué la police embarquée.
    """
    if widget is None:
        return
    try:
        mod = _qtgui_module("QFontInfo")
        police = widget.font()
        demandee = police.family()
        effective = mod.QFontInfo(police).family() if mod is not None else "indéterminable"
        _log_font_info(f"widget « {libelle} » : demandée = {demandee}, effective Qt = {effective}")
    except Exception as err:
        _log_ignored(err)


def charger_polices_custom(app, font_scale: str = "normal"):
    """
    Enregistre les polices embarquées (assets/fonts : .ttf et .otf, sous-dossiers inclus)
    auprès de Qt, résout les noms de familles réellement disponibles, puis applique l'échelle
    de police. Tout problème est signalé explicitement. Les polices emoji sont ignorées.
    """
    _log_font_info("chargement des polices embarquées...")
    if not app:
        _log_font_problem("aucune QApplication fournie : polices non chargées.")
        return FONTS_CONFIG

    FONTS_LOADED.clear()
    FONTS_RESOLVED.clear()

    db = _get_font_database()
    if db is None:
        _log_font_problem("QFontDatabase est indisponible : les polices personnalisées ne peuvent pas être chargées.")
        return FONTS_CONFIG

    dossier_fonts = get_base_dir() / "assets" / "fonts"
    if not dossier_fonts.is_dir():
        _log_font_problem(f"Dossier de polices introuvable : {dossier_fonts}")
        return FONTS_CONFIG

    font_files = sorted(
        p for p in dossier_fonts.rglob("*") if p.is_file() and p.suffix.lower() in _FONT_EXTENSIONS and "emoji" not in p.name.lower()
    )
    if not font_files:
        _log_font_problem(f"Aucun fichier .ttf / .otf trouvé dans {dossier_fonts}")

    for font_file in font_files:
        try:
            font_id = db.addApplicationFont(str(font_file.resolve()))
        except Exception as err:
            _log_font_problem(f"Erreur lors du chargement de la police {font_file.name} : {err}")
            continue

        if font_id < 0:
            _log_font_problem(f"Qt a refusé la police {font_file.name} (fichier invalide ou corrompu).")
            continue

        try:
            FONTS_LOADED.extend(db.applicationFontFamilies(font_id))
        except Exception as err:
            _log_ignored(err)

    # Résolution des noms réels : le nom déclaré dans le fichier peut différer du nom attendu.
    for role in ("main", "monospace"):
        wanted = FONTS_CONFIG[role]
        resolved = _resolve_family(wanted)
        if resolved:
            FONTS_RESOLVED[role] = resolved
        elif font_files:
            _log_font_problem(f"La famille '{wanted}' n'a pas été trouvée. Familles chargées : {sorted(set(FONTS_LOADED)) or 'aucune'}")

    appliquer_echelle_police(app, font_scale)
    _verifier_polices(db, app)
    return FONTS_CONFIG


def get_asbel_file_icon_provider():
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
            # Correspondance : nom de l'énumération Qt -> clé d'icône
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


def installer_fichier_desktop_linux():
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
    """Cherche un fichier de ressource (ex. modele_1.png, icon.png) dans la racine, assets/ ou assets/models/."""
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
