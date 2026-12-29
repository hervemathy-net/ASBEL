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

import html
import os
import sys
import traceback

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

APP_VERSION = "1.0.4"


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


_is_reporting_error = False


def _log_exception(exc_type, exc_value, exc_tb):
    """Write an exception, with its traceback, in the session log file."""
    try:
        from core.managers.session import SessionManager

        SessionManager.get_logger().error("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))
    except Exception:
        pass


def _show_error_dialog(exc_value):
    """Show the translated error message, when a Qt application is running."""
    try:
        from core.managers.i18n import I18nManager
        from ui.dialogs.messages import show_message
        from ui.qt_compat import QApplication

        if QApplication.instance() is None:
            return
        detail = html.escape(str(exc_value) or type(exc_value).__name__)
        show_message(None, I18nManager.tr("err_unexpected_title"), I18nManager.tr("err_unexpected").format(error=detail), "error")
    except Exception:
        pass


def _handle_uncaught(exc_type, exc_value, exc_tb):
    """
    ``sys.excepthook`` of the application: log the exception and tell the user instead of closing silently.
    """
    global _is_reporting_error
    sys.__excepthook__(exc_type, exc_value, exc_tb)
    if issubclass(exc_type, KeyboardInterrupt):
        return
    _log_exception(exc_type, exc_value, exc_tb)
    if _is_reporting_error:
        return
    _is_reporting_error = True
    try:
        _show_error_dialog(exc_value)
    finally:
        _is_reporting_error = False


def _install_excepthook():
    """Route every uncaught exception (including those of Qt slots) to ``_handle_uncaught``."""
    sys.excepthook = _handle_uncaught


def main():
    """Start the application."""
    _secure_console_output()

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
        sys.exit(f"Graphical interface unavailable: {err}")

    if not QT_AVAILABLE:
        sys.exit("PySide6 or PyQt6 is required to run ASB€L. Install one of them and try again.")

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
        _install_excepthook()

        cfg = ConfigManager.load()
        font_scale = cfg.get("font_scale", "normal")
        theme_name = cfg.get("theme", "light")
        density = cfg.get("density", "comfortable")
        lang_code = cfg.get("language", "fr")

        # Localization and Qt translations (FR / NL / DE / EN)
        TranslatorManager.apply_language(app, lang_code)

        if hasattr(QApplication, "setDesktopFileName"):
            # In a Flatpak, the desktop file is named after the application identifier.
            QApplication.setDesktopFileName(os.environ.get("FLATPAK_ID", "asbel"))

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
            SessionManager.get_logger().warning(f"Font diagnostic failed: {err}")

        SessionManager.get_logger().info(f"ASB€L v{APP_VERSION} started")
        sys.exit(app.exec())

    except Exception:
        exc_type, exc_value, exc_tb = sys.exc_info()
        _log_exception(exc_type, exc_value, exc_tb)
        traceback.print_exc()
        _show_error_dialog(exc_value)
        sys.exit(1)


if __name__ == "__main__":
    main()
