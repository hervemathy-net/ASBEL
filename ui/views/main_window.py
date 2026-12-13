"""
Main Window — ASB€L v0.7.73
Collapsible sidebar (icons only / expanded), smooth scrolling and fiscal year (.asbel container) management.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import os
import shutil
import tempfile

from core.managers.config import ConfigManager
from core.managers.container import AsbelContainerManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from ui.components.responsive_grid import ResponsiveGrid
from ui.dialogs.fiscal_year_wizard import new_fiscal_year_wizard
from ui.dialogs.legal_dialogs import (
    edit_organization_details,
    show_deadlines_calendar,
    show_overdue_reminder,
)
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers.factory import create_button, set_button_role
from ui.managers.icons import get_hd_action_icon
from ui.managers.responsive import ResponsiveManager
from ui.managers.shortcut import ShortcutManager
from ui.managers.sidebar import SidebarManager
from ui.managers.theme import ThemeManager
from ui.managers.translator import TranslatorManager
from ui.qt_compat import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPixmap,
    QPushButton,
    QStackedWidget,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon, get_icon_path, get_qss_font_px
from ui.views.campaigns_view import CampaignsView
from ui.views.counter_view import CounterView
from ui.views.dashboard_view import DashboardView
from ui.views.documents_archive_view import DocumentsArchiveView
from ui.views.governance_view import GovernanceView
from ui.views.journal_view import JournalView
from ui.views.members_dues_view import MembersDuesView
from ui.views.regulatory_tools_view import RegulatoryToolsView
from ui.views.reports_view import ReportsView
from ui.views.settings_view import SettingsView


def _log_ignored(err):
    """Log an ignored incident without ever raising an exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans main_window.py: {err}")


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ASB€L — Comptabilité et Gestion simplifiée des Nano-ASBL")
        self.resize(1180, 800)
        apply_window_icon(self)

        self.active_year = 2026
        self.active_asbel_file = None
        self.fiscal_year_frozen = False
        self._sidebar_collapsed_val = False
        self.current_index = 0

        self._init_ui()

    def _init_ui(self):
        self.modules = [
            ("dashboard", "layout-grid", I18nManager.tr("dashboard"), DashboardView),
            ("journal", "book-open", I18nManager.tr("journal"), JournalView),
            ("campaigns", "rocket", I18nManager.tr("campaigns"), CampaignsView),
            ("counter", "shopping-bag", I18nManager.tr("counter"), CounterView),
            ("members", "users", I18nManager.tr("members"), MembersDuesView),
            ("satellites", "shield-check", I18nManager.tr("satellites"), RegulatoryToolsView),
            ("governance", "file-check", I18nManager.tr("governance"), GovernanceView),
            ("documents", "folder", I18nManager.tr("documents"), DocumentsArchiveView),
            ("reports", "pie-chart", I18nManager.tr("reports"), ReportsView),
            ("settings", "settings", I18nManager.tr("settings"), SettingsView),
        ]

        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_vbox = QVBoxLayout(main_widget)
        main_vbox.setContentsMargins(8, 8, 8, 8)
        main_vbox.setSpacing(6)

        # 1. Header Banner
        header_frame = QFrame(self)
        header_frame.setObjectName("headerFrame")
        header_frame.setAttribute(Qt.WA_StyledBackground, True)
        header_lay = QHBoxLayout(header_frame)
        header_lay.setContentsMargins(10, 6, 10, 6)

        icon_path = get_icon_path()
        if icon_path and os.path.exists(icon_path):
            lbl_logo = QLabel()
            pix = QPixmap(icon_path)
            if not pix.isNull():
                lbl_logo.setPixmap(pix.scaled(36, 36, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                header_lay.addWidget(lbl_logo)

        lbl_title = QLabel("<b>ASB€L</b><font color='#ffffff' size='3'>v0.7.73</font>")
        lbl_title.setObjectName("headerTitle")
        header_lay.addWidget(lbl_title)

        header_lay.addStretch()

        self.lbl_ex_info = QLabel()
        self.lbl_ex_info.setObjectName("exerciseInfo")
        self.lbl_ex_info.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header_lay.addWidget(self.lbl_ex_info)

        main_vbox.addWidget(header_frame)

        # 2. Fiscal year bar (.asbel container)
        fiscal_year_bar = QFrame(self)
        fiscal_year_bar.setObjectName("exerciseBar")
        fiscal_year_bar.setAttribute(Qt.WA_StyledBackground, True)
        bar_layout = QHBoxLayout(fiscal_year_bar)
        bar_layout.setContentsMargins(8, 4, 8, 4)
        bar_layout.setSpacing(6)

        self.btn_new_ex = QPushButton(f"{I18nManager.tr('new')} (.asbel)")
        self.btn_new_ex.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("new")
        if icon:
            self.btn_new_ex.setIcon(icon)
        self.btn_new_ex.setToolTip("Créer un nouvel exercice comptable annuel (.asbel)")
        self.btn_new_ex.clicked.connect(self.new_fiscal_year)
        bar_layout.addWidget(self.btn_new_ex)

        self.btn_open_ex = QPushButton(f"{I18nManager.tr('open')} (.asbel)")
        self.btn_open_ex.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("open")
        if icon:
            self.btn_open_ex.setIcon(icon)
        self.btn_open_ex.setToolTip("Ouvrir et désarchiver un fichier d'exercice (.asbel)")
        self.btn_open_ex.clicked.connect(self.open_fiscal_year)
        bar_layout.addWidget(self.btn_open_ex)

        self.btn_save_ex = QPushButton(I18nManager.tr("save"))
        self.btn_save_ex.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("save")
        if icon:
            self.btn_save_ex.setIcon(icon)
        self.btn_save_ex.setToolTip("Sauvegarder l'exercice en cours sous un conteneur .asbel")
        self.btn_save_ex.clicked.connect(self.save_fiscal_year)
        bar_layout.addWidget(self.btn_save_ex)

        acronym = I18nManager.get_entity_acronym()
        self.btn_asbel_meta = QPushButton(f"{I18nManager.tr('identity')} {acronym}")
        self.btn_asbel_meta.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("identity")
        if icon:
            self.btn_asbel_meta.setIcon(icon)
        self.btn_asbel_meta.setToolTip("Consulter et modifier le nom, le BCE et l'IBAN de l'association pour l'exercice actif")
        self.btn_asbel_meta.clicked.connect(lambda: edit_organization_details(self))
        bar_layout.addWidget(self.btn_asbel_meta)

        self.btn_echeances = QPushButton(I18nManager.tr("calendar"))
        self.btn_echeances.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("calendar")
        if icon:
            self.btn_echeances.setIcon(icon)
        self.btn_echeances.setToolTip("Consulter le calendrier des formalités et échéances légales belges (AG, Greffe, TVA, IPM, UBO)")
        self.btn_echeances.clicked.connect(lambda: show_deadlines_calendar(self))
        bar_layout.addWidget(self.btn_echeances)

        self.btn_help_sc = QPushButton(f"{I18nManager.tr('help')} (F1)")
        self.btn_help_sc.setObjectName("secondaryBtn")
        icon = get_hd_action_icon("search")
        if icon:
            self.btn_help_sc.setIcon(icon)
        self.btn_help_sc.setToolTip("Afficher le récapitulatif des raccourcis clavier et l'aide rapide (F1 ou Ctrl+H)")
        self.btn_help_sc.clicked.connect(lambda: ShortcutManager.show_shortcuts_dialog(self))
        bar_layout.addWidget(self.btn_help_sc)

        self.btn_freeze = create_button(
            "Dégelé",
            role="secondary",
            icon="unfreeze",
            tooltip="Clôturer ou geler l'exercice actif pour empêcher les modifications",
            on_click=self.toggle_freeze,
        )
        bar_layout.addWidget(self.btn_freeze)

        bar_layout.addStretch()

        main_vbox.addWidget(fiscal_year_bar)

        # 3. Layout principal (Sidebar Scrollable via SidebarManager + Stacked Views)
        middle_layout = QHBoxLayout()
        middle_layout.setSpacing(8)

        self.stacked_widget = QStackedWidget(self)
        for idx, (mod_key, icon_str, label, view_class) in enumerate(self.modules):
            view_instance = view_class(self)
            self.stacked_widget.addWidget(view_instance)

        self.sidebar_manager = SidebarManager(self, self.modules, lambda idx: self.switch_view(idx, from_sidebar=True))

        middle_layout.addWidget(self.sidebar_manager.get_widget())
        middle_layout.addWidget(self.stacked_widget, 1)

        main_vbox.addLayout(middle_layout, 1)

        self.update_fiscal_year_display()
        self.switch_view(0)
        ShortcutManager.setup_window_shortcuts(self)
        self.statusBar().showMessage("Conception : Hervé Mathy")

    @property
    def sidebar_scroll(self):
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.scroll_area
        return None

    @sidebar_scroll.setter
    def sidebar_scroll(self, val):
        pass

    @property
    def sidebar_buttons(self):
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.buttons
        return []

    @sidebar_buttons.setter
    def sidebar_buttons(self, val):
        pass

    @property
    def btn_toggle_sidebar(self):
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.btn_toggle
        return None

    @btn_toggle_sidebar.setter
    def btn_toggle_sidebar(self, val):
        pass

    @property
    def sidebar_collapsed(self) -> bool:
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.collapsed
        return getattr(self, "_sidebar_collapsed_val", False)

    @sidebar_collapsed.setter
    def sidebar_collapsed(self, val: bool):
        self._sidebar_collapsed_val = bool(val)
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            self.sidebar_manager.set_collapsed(val)

    def toggle_sidebar_collapse(self):
        self.sidebar_manager.toggle_collapse()

    def update_sidebar_toggle_icon(self):
        self.sidebar_manager.update_toggle_icon()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        ResponsiveManager.handle_window_resize(self)

    def apply_language_update(self, lang_code: str | None = None):
        """
        Apply the translations to the whole interface when the language changes.

        Args:
            lang_code: Language code (fr, nl, de, en); the current language when omitted.
        """
        lang_code = lang_code or I18nManager.get_current_language()
        I18nManager.set_language(lang_code)
        TranslatorManager.apply_language(QApplication.instance(), lang_code)

        acronym = I18nManager.get_entity_acronym(lang_code)

        if lang_code == "nl":
            self.setWindowTitle(f"ASB€L — Boekhouding en vereenvoudigd beheer voor Nano-{acronym}'s")
        elif lang_code == "de":
            self.setWindowTitle(f"ASB€L — Buchhaltung und vereinfachte Verwaltung für Nano-{acronym}")
        elif lang_code == "en":
            self.setWindowTitle(f"ASB€L — Accounting and Simplified Management for Nano-{acronym}s")
        else:
            self.setWindowTitle(f"ASB€L — Comptabilité et Gestion simplifiée des Nano-{acronym}")

        if hasattr(self, "btn_new_ex") and self.btn_new_ex:
            self.btn_new_ex.setText(f"{I18nManager.tr('new', lang_code)} (.asbel)")
        if hasattr(self, "btn_open_ex") and self.btn_open_ex:
            self.btn_open_ex.setText(f"{I18nManager.tr('open', lang_code)} (.asbel)")
        if hasattr(self, "btn_save_ex") and self.btn_save_ex:
            self.btn_save_ex.setText(I18nManager.tr("save", lang_code))
        if hasattr(self, "btn_asbel_meta") and self.btn_asbel_meta:
            self.btn_asbel_meta.setText(f"{I18nManager.tr('identity', lang_code)} {acronym}")
        if hasattr(self, "btn_echeances") and self.btn_echeances:
            self.btn_echeances.setText(I18nManager.tr("calendar", lang_code))
        if hasattr(self, "btn_help_sc") and self.btn_help_sc:
            self.btn_help_sc.setText(f"{I18nManager.tr('help', lang_code)} (F1)")

        new_modules = []
        for mod_key, icon_key, label, view_class in self.modules:
            new_label = I18nManager.tr(mod_key, lang_code)
            new_modules.append((mod_key, icon_key, new_label, view_class))
        self.modules = new_modules

        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            self.sidebar_manager.modules = self.modules
            self.sidebar_manager.switch_view(self.current_index)

        self.update_fiscal_year_display()
        self.refresh_all_views()

    def update_fiscal_year_display(self):
        """Refresh the fiscal year banner and the freeze button."""
        freeze_str = "GELÉ" if self.fiscal_year_frozen else "DÉGELÉ"
        is_narrow = ResponsiveManager.is_narrow(self.width())

        if not self.active_asbel_file:
            if is_narrow:
                text = "<b>Aucun exercice chargé</b><br><i>[ Aucun conteneur .asbel ]</i><br><b>Statut :</b>Non chargé"
            else:
                text = "<b>Aucun exercice chargé</b>&nbsp;|&nbsp; <i>[ Aucun conteneur .asbel ]</i>&nbsp;|&nbsp; <b>Statut :</b>Non chargé"
        else:
            file_name = os.path.basename(self.active_asbel_file)
            if is_narrow:
                text = f"<b>Exercice Actif :</b>{self.active_year}<br><i>[ Fichier : {file_name} ]</i><br><b>Statut :</b>{freeze_str}"
            else:
                text = f"<b>Exercice Actif :</b>{self.active_year} &nbsp;|&nbsp; <i>[ Fichier : {file_name} ]</i>&nbsp;|&nbsp; <b>Statut :</b>{freeze_str}"

        self.lbl_ex_info.setText(text)
        if self.fiscal_year_frozen:
            self.btn_freeze.setText(" Exercice Gelé")
            icon_key, role = "lock", "danger"
        else:
            self.btn_freeze.setText(" Exercice Actif")
            icon_key, role = "unlock", "secondary"
        icon = get_hd_action_icon(icon_key)
        if icon:
            self.btn_freeze.setIcon(icon)
        # Restyles the button and adapts its icon to the new background
        set_button_role(self.btn_freeze, role)

    def refresh_all_views(self):
        """Reload the data of every view."""
        for idx in range(self.stacked_widget.count()):
            view = self.stacked_widget.widget(idx)
            if hasattr(view, "refresh_data"):
                try:
                    view.refresh_data()
                except Exception as err:
                    _log_ignored(err)

    def new_fiscal_year(self):
        """Start the step-by-step wizard creating a new fiscal year (.asbel container)."""
        new_fiscal_year_wizard(self)

    def open_fiscal_year(self):
        """Open an existing fiscal year container (.asbel) and make it the active session."""
        path = ask_file_path(self, "Ouvrir un conteneur d'exercice (.asbel)", "Conteneurs d'exercice ASB€L (*.asbel *.zip)", mode="open")
        if not path:
            return

        temp_dir = tempfile.mkdtemp(prefix="asbel_ex_")
        result = AsbelContainerManager.unpack_asbel(path, temp_dir)
        if not result.get("success"):
            shutil.rmtree(temp_dir, ignore_errors=True)
            show_message(self, "Erreur d'Ouverture", f"Erreur lors de l'ouverture du conteneur :<br>{result.get('error')}", "error")
            return

        SessionManager.set_session_dir(temp_dir)
        self.active_asbel_file = path
        self.active_year = result.get("year", 2026)
        self.update_fiscal_year_display()
        self.refresh_all_views()
        show_message(
            self,
            "Exercice Chargé",
            f"<b>Conteneur d'exercice chargé avec succès !</b><br><br><b>Année :</b>{self.active_year}<br><b>Fichier :</b>{os.path.basename(path)}",
            "success",
        )
        if ConfigManager.get("show_legal_reminders", True):
            show_overdue_reminder(self)

    def save_fiscal_year(self):
        """Save the fiscal year as a .asbel container, at a new location or under a new name."""
        default_name = f"exercice_{self.active_year}.asbel"
        path = ask_file_path(
            self, "Enregistrer l'exercice sous (.asbel)", "Conteneurs d'exercice ASB€L (*.asbel *.zip)", mode="save", default_name=default_name
        )
        if not path:
            return

        if not path.endswith(".asbel") and not path.endswith(".zip"):
            path += ".asbel"
        self.active_asbel_file = path
        session_dir = SessionManager.get_session_dir()
        AsbelContainerManager.pack_asbel(self.active_asbel_file, str(session_dir), year=self.active_year)
        show_message(
            self,
            "Enregistrement Réussi",
            f"<b>Exercice {self.active_year} sauvegardé avec succès sous :</b><br>{os.path.basename(self.active_asbel_file)}",
            "success",
        )
        self.update_fiscal_year_display()
        self.refresh_all_views()

    def toggle_freeze(self):
        """Freeze or unfreeze the active fiscal year."""
        self.fiscal_year_frozen = not self.fiscal_year_frozen
        status = "GELÉ (lecture seule)" if self.fiscal_year_frozen else "DÉGELÉ (modifications autorisées)"
        show_message(self, "Statut Exercice", f"<b>Statut de l'exercice {self.active_year} :</b><br>{status}", "info")
        self.update_fiscal_year_display()
        self.refresh_all_views()

    def apply_theme_update(self, theme_name: str = "light"):
        """
        Apply a theme to the whole application.

        Args:
            theme_name: Name of the theme (light, dark or high contrast).
        """
        # Font size and density come from the configuration: without them, every theme
        # change reset the font to 13 px and the density to "comfortable".
        config = ConfigManager.load()
        qss = ThemeManager.get_theme_qss(
            theme_name,
            font_size=get_qss_font_px(config.get("font_scale", "normal")),
            density=config.get("density", "comfortable"),
        )
        app = QApplication.instance()
        if app:
            app.setStyleSheet(qss)
        self.switch_view(self.current_index)
        self.update_fiscal_year_display()

    def switch_view(self, index: int, from_sidebar: bool = False):
        if 0 <= index < len(self.modules):
            self.current_index = index
            self.stacked_widget.setCurrentIndex(index)
            if hasattr(self, "sidebar_manager") and self.sidebar_manager and not from_sidebar:
                self.sidebar_manager.switch_view(index)
            self.statusBar().showMessage("Conception : Hervé Mathy")
            current_view = self.stacked_widget.currentWidget()
            if current_view:
                if hasattr(current_view, "refresh_data"):
                    try:
                        current_view.refresh_data()
                    except Exception as err:
                        _log_ignored(err)

                for grid in current_view.findChildren(ResponsiveGrid):
                    grid._rearrange(force=True)

    def closeEvent(self, event):
        if getattr(self, "active_asbel_file", None) and os.path.exists(self.active_asbel_file):
            try:
                session_dir = SessionManager.get_session_dir()
                AsbelContainerManager.pack_asbel(self.active_asbel_file, str(session_dir), year=self.active_year)
            except Exception as err:
                _log_ignored(err)
        SessionManager.cleanup()
        super().closeEvent(event)
