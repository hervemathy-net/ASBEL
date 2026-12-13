"""
Settings View — ASB€L v0.7.72
User preferences: theme, language, display options and keyboard shortcuts help.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.config import ConfigManager
from core.managers.i18n import I18nManager
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.messages import show_message
from ui.managers.factory import create_button
from ui.managers.icons import get_hd_action_icon
from ui.managers.shortcut import ShortcutManager
from ui.managers.theme import ThemeManager
from ui.managers.translator import TranslatorManager
from ui.qt_compat import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
)
from ui.utils.assets import apply_font_scale, get_qss_font_px

# Configuration values, in the order of the entries of the matching combo box.
_THEME_CODES = ["light", "dark", "contrast"]
_LANGUAGE_CODES = ["fr", "nl", "de", "en"]
_FONT_CODES = ["normal", "large", "xlarge"]
_DENSITY_CODES = ["comfortable", "compact"]


def _index_of(codes: list[str], value: str) -> int:
    """Return the position of a configuration value in its list, or 0 when it is unknown."""
    return codes.index(value) if value in codes else 0


class SettingsView(BaseResponsiveView):
    """Preferences screen, saved in the user configuration."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_contents()

    def _build_contents(self):
        self.content_layout.setSpacing(16)

        self.lbl_t = QLabel(I18nManager.tr("settings"))
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        config = ConfigManager.load()

        # 1. Visual theme group
        theme_group = QGroupBox("Thème Visuel de l'Application")
        theme_form = QFormLayout(theme_group)
        theme_form.setVerticalSpacing(12)
        theme_form.setHorizontalSpacing(16)

        self.combo_theme = QComboBox()
        self.combo_theme.addItems(["Clair (Slate Material)", "Sombre (Dark Mode)", "Haute Lisibilité (Contrast)"])
        self.combo_theme.setCurrentIndex(_index_of(_THEME_CODES, config.get("theme", "light")))

        theme_form.addRow("Style d'interface :", self.combo_theme)

        self.btn_apply = QPushButton("Appliquer")
        self.btn_apply.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("save")
        if icon:
            self.btn_apply.setIcon(icon)

        apply_layout = QHBoxLayout()
        apply_layout.addWidget(self.btn_apply)
        apply_layout.addStretch()
        theme_form.addRow("", apply_layout)

        def apply_theme():
            theme_code = _THEME_CODES[self.combo_theme.currentIndex()]
            ConfigManager.set("theme", theme_code)
            main_window = self.window()
            if main_window and hasattr(main_window, "apply_theme_update"):
                main_window.apply_theme_update(theme_code)
            else:
                saved = ConfigManager.load()
                qss = ThemeManager.get_theme_qss(
                    theme_code,
                    font_size=get_qss_font_px(saved.get("font_scale", "normal")),
                    density=saved.get("density", "comfortable"),
                )
                app = QApplication.instance()
                if app:
                    app.setStyleSheet(qss)
            self.update_button_styles()
            show_message(self, "Thème Visuel", f"Thème <b>'{self.combo_theme.currentText()}'</b> enregistré et appliqué avec succès !", "success")

        self.btn_apply.clicked.connect(apply_theme)

        self.content_layout.addWidget(theme_group)

        # 2. Language and localization group
        language_group = QGroupBox("Langue de l'Interface et Localisation (FR / NL / DE / EN)")
        language_form = QFormLayout(language_group)
        language_form.setVerticalSpacing(12)
        language_form.setHorizontalSpacing(16)

        self.combo_lang = QComboBox()
        self.combo_lang.addItems(["Français (Belgique — ASBL)", "Nederlands (België — VZW)", "Deutsch (Belgien — WBO)", "English (International — NPO)"])
        self.combo_lang.setCurrentIndex(_index_of(_LANGUAGE_CODES, config.get("language", "fr")))

        language_form.addRow("Langue choisie :", self.combo_lang)

        self.btn_save_lang = QPushButton("Enregistrer la Langue")
        self.btn_save_lang.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("save")
        if icon:
            self.btn_save_lang.setIcon(icon)

        language_layout = QHBoxLayout()
        language_layout.addWidget(self.btn_save_lang)
        language_layout.addStretch()
        language_form.addRow("", language_layout)

        def save_language():
            language_code = _LANGUAGE_CODES[self.combo_lang.currentIndex()]
            I18nManager.set_language(language_code)

            main_window = self.window()
            if main_window and hasattr(main_window, "apply_language_update"):
                main_window.apply_language_update(language_code)
            else:
                TranslatorManager.apply_language(QApplication.instance(), language_code)

            acronym = I18nManager.get_entity_acronym(language_code)
            show_message(
                self,
                I18nManager.tr("language_saved"),
                f"<b>{I18nManager.tr('language')} : {self.combo_lang.currentText()}</b><br>"
                f"Dénomination légale : <b>{acronym}</b> ({I18nManager.get_entity_full_name(language_code)})",
                "success",
            )

        self.btn_save_lang.clicked.connect(save_language)
        self.content_layout.addWidget(language_group)

        # 3. Global display options group
        display_group = QGroupBox("Options d'Affichage et Personnalisation Globales")
        display_form = QFormLayout(display_group)
        display_form.setVerticalSpacing(12)
        display_form.setHorizontalSpacing(16)

        self.combo_font = QComboBox()
        self.combo_font.addItems(["Taille Normale (10 pt)", "Grande Taille (11.5 pt)", "Très Grande (13 pt)"])
        self.combo_font.setCurrentIndex(_index_of(_FONT_CODES, config.get("font_scale", "normal")))

        self.combo_density = QComboBox()
        self.combo_density.addItems(["Confortable (Espacement standard)", "Compacte (Gain de place vertical)"])
        self.combo_density.setCurrentIndex(_index_of(_DENSITY_CODES, config.get("density", "comfortable")))

        self.chk_alerts = QCheckBox("Afficher un rappel des échéances")
        self.chk_alerts.setChecked(config.get("show_legal_reminders", True))

        display_form.addRow("Echelle des polices :", self.combo_font)
        display_form.addRow("Densité d'affichage :", self.combo_density)
        display_form.addRow("Rappels d'échéance :", self.chk_alerts)

        self.btn_save_disp = QPushButton("Enregistrer")
        self.btn_save_disp.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("save")
        if icon:
            self.btn_save_disp.setIcon(icon)

        display_layout = QHBoxLayout()
        display_layout.addWidget(self.btn_save_disp)
        display_layout.addStretch()
        display_form.addRow("", display_layout)

        def save_display():
            font_scale = _FONT_CODES[self.combo_font.currentIndex()]
            density = _DENSITY_CODES[self.combo_density.currentIndex()]

            saved = ConfigManager.load()
            saved["font_scale"] = font_scale
            saved["density"] = density
            saved["show_legal_reminders"] = self.chk_alerts.isChecked()
            ConfigManager.save(saved)

            app = QApplication.instance()
            if app:
                apply_font_scale(app, font_scale)
                qss = ThemeManager.get_theme_qss(saved.get("theme", "light"), font_size=get_qss_font_px(font_scale), density=density)
                app.setStyleSheet(qss)

            self.update_button_styles()

            main_window = self.window()
            if main_window and hasattr(main_window, "switch_view") and hasattr(main_window, "current_index"):
                main_window.switch_view(main_window.current_index)
                main_window.update_fiscal_year_display()

            show_message(
                self, "Préférences d'Affichage", "<b>Vos préférences d'affichage et d'ergonomie ont été enregistrées sur le disque !</b>", "success"
            )

        self.btn_save_disp.clicked.connect(save_display)

        self.content_layout.addWidget(display_group)

        # 4. Help and keyboard shortcuts group
        shortcuts_group = QGroupBox("Aide et Raccourcis Clavier (Navigation Rapide)")
        shortcuts_form = QFormLayout(shortcuts_group)
        shortcuts_form.setVerticalSpacing(12)
        shortcuts_form.setHorizontalSpacing(16)

        shortcuts_info = QLabel(
            "<b>Aide mémoire des raccourcis clavier :</b><br>Accédez à tout moment au récapitulatif des raccourcis clavier (F1 ou Ctrl+H) pour accélérer la saisie."
        )
        shortcuts_info.setWordWrap(True)
        shortcuts_form.addRow("", shortcuts_info)

        self.btn_show_sc = create_button(
            "Afficher les Raccourcis Clavier (F1)", role="primary", icon="eye", on_click=lambda: ShortcutManager.show_shortcuts_dialog(self)
        )

        shortcuts_layout = QHBoxLayout()
        shortcuts_layout.addWidget(self.btn_show_sc)
        shortcuts_layout.addStretch()
        shortcuts_form.addRow("", shortcuts_layout)

        self.content_layout.addWidget(shortcuts_group)

        self.content_layout.addStretch()
        self.update_button_styles()

    def update_button_styles(self):
        """Re-apply the style and the icon of the save buttons (needed after a theme change)."""
        for name in ("btn_apply", "btn_save_lang", "btn_save_disp"):
            button = getattr(self, name, None)
            if button:
                button.setObjectName("secondaryBtn")
                icon = get_hd_action_icon("save")
                if icon:
                    button.setIcon(icon)

    def refresh_data(self):
        """Reload the saved preferences into the form fields."""
        config = ConfigManager.load()
        if hasattr(self, "lbl_t"):
            self.lbl_t.setText(I18nManager.tr("settings"))
        if hasattr(self, "combo_theme"):
            self.combo_theme.setCurrentIndex(_index_of(_THEME_CODES, config.get("theme", "light")))
        if hasattr(self, "combo_lang"):
            self.combo_lang.setCurrentIndex(_index_of(_LANGUAGE_CODES, config.get("language", "fr")))
        if hasattr(self, "combo_font"):
            self.combo_font.setCurrentIndex(_index_of(_FONT_CODES, config.get("font_scale", "normal")))
        if hasattr(self, "combo_density"):
            self.combo_density.setCurrentIndex(_index_of(_DENSITY_CODES, config.get("density", "comfortable")))
        if hasattr(self, "chk_alerts"):
            self.chk_alerts.setChecked(config.get("show_legal_reminders", True))
        self.update_button_styles()
