"""
Settings View — ASB€L v0.7.72
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.storage.config import ConfigManager
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.messages import afficher_message_asbel
from ui.managers import I18nManager, ShortcutManager, ThemeManager, create_button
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
from ui.utils.assets import appliquer_echelle_police, get_hd_action_icon, get_qss_font_px


class SettingsView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_contents()

    def _build_contents(self):
        self.content_layout.setSpacing(16)

        self.lbl_t = QLabel(I18nManager.tr("settings"))
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        cfg = ConfigManager.load()

        # 1. Groupe Thème Visuel
        grp_theme = QGroupBox("Thème Visuel de l'Application")
        t_lay = QFormLayout(grp_theme)
        t_lay.setVerticalSpacing(12)
        t_lay.setHorizontalSpacing(16)

        self.combo_theme = QComboBox()
        self.combo_theme.addItems(["Clair (Slate Material)", "Sombre (Dark Mode)", "Haute Lisibilité (Contrast)"])
        theme_val = cfg.get("theme", "light")
        theme_idx = 1 if theme_val == "dark" else (2 if theme_val == "contrast" else 0)
        self.combo_theme.setCurrentIndex(theme_idx)

        t_lay.addRow("Style d'interface :", self.combo_theme)

        self.btn_apply = QPushButton("Appliquer")
        self.btn_apply.setObjectName("secondaryBtn")
        icon_btn_apply = get_hd_action_icon("save")
        if icon_btn_apply:
            self.btn_apply.setIcon(icon_btn_apply)

        b_lay1 = QHBoxLayout()
        b_lay1.addWidget(self.btn_apply)
        b_lay1.addStretch()
        t_lay.addRow("", b_lay1)

        def apply_theme():
            t_str = "dark" if self.combo_theme.currentIndex() == 1 else ("contrast" if self.combo_theme.currentIndex() == 2 else "light")
            ConfigManager.set("theme", t_str)
            main_win = self.window()
            if main_win and hasattr(main_win, "apply_theme_update"):
                main_win.apply_theme_update(t_str)
            else:
                c_data = ConfigManager.load()
                qss = ThemeManager.get_theme_qss(
                    t_str,
                    font_size=get_qss_font_px(c_data.get("font_scale", "normal")),
                    density=c_data.get("density", "comfortable"),
                )
                app = QApplication.instance()
                if app:
                    app.setStyleSheet(qss)
            self.update_button_styles()
            afficher_message_asbel(self, "Thème Visuel", f"Thème <b>'{self.combo_theme.currentText()}'</b> enregistré et appliqué avec succès !", "success")

        self.btn_apply.clicked.connect(apply_theme)

        self.content_layout.addWidget(grp_theme)

        # 2. Groupe Langue et Localisation
        grp_lang = QGroupBox("Langue de l'Interface et Localisation (FR / NL / DE / EN)")
        f_lang = QFormLayout(grp_lang)
        f_lang.setVerticalSpacing(12)
        f_lang.setHorizontalSpacing(16)

        self.combo_lang = QComboBox()
        self.combo_lang.addItems(["Français (Belgique — ASBL)", "Nederlands (België — VZW)", "Deutsch (Belgien — WBO)", "English (International — NPO)"])
        lang_val = cfg.get("language", "fr")
        lang_idx = 1 if lang_val == "nl" else (2 if lang_val == "de" else (3 if lang_val == "en" else 0))
        self.combo_lang.setCurrentIndex(lang_idx)

        f_lang.addRow("Langue choisie :", self.combo_lang)

        self.btn_save_lang = QPushButton("Enregistrer la Langue")
        self.btn_save_lang.setObjectName("secondaryBtn")
        icon_btn_save_lang = get_hd_action_icon("save")
        if icon_btn_save_lang:
            self.btn_save_lang.setIcon(icon_btn_save_lang)

        b_lay_lang = QHBoxLayout()
        b_lay_lang.addWidget(self.btn_save_lang)
        b_lay_lang.addStretch()
        f_lang.addRow("", b_lay_lang)

        def save_lang_prefs():
            lang_codes = {0: "fr", 1: "nl", 2: "de", 3: "en"}
            sel_lang = lang_codes.get(self.combo_lang.currentIndex(), "fr")
            I18nManager.set_language(sel_lang)

            main_win = self.window()
            if main_win and hasattr(main_win, "apply_language_update"):
                main_win.apply_language_update(sel_lang)
            else:
                I18nManager.apply_qt_translator(QApplication.instance(), sel_lang)

            acronym = I18nManager.get_entity_acronym(sel_lang)
            afficher_message_asbel(
                self,
                I18nManager.tr("language_saved"),
                f"<b>{I18nManager.tr('language')} : {self.combo_lang.currentText()}</b><br>"
                f"Dénomination légale : <b>{acronym}</b> ({I18nManager.get_entity_full_name(sel_lang)})",
                "success",
            )

        self.btn_save_lang.clicked.connect(save_lang_prefs)
        self.content_layout.addWidget(grp_lang)

        # 3. Groupe Options d'Affichage et Ergonomie Globales
        grp_disp = QGroupBox("Options d'Affichage et Personnalisation Globales")
        f_disp = QFormLayout(grp_disp)
        f_disp.setVerticalSpacing(12)
        f_disp.setHorizontalSpacing(16)

        self.combo_font = QComboBox()
        self.combo_font.addItems(["Taille Normale (10 pt)", "Grande Taille (11.5 pt)", "Très Grande (13 pt)"])
        font_val = cfg.get("font_scale", "normal")
        font_idx = 1 if font_val == "large" else (2 if font_val == "xlarge" else 0)
        self.combo_font.setCurrentIndex(font_idx)

        self.combo_density = QComboBox()
        self.combo_density.addItems(["Confortable (Espacement standard)", "Compacte (Gain de place vertical)"])
        density_val = cfg.get("density", "comfortable")
        density_idx = 1 if density_val == "compact" else 0
        self.combo_density.setCurrentIndex(density_idx)

        self.chk_alerts = QCheckBox("Afficher un rappel des échéances")
        self.chk_alerts.setChecked(cfg.get("show_legal_reminders", True))

        f_disp.addRow("Echelle des polices :", self.combo_font)
        f_disp.addRow("Densité d'affichage :", self.combo_density)
        f_disp.addRow("Rappels d'échéance :", self.chk_alerts)

        self.btn_save_disp = QPushButton("Enregistrer")
        self.btn_save_disp.setObjectName("secondaryBtn")
        icon_btn_save_disp = get_hd_action_icon("save")
        if icon_btn_save_disp:
            self.btn_save_disp.setIcon(icon_btn_save_disp)

        b_lay2 = QHBoxLayout()
        b_lay2.addWidget(self.btn_save_disp)
        b_lay2.addStretch()
        f_disp.addRow("", b_lay2)

        def save_display_prefs():
            font_map = {0: "normal", 1: "large", 2: "xlarge"}
            density_map = {0: "comfortable", 1: "compact"}

            f_scale = font_map.get(self.combo_font.currentIndex(), "normal")
            dens = density_map.get(self.combo_density.currentIndex(), "comfortable")
            alerts = self.chk_alerts.isChecked()

            c_data = ConfigManager.load()
            c_data["font_scale"] = f_scale
            c_data["density"] = dens
            c_data["show_legal_reminders"] = alerts
            ConfigManager.save(c_data)

            app = QApplication.instance()
            if app:
                appliquer_echelle_police(app, f_scale)
                qss = ThemeManager.get_theme_qss(c_data.get("theme", "light"), font_size=get_qss_font_px(f_scale), density=dens)
                app.setStyleSheet(qss)

            self.update_button_styles()

            main_win = self.window()
            if main_win and hasattr(main_win, "switch_view") and hasattr(main_win, "current_index"):
                main_win.switch_view(main_win.current_index)
                main_win.update_exercise_display()

            afficher_message_asbel(
                self, "Préférences d'Affichage", "<b>Vos préférences d'affichage et d'ergonomie ont été enregistrées sur le disque !</b>", "success"
            )

        self.btn_save_disp.clicked.connect(save_display_prefs)

        self.content_layout.addWidget(grp_disp)

        # 4. Groupe Aide et Raccourcis Clavier
        grp_shortcuts = QGroupBox("Aide et Raccourcis Clavier (Navigation Rapide)")
        f_sc = QFormLayout(grp_shortcuts)
        f_sc.setVerticalSpacing(12)
        f_sc.setHorizontalSpacing(16)

        lbl_sc_info = QLabel(
            "<b>Aide mémoire des raccourcis clavier :</b><br>Accédez à tout moment au récapitulatif des raccourcis clavier (F1 ou Ctrl+H) pour accélérer la saisie."
        )
        lbl_sc_info.setWordWrap(True)
        f_sc.addRow("", lbl_sc_info)

        self.btn_show_sc = create_button(
            "Afficher les Raccourcis Clavier (F1)", role="primary", icon="eye", on_click=lambda: ShortcutManager.show_shortcuts_dialog(self)
        )

        b_lay3 = QHBoxLayout()
        b_lay3.addWidget(self.btn_show_sc)
        b_lay3.addStretch()
        f_sc.addRow("", b_lay3)

        self.content_layout.addWidget(grp_shortcuts)

        self.content_layout.addStretch()
        self.update_button_styles()

    def update_button_styles(self):
        if hasattr(self, "btn_apply") and self.btn_apply:
            self.btn_apply.setObjectName("secondaryBtn")
            icon_btn_apply = get_hd_action_icon("save")
            if icon_btn_apply:
                self.btn_apply.setIcon(icon_btn_apply)
        if hasattr(self, "btn_save_lang") and self.btn_save_lang:
            self.btn_save_lang.setObjectName("secondaryBtn")
            icon_btn_save_lang = get_hd_action_icon("save")
            if icon_btn_save_lang:
                self.btn_save_lang.setIcon(icon_btn_save_lang)
        if hasattr(self, "btn_save_disp") and self.btn_save_disp:
            self.btn_save_disp.setObjectName("secondaryBtn")
            icon_btn_save_disp = get_hd_action_icon("save")
            if icon_btn_save_disp:
                self.btn_save_disp.setIcon(icon_btn_save_disp)

    def refresh_data(self):
        cfg = ConfigManager.load()
        if hasattr(self, "lbl_t"):
            self.lbl_t.setText(I18nManager.tr("settings"))
        if hasattr(self, "combo_theme"):
            t_val = cfg.get("theme", "light")
            self.combo_theme.setCurrentIndex(1 if t_val == "dark" else (2 if t_val == "contrast" else 0))
        if hasattr(self, "combo_lang"):
            l_val = cfg.get("language", "fr")
            self.combo_lang.setCurrentIndex(1 if l_val == "nl" else (2 if l_val == "de" else (3 if l_val == "en" else 0)))
        if hasattr(self, "combo_font"):
            f_val = cfg.get("font_scale", "normal")
            self.combo_font.setCurrentIndex(1 if f_val == "large" else (2 if f_val == "xlarge" else 0))
        if hasattr(self, "combo_density"):
            d_val = cfg.get("density", "comfortable")
            self.combo_density.setCurrentIndex(1 if d_val == "compact" else 0)
        if hasattr(self, "chk_alerts"):
            self.chk_alerts.setChecked(cfg.get("show_legal_reminders", True))
        self.update_button_styles()
