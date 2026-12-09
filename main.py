#!/usr/bin/env python3
"""
ASB€L v0.7.73 — Point d'entrée principal
Comptabilité et Gestion simplifiée pour Nano-ASBL Belges.

Conception, relecture et tests : Hervé Mathy.
Licence GNU General Public License v3.0 (GPLv3).
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

def run_headless_tests():
    import unittest
    print("=" * 70)
    print("🇧🇪 ASB€L v0.7.73 — Lancement de la suite de tests automatisés")
    print("=" * 70)
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=os.path.join(os.path.dirname(__file__), "tests"), top_level_dir=os.path.dirname(__file__))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()

def main():
    print("Lancement de ASB€L v0.7.73...")
    if "--test" in sys.argv:
        success = run_headless_tests()
        sys.exit(0 if success else 1)

    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("HerveMathy.ASBEL.Comptabilite.0.2")
        except Exception as err:
            try:
                from core.storage.session import SessionManager
                SessionManager.get_logger().debug(f"Incident ignoré dans main.py: {err}")
            except Exception:
                pass

    try:
        from core.storage.config import ConfigManager
        from core.storage.session import SessionManager
        from core.utils.helpers import (
            charger_polices_custom,
            get_qicon,
            installer_fichier_desktop_linux,
        )
        from ui.managers import ThemeManager
        from ui.qt_compat import QApplication, QLocale, QTranslator
        from ui.views.main_window import MainWindow

        app = QApplication(sys.argv)
        if hasattr(app, "setStyle"):
            app.setStyle("Fusion")
        app.setApplicationName("ASB€L")
        app.setOrganizationName("HerveMathy")
        app.setApplicationVersion("v0.7.73")

        cfg = ConfigManager.load()
        font_scale = cfg.get("font_scale", "normal")
        theme_name = cfg.get("theme", "light")
        density = cfg.get("density", "comfortable")
        lang_code = cfg.get("language", "fr")

        # Configuration de la localisation et des traductions Qt (FR / NL / DE / EN)
        try:
            locale_map = {
                "fr": (QLocale.French, QLocale.Belgium, "qtbase_fr"),
                "nl": (QLocale.Dutch, QLocale.Belgium, "qtbase_nl"),
                "de": (QLocale.German, QLocale.Belgium, "qtbase_de"),
                "en": (QLocale.English, QLocale.UnitedKingdom, "qtbase_en")
            }
            loc_lang, loc_country, qm_name = locale_map.get(lang_code, (QLocale.French, QLocale.Belgium, "qtbase_fr"))
            QLocale.setDefault(QLocale(loc_lang, loc_country))
            translator = QTranslator()

            base_dir = os.path.abspath(os.path.dirname(__file__))
            embedded_qm = os.path.join(base_dir, "assets", "i18n", f"{qm_name}.qm")
            loaded = False
            if os.path.exists(embedded_qm):
                loaded = translator.load(embedded_qm)
                if loaded:
                    app.installTranslator(translator)

            if not loaded and hasattr(app, "libraryPaths"):
                for p in app.libraryPaths():
                    tr_path = os.path.join(p, "translations")
                    if translator.load(qm_name, tr_path):
                        app.installTranslator(translator)
                        break
        except Exception as err:
            try:
                SessionManager.get_logger().debug(f"Incident ignoré dans main.py: {err}")
            except Exception:
                pass

        if hasattr(QApplication, "setDesktopFileName"):
            QApplication.setDesktopFileName("asbel")

        icon = get_qicon()
        if icon:
            app.setWindowIcon(icon)

        installer_fichier_desktop_linux()
        charger_polices_custom(app, font_scale=font_scale)
        app.setStyleSheet(ThemeManager.get_theme_qss(theme_name, density=density))

        window = MainWindow()
        window.show()

        print("✅ ASB€L v0.7.73 est en cours d'exécution.")
        sys.exit(app.exec())

    except Exception as err:
        print(f"⚠️ Mode console ({err}). Exécution des tests automatisés...")
        success = run_headless_tests()
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
