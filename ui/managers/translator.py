"""
TranslatorManager — Loads the Qt translations (QFileDialog, QMessageBox...) of the active language
ASB€L v0.7.73
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib

from core.managers.i18n import I18nManager
from ui.qt_compat import QApplication, QLibraryInfo, QLocale, QTranslator

# Language code -> (language, country) of the default locale
_LOCALES = {
    "fr": (QLocale.Language.French, QLocale.Country.Belgium),
    "nl": (QLocale.Language.Dutch, QLocale.Country.Belgium),
    "de": (QLocale.Language.German, QLocale.Country.Belgium),
    "en": (QLocale.Language.English, QLocale.Country.UnitedKingdom),
}


class TranslatorManager:
    """Installs the translation file of Qt matching the language of the application."""

    _active_translator = None

    @classmethod
    def apply_language(cls, app=None, lang_code: str | None = None) -> bool:
        """
        Set the default locale and install the Qt translation file of the given language.

        English is the source language of Qt: no file is loaded for it.

        Args:
            app: The QApplication (defaults to the running instance).
            lang_code: Language code (defaults to the configured language).

        Returns:
            True when a translation file was loaded and installed.
        """
        app = app or QApplication.instance()
        if not app:
            return False

        language = lang_code or I18nManager.get_current_language()
        loc_language, loc_country = _LOCALES.get(language, _LOCALES["fr"])
        QLocale.setDefault(QLocale(loc_language, loc_country))

        if cls._active_translator is not None:
            with contextlib.suppress(RuntimeError):
                app.removeTranslator(cls._active_translator)
            cls._active_translator = None

        if language == "en":
            return False

        translator = QTranslator()
        translations_dir = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
        if not translator.load(f"qtbase_{language}", translations_dir):
            return False

        app.installTranslator(translator)
        cls._active_translator = translator
        return True
