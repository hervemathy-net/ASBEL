"""
Settings View — ASB€L v0.7.72
User preferences: theme, language, display options and keyboard shortcuts help.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.config import ConfigManager
from core.managers.i18n import I18nManager
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.messages import show_message
from ui.managers.factory import create_button, set_button_role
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
)
from ui.utils.assets import apply_font_scale, get_qss_font_px

# Configuration values, in the order of the entries of the matching combo box.
_THEME_CODES = ["light", "dark", "contrast"]
_LANGUAGE_CODES = ["fr", "nl", "de", "en"]
_FONT_CODES = ["normal", "large", "xlarge"]
_DENSITY_CODES = ["comfortable", "compact"]

# Translation keys of the combo box entries, in the same order as the codes above.
_THEME_KEYS = ["theme_light", "theme_dark", "theme_contrast"]
_FONT_KEYS = ["font_normal", "font_large", "font_xlarge"]
_DENSITY_KEYS = ["density_comfortable", "density_compact"]

# Each language is written in its own language, so these names are never translated.
_LANGUAGE_NAMES = ["Français (Belgique — ASBL)", "Nederlands (België — VZW)", "Deutsch (Belgien — WBO)", "English (International — NPO)"]


def _index_of(codes: list[str], value: str) -> int:
    """Return the position of a configuration value in its list, or 0 when it is unknown."""
    return codes.index(value) if value in codes else 0


def _translate_items(combo: QComboBox, keys: list[str]) -> None:
    """Write the translated labels into the entries of a combo box, keeping its selection."""
    for position, key in enumerate(keys):
        combo.setItemText(position, I18nManager.tr(key))


class SettingsView(BaseResponsiveView):
    """Preferences screen, saved in the user configuration."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_contents()

    def _build_contents(self):
        self.content_layout.setSpacing(16)

        # The texts of every widget are written by retranslate_ui, called at the end.
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        config = ConfigManager.load()

        # 1. Visual theme group
        self.theme_group = QGroupBox()
        theme_form = QFormLayout(self.theme_group)
        theme_form.setVerticalSpacing(12)
        theme_form.setHorizontalSpacing(16)

        self.combo_theme = QComboBox()
        self.combo_theme.addItems(_THEME_KEYS)
        self.combo_theme.setCurrentIndex(_index_of(_THEME_CODES, config.get("theme", "light")))

        self.style_label = QLabel()
        theme_form.addRow(self.style_label, self.combo_theme)

        self.btn_apply = create_button(I18nManager.tr("apply"), role="secondary", icon="save")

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
            show_message(
                self,
                I18nManager.tr("theme"),
                I18nManager.tr("theme_applied").format(theme=self.combo_theme.currentText()),
                "success",
            )

        self.btn_apply.clicked.connect(apply_theme)

        self.content_layout.addWidget(self.theme_group)

        # 2. Language and localization group
        self.language_group = QGroupBox()
        language_form = QFormLayout(self.language_group)
        language_form.setVerticalSpacing(12)
        language_form.setHorizontalSpacing(16)

        self.combo_lang = QComboBox()
        self.combo_lang.addItems(_LANGUAGE_NAMES)
        self.combo_lang.setCurrentIndex(_index_of(_LANGUAGE_CODES, config.get("language", "fr")))

        self.language_label = QLabel()
        language_form.addRow(self.language_label, self.combo_lang)

        self.btn_save_lang = create_button(I18nManager.tr("save_language"), role="secondary", icon="save")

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
                f"{I18nManager.tr('legal_name')} <b>{acronym}</b> ({I18nManager.get_entity_full_name(language_code)})",
                "success",
            )

        self.btn_save_lang.clicked.connect(save_language)
        self.content_layout.addWidget(self.language_group)

        # 3. Global display options group
        self.display_group = QGroupBox()
        display_form = QFormLayout(self.display_group)
        display_form.setVerticalSpacing(12)
        display_form.setHorizontalSpacing(16)

        self.combo_font = QComboBox()
        self.combo_font.addItems(_FONT_KEYS)
        self.combo_font.setCurrentIndex(_index_of(_FONT_CODES, config.get("font_scale", "normal")))

        self.combo_density = QComboBox()
        self.combo_density.addItems(_DENSITY_KEYS)
        self.combo_density.setCurrentIndex(_index_of(_DENSITY_CODES, config.get("density", "comfortable")))

        self.chk_alerts = QCheckBox()
        self.chk_alerts.setChecked(config.get("show_legal_reminders", True))

        self.font_label = QLabel()
        self.density_label = QLabel()
        self.reminders_label = QLabel()
        display_form.addRow(self.font_label, self.combo_font)
        display_form.addRow(self.density_label, self.combo_density)
        display_form.addRow(self.reminders_label, self.chk_alerts)

        self.btn_save_disp = create_button(I18nManager.tr("save"), role="secondary", icon="save")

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

            show_message(self, I18nManager.tr("display_saved_title"), I18nManager.tr("display_saved"), "success")

        self.btn_save_disp.clicked.connect(save_display)

        self.content_layout.addWidget(self.display_group)

        # 4. Help and keyboard shortcuts group
        self.shortcuts_group = QGroupBox()
        shortcuts_form = QFormLayout(self.shortcuts_group)
        shortcuts_form.setVerticalSpacing(12)
        shortcuts_form.setHorizontalSpacing(16)

        self.shortcuts_info = QLabel()
        self.shortcuts_info.setWordWrap(True)
        shortcuts_form.addRow("", self.shortcuts_info)

        self.btn_show_sc = create_button(
            I18nManager.tr("show_shortcuts"), role="primary", icon="eye", on_click=lambda: ShortcutManager.show_shortcuts_dialog(self)
        )

        shortcuts_layout = QHBoxLayout()
        shortcuts_layout.addWidget(self.btn_show_sc)
        shortcuts_layout.addStretch()
        shortcuts_form.addRow("", shortcuts_layout)

        self.content_layout.addWidget(self.shortcuts_group)

        self.content_layout.addStretch()
        self.retranslate_ui()
        self.update_button_styles()

    def retranslate_ui(self):
        """Write the texts of the active language into every label, button and combo box entry."""
        self.title_label.setText(I18nManager.tr("settings"))

        self.theme_group.setTitle(I18nManager.tr("visual_theme"))
        self.style_label.setText(I18nManager.tr("interface_style"))
        _translate_items(self.combo_theme, _THEME_KEYS)
        self.btn_apply.setText(I18nManager.tr("apply"))

        self.language_group.setTitle(f"{I18nManager.tr('interface_language')} (FR / NL / DE / EN)")
        self.language_label.setText(I18nManager.tr("language_choice"))
        self.btn_save_lang.setText(I18nManager.tr("save_language"))
        self.btn_save_lang.setToolTip(I18nManager.tr("save_language_tooltip"))

        self.display_group.setTitle(I18nManager.tr("display_options"))
        self.font_label.setText(I18nManager.tr("font_scale_label"))
        self.density_label.setText(I18nManager.tr("density_label"))
        self.reminders_label.setText(I18nManager.tr("reminders_label"))
        _translate_items(self.combo_font, _FONT_KEYS)
        _translate_items(self.combo_density, _DENSITY_KEYS)
        self.chk_alerts.setText(I18nManager.tr("reminders_check"))
        self.btn_save_disp.setText(I18nManager.tr("save"))

        self.shortcuts_group.setTitle(I18nManager.tr("help_and_shortcuts"))
        self.shortcuts_info.setText(I18nManager.tr("shortcuts_info"))
        self.btn_show_sc.setText(I18nManager.tr("show_shortcuts"))
        self.btn_show_sc.setToolTip(I18nManager.tr("shortcuts_tooltip"))

    def update_button_styles(self):
        """Re-apply the style and the icon of the save buttons (needed after a theme change)."""
        for name in ("btn_apply", "btn_save_lang", "btn_save_disp"):
            button = getattr(self, name, None)
            if button:
                icon = get_hd_action_icon("save")
                if icon:
                    button.setIcon(icon)
                # Restyles the button and adapts its icon to the active theme
                set_button_role(button, "secondary")

    def refresh_data(self):
        """Reload the saved preferences into the form fields."""
        config = ConfigManager.load()
        self.retranslate_ui()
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
