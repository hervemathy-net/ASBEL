#!/usr/bin/env python3
"""
ASB€L — Main entry point
Simplified accounting and management for Belgian nano non-profit associations.

Design, review and tests: Hervé Mathy.
GNU General Public License v3.0 (GPLv3).
This program is free software: you can redistribute it and/or modify it under the
terms of the GNU General Public License as published by the Free Software Foundation,
either version 3 of the License, or (at your option) any later version.
"""

import os
import sys
import traceback

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

APP_VERSION = "0.7.73"


def _secure_console_output():
    """
    Prevent a character that cannot be encoded (Windows cp1252 consoles, redirected output)
    from raising a UnicodeEncodeError in a plain print().
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            if stream is not None and hasattr(stream, "reconfigure"):
                stream.reconfigure(errors="replace")
        except Exception:
            pass


def run_headless_tests():
    """Run the automated test suite without any GUI. Returns True when all the tests pass."""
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
    """Start the application (or the test suite with ``--test`` or when Qt is missing)."""
    _secure_console_output()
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
                from core.managers.session import SessionManager

                SessionManager.get_logger().debug(f"Ignored incident in main.py: {err}")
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
        from core.managers.config import ConfigManager
        from core.managers.session import SessionManager
        from ui.managers.theme import ThemeManager
        from ui.managers.translator import TranslatorManager
        from ui.qt_compat import QApplication
        from ui.utils.assets import (
            diagnose_widget_font,
            get_qicon,
            get_qss_font_px,
            install_desktop_entry,
            load_custom_fonts,
        )
        from ui.views.main_window import MainWindow

        # Remove the working directories abandoned by a previous crash.
        SessionManager.cleanup_stale_sessions()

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

        # Localization and Qt translations (FR / NL / DE / EN)
        TranslatorManager.apply_language(app, lang_code)

        if hasattr(QApplication, "setDesktopFileName"):
            QApplication.setDesktopFileName("asbel")

        icon = get_qicon()
        if icon:
            app.setWindowIcon(icon)

        install_desktop_entry()

        # The fonts must be registered BEFORE applying the style sheet that references them.
        load_custom_fonts(app, font_scale=font_scale)
        app.setStyleSheet(ThemeManager.get_theme_qss(theme_name, font_size=get_qss_font_px(font_scale), density=density))

        window = MainWindow()
        window.show()

        # Diagnostic: font actually used by Qt on displayed widgets.
        try:
            app.processEvents()
            diagnose_widget_font(window, "fenêtre principale")
            diagnose_widget_font(getattr(window, "file_button", None), "bouton Fichier")
            diagnose_widget_font(getattr(window, "fiscal_year_label", None), "information d'exercice")
        except Exception as err:
            print(f"Diagnostic des polices impossible : {err}", file=sys.stderr)

        print(f"ASB€L v{APP_VERSION} est en cours d'exécution.")
        sys.exit(app.exec())

    except Exception:
        # Do not hide the real error by running the tests in its place.
        print("Erreur fatale au démarrage de ASB€L :", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
