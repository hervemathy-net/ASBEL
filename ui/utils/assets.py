"""
UI Assets — Chargement des icônes Lucide SVG, polices et ressources d'interface.
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, sys
from pathlib import Path
from ui.utils.icons import IconKey, IconManager, get_icon, get_lucide_icon, get_hd_action_icon

FONTS_CONFIG = {
    'main': 'Andika',
    'monospace': 'Hack'
}

def get_base_dir() -> Path:
    """Retourne le dossier racine absolu d'ASB€L (compatibilité développement et exécutable PyInstaller)."""
    if hasattr(sys, '_MEIPASS') and sys._MEIPASS:
        return Path(sys._MEIPASS).resolve()
    return Path(__file__).resolve().parent.parent.parent

def get_icon_paths():
    base_dir = get_base_dir()
    pkg_dir = Path(__file__).resolve().parent
    cwd = Path.cwd()
    
    png_path = None
    ico_path = None
    
    candidate_dirs = [base_dir, pkg_dir, cwd, base_dir / 'ui', base_dir / 'assets']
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
            from ui.qt_compat import QPixmap, QIcon
            pix = QPixmap(icon_file)
            if not pix.isNull():
                return QIcon(pix)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

            except Exception:

                pass
        try:
            from ui.qt_compat import QIcon
            return QIcon(icon_file)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

            except Exception:

                pass
    return None

def appliquer_icone(dialog):
    icon = get_qicon()
    if icon and hasattr(dialog, 'setWindowIcon'):
        try:
            dialog.setWindowIcon(icon)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

            except Exception:

                pass

def appliquer_echelle_police(app, font_scale: str = "normal"):
    if not app:
        return
    try:
        from ui.qt_compat import QFont
        scale_map = {
            "normal": 10.0,
            "large": 11.5,
            "xlarge": 13.0
        }
        pt_size = scale_map.get(font_scale, 10.0)
        font = app.font()
        font.setFamily("Andika")
        if hasattr(font, "setPointSizeF"):
            font.setPointSizeF(float(pt_size))
        else:
            font.setPointSize(int(pt_size))
        app.setFont(font)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

        except Exception:

            pass

def charger_polices_custom(app, font_scale: str = "normal"):
    if not app:
        return FONTS_CONFIG

    base_dir = get_base_dir()
    dossier_fonts = base_dir / "assets" / "fonts"

    try:
        from ui.qt_compat import QFontDatabase, QFont
        if dossier_fonts.exists() and dossier_fonts.is_dir():
            for font_file in dossier_fonts.glob("*.[tT][tT][fF]"):
                QFontDatabase.addApplicationFont(str(font_file.resolve()))

        FONTS_CONFIG['main'] = 'Andika'
        FONTS_CONFIG['monospace'] = 'Hack'

        appliquer_echelle_police(app, font_scale)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

        except Exception:

            pass

    return FONTS_CONFIG


_asbel_icon_provider_instance = None

def get_asbel_file_icon_provider():
    global _asbel_icon_provider_instance
    try:
        from ui.qt_compat import QFileIconProvider
        from ui.managers import get_icon, IconKey
        from ui.managers import ThemeManager

        cur_theme = getattr(ThemeManager, "current_theme", "light")
        is_dark = cur_theme in ["dark", "contrast"]
        neutral_color = "#f8fafc" if is_dark else "#334155"

        icons_map = {
            'folder': get_icon(IconKey.FOLDER, color_hex='#fbbf24' if is_dark else '#d97706'),
            'file': get_icon(IconKey.FILE, color_hex=neutral_color),
            'asbel': get_icon('file-check', color_hex='#059669'),
            'zip': get_icon(IconKey.ZIP, color_hex='#60a5fa' if is_dark else '#2563eb'),
            'image': get_icon(IconKey.IMAGE, color_hex='#60a5fa' if is_dark else '#2563eb'),
            'doc': get_icon(IconKey.DOC, color_hex=neutral_color),
            'drive': get_icon(IconKey.DRIVE, color_hex=neutral_color),
            'computer': get_icon(IconKey.COMPUTER, color_hex=neutral_color),
        }

        class AsbelFileIconProvider(QFileIconProvider):
            def __init__(self, icons_dict):
                super().__init__()
                self.icons_dict = {k: v for k, v in icons_dict.items() if v is not None}

            def icon(self, arg):
                try:
                    if hasattr(arg, 'isDir') and callable(arg.isDir):
                        if arg.isDir():
                            if 'folder' in self.icons_dict:
                                return self.icons_dict['folder']
                        else:
                            fn = str(arg.fileName()).lower()
                            if fn.endswith('.asbel') and 'asbel' in self.icons_dict:
                                return self.icons_dict['asbel']
                            elif fn.endswith('.zip') and 'zip' in self.icons_dict:
                                return self.icons_dict['zip']
                            elif fn.endswith(('.png', '.jpg', '.jpeg', '.ico', '.bmp')) and 'image' in self.icons_dict:
                                return self.icons_dict['image']
                            elif fn.endswith(('.pdf', '.txt', '.csv', '.json', '.md')) and 'doc' in self.icons_dict:
                                return self.icons_dict['doc']
                            elif 'file' in self.icons_dict:
                                return self.icons_dict['file']

                    if hasattr(QFileIconProvider, 'Folder') and arg == QFileIconProvider.Folder:
                        if 'folder' in self.icons_dict: return self.icons_dict['folder']
                    if hasattr(QFileIconProvider, 'File') and arg == QFileIconProvider.File:
                        if 'file' in self.icons_dict: return self.icons_dict['file']
                    if hasattr(QFileIconProvider, 'Drive') and arg == QFileIconProvider.Drive:
                        if 'drive' in self.icons_dict: return self.icons_dict['drive']
                    if hasattr(QFileIconProvider, 'Computer') and arg == QFileIconProvider.Computer:
                        if 'computer' in self.icons_dict: return self.icons_dict['computer']

                    if hasattr(QFileIconProvider, 'IconType'):
                        if arg == QFileIconProvider.IconType.Folder and 'folder' in self.icons_dict:
                            return self.icons_dict['folder']
                        if arg == QFileIconProvider.IconType.File and 'file' in self.icons_dict:
                            return self.icons_dict['file']
                        if arg == QFileIconProvider.IconType.Drive and 'drive' in self.icons_dict:
                            return self.icons_dict['drive']
                        if arg == QFileIconProvider.IconType.Computer and 'computer' in self.icons_dict:
                            return self.icons_dict['computer']
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

                    except Exception:

                        pass

                return super().icon(arg)

        return AsbelFileIconProvider(icons_map)
    except Exception:
        return None

def installer_fichier_desktop_linux():
    if not sys.platform.startswith('linux'):
        return
    try:
        icon_path = get_icon_path()
        if not icon_path or not os.path.exists(icon_path):
            return
        
        icon_path = os.path.abspath(icon_path)
        base_dir = get_base_dir()
        main_py = str((base_dir / 'main.py').resolve())
        exec_cmd = f'{sys.executable} {main_py}'
        
        desktop_dir = Path.home() / '.local' / 'share' / 'applications'
        desktop_dir.mkdir(parents=True, exist_ok=True)
        desktop_file = desktop_dir / 'asbel.desktop'
        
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
        with open(desktop_file, 'w', encoding='utf-8') as f:
            f.write(content)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans assets.py: {err}")

        except Exception:

            pass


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
