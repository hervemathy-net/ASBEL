#!/usr/bin/env python3
"""
ASB€L v0.7.73 — Point d'entrée principal
Comptabilité et Gestion simplifiée pour Nano-ASBL Belges.

Conception, relecture et tests : Hervé Mathy.
Licence GNU General Public License v3.0 (GPLv3).
"""

import os
import sys
import traceback

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

APP_VERSION = "0.7.73"


def _securiser_sorties_console():
    """
    Évite qu'un caractère non encodable (consoles Windows cp1252, sorties redirigées)
    ne provoque un UnicodeEncodeError lors d'un simple print().
    """
    for flux in (sys.stdout, sys.stderr):
        try:
            if flux is not None and hasattr(flux, "reconfigure"):
                flux.reconfigure(errors="replace")
        except Exception:
            pass


def run_headless_tests():
    import unittest

    print("=" * 70)
    print(f"ASB€L v{APP_VERSION} — Lancement de la suite de tests automatisés")
    print("=" * 70)
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=os.path.join(os.path.dirname(__file__), "tests"), top_level_dir=os.path.dirname(__file__))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


def main():
    _securiser_sorties_console()
    print(f"Lancement de ASB€L v{APP_VERSION}...")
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
        from ui.qt_compat import QT_AVAILABLE
    except Exception as err:
        print(f"Interface graphique indisponible ({err}). Exécution des tests automatisés...")
        sys.exit(0 if run_headless_tests() else 1)

    if not QT_AVAILABLE:
        print("PySide6 / PyQt6 est introuvable. Exécution des tests automatisés en mode console...")
        sys.exit(0 if run_headless_tests() else 1)

    try:
        from core.managers.i18n import I18nManager
        from core.storage.config import ConfigManager
        from core.utils.helpers import (
            charger_polices_custom,
            get_qicon,
            installer_fichier_desktop_linux,
        )
        from ui.managers import ThemeManager
        from ui.qt_compat import QApplication
        from ui.utils.assets import diagnostiquer_police_widget, get_qss_font_px
        from ui.views.main_window import MainWindow

        app = QApplication(sys.argv)
        if hasattr(app, "setStyle"):
            app.setStyle("Fusion")
        app.setApplicationName("ASB€L")
        app.setOrganizationName("HerveMathy")
        app.setApplicationVersion(f"v{APP_VERSION}")

        cfg = ConfigManager.load()
        font_scale = cfg.get("font_scale", "normal")
        theme_name = cfg.get("theme", "light")
        density = cfg.get("density", "comfortable")
        lang_code = cfg.get("language", "fr")

        # Localisation et traductions Qt (FR / NL / DE / EN)
        I18nManager.apply_qt_translator(app, lang_code)

        if hasattr(QApplication, "setDesktopFileName"):
            QApplication.setDesktopFileName("asbel")

        icon = get_qicon()
        if icon:
            app.setWindowIcon(icon)

        installer_fichier_desktop_linux()

        # Les polices doivent être enregistrées AVANT d'appliquer la feuille de style qui les référence.
        charger_polices_custom(app, font_scale=font_scale)
        app.setStyleSheet(ThemeManager.get_theme_qss(theme_name, font_size=get_qss_font_px(font_scale), density=density))

        window = MainWindow()
        window.show()

        # Diagnostic : police réellement utilisée par Qt sur des widgets affichés.
        try:
            app.processEvents()
            diagnostiquer_police_widget(window, "fenêtre principale")
            diagnostiquer_police_widget(getattr(window, "btn_new_ex", None), "bouton Nouveau")
            diagnostiquer_police_widget(getattr(window, "lbl_ex_info", None), "information d'exercice")
        except Exception as err:
            print(f"Diagnostic des polices impossible : {err}", file=sys.stderr)

        print(f"ASB€L v{APP_VERSION} est en cours d'exécution.")
        sys.exit(app.exec())

    except Exception:
        # Ne pas masquer l'erreur réelle en lançant les tests à sa place.
        print("Erreur fatale au démarrage de ASB€L :", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
