"""
Main Window — ASB€L
Collapsible sidebar (icons only / expanded), smooth scrolling and fiscal year (.asbel container) management.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import os
import shutil
import tempfile

from core.managers.config import ConfigManager
from core.managers.container import AsbelContainerManager
from core.managers.i18n import I18nManager
from core.managers.nomad import NomadManager
from core.managers.session import SessionManager
from core.utils.encryption import is_encrypted_file
from core.utils.filenames import NOMAD_EXTENSION
from ui.components.responsive_grid import ResponsiveGrid
from ui.dialogs.bank_statement_dialogs import remind_statements
from ui.dialogs.fiscal_year_wizard import new_fiscal_year_wizard, require_fiscal_year
from ui.dialogs.legal_dialogs import (
    edit_organization_details,
    show_overdue_reminder,
)
from ui.dialogs.messages import ask_file_path, show_message
from ui.dialogs.password_dialogs import ask_password
from ui.managers.factory import create_button, set_button_role
from ui.managers.help import HelpManager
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
    QMenu,
    QPixmap,
    QStackedWidget,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import apply_window_icon, get_icon_path, get_qss_font_px
from ui.utils.background import run_in_background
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
        SessionManager.get_logger().debug(f"Ignored incident in main_window.py: {err}")


# Modules available when a nomad file (partial container) is open
NOMAD_MODULES = ("campaigns", "counter")


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(I18nManager.tr("mw_window_title").format(acronym=I18nManager.get_entity_acronym()))
        self.resize(1180, 800)
        apply_window_icon(self)

        self.active_year = None
        self.container_path = None
        # Passwords of the encrypted containers opened in this session, by container path (kept in memory only)
        self.container_passwords: dict[str, str] = {}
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

        app = QApplication.instance()
        version = app.applicationVersion() if app else ""
        lbl_title = QLabel(f"<font size='5'>ASB€L</font><font size='1'>&nbsp;&nbsp;{version}</font>")
        lbl_title.setObjectName("headerTitle")
        header_lay.addWidget(lbl_title)

        header_lay.addStretch()

        self.fiscal_year_label = QLabel()
        self.fiscal_year_label.setObjectName("exerciseInfo")
        self.fiscal_year_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header_lay.addWidget(self.fiscal_year_label)

        main_vbox.addWidget(header_frame)

        # 2. Fiscal year bar (.asbel container)
        fiscal_year_bar = QFrame(self)
        fiscal_year_bar.setObjectName("exerciseBar")
        fiscal_year_bar.setAttribute(Qt.WA_StyledBackground, True)
        bar_layout = QHBoxLayout(fiscal_year_bar)
        bar_layout.setContentsMargins(8, 4, 8, 4)
        bar_layout.setSpacing(6)

        self.file_button = create_button(
            I18nManager.tr("mw_file_button"),
            role="secondary",
            icon="open",
            tooltip=I18nManager.tr("mw_file_tooltip"),
        )
        self.file_menu = QMenu(self.file_button)
        self.file_menu.setToolTipsVisible(True)
        menu_entries = (
            ("new_action", "new", "new", "mw_new_tooltip", self.new_fiscal_year),
            ("open_action", "open", "open", "mw_open_tooltip", self.open_fiscal_year),
            ("save_action", "save", "save", "mw_save_tooltip", self.save_fiscal_year),
            ("export_action", "export", "export", "mw_export_tooltip", self.export_fiscal_year),
        )
        for attribute, text_key, icon_key, tooltip_key, handler in menu_entries:
            action = self.file_menu.addAction(I18nManager.tr(text_key))
            action.triggered.connect(handler)
            action.setToolTip(I18nManager.tr(tooltip_key))
            icon = get_hd_action_icon(icon_key)
            if icon:
                action.setIcon(icon)
            setattr(self, attribute, action)
        self.file_menu.addSeparator()
        self.freeze_action = self.file_menu.addAction(I18nManager.tr("mw_active_button"))
        self.freeze_action.triggered.connect(lambda _checked=False: self.toggle_freeze())
        self.freeze_action.setToolTip(I18nManager.tr("mw_freeze_tooltip"))
        self.file_button.setMenu(self.file_menu)
        bar_layout.addWidget(self.file_button)

        acronym = I18nManager.get_entity_acronym()
        self.identity_button = create_button(
            f"{I18nManager.tr('identity')} {acronym}",
            role="secondary",
            icon="identity",
            tooltip=I18nManager.tr("mw_identity_tooltip"),
            on_click=lambda: edit_organization_details(self),
        )
        bar_layout.addWidget(self.identity_button)

        self.help_button = create_button(
            "? (F1)",
            role="secondary",
            icon="search",
            tooltip=I18nManager.tr("mw_help_tooltip"),
            on_click=lambda: HelpManager.show_help_dialog(self),
        )
        bar_layout.addWidget(self.help_button)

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
        self.statusBar().showMessage(I18nManager.tr("mw_credit"))

    @property
    def is_partial(self) -> bool:
        """Tell whether the open container is a nomad file, which only carries the campaigns and the counter."""
        return bool(self.container_path) and NomadManager.is_partial()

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
        self.setWindowTitle(I18nManager.tr("mw_window_title", lang_code).format(acronym=acronym))
        self.statusBar().showMessage(I18nManager.tr("mw_credit", lang_code))

        bar_buttons = (
            ("identity_button", f"{I18nManager.tr('identity', lang_code)} {acronym}", "mw_identity_tooltip"),
            ("help_button", f"{I18nManager.tr('help', lang_code)} (F1)", "mw_help_tooltip"),
        )
        for attribute, text, tooltip_key in bar_buttons:
            button = getattr(self, attribute, None)
            if button:
                button.setText(text)
                button.setToolTip(I18nManager.tr(tooltip_key, lang_code))
        self.file_button.setText(I18nManager.tr("mw_file_button", lang_code))
        self.file_button.setToolTip(I18nManager.tr("mw_file_tooltip", lang_code))
        for action, key, tooltip_key in (
            (self.new_action, "new", "mw_new_tooltip"),
            (self.open_action, "open", "mw_open_tooltip"),
            (self.save_action, "save", "mw_save_tooltip"),
            (self.export_action, "export", "mw_export_tooltip"),
        ):
            action.setText(I18nManager.tr(key, lang_code))
            action.setToolTip(I18nManager.tr(tooltip_key, lang_code))
        self.freeze_action.setToolTip(I18nManager.tr("mw_freeze_tooltip", lang_code))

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
        if self.is_partial:
            freeze_str = I18nManager.tr("mw_status_partial")
        else:
            freeze_str = I18nManager.tr("mw_status_frozen" if self.fiscal_year_frozen else "mw_status_unfrozen")
        is_narrow = ResponsiveManager.is_narrow(self.width())
        separator = "<br>" if is_narrow else " &nbsp;|&nbsp; "

        if not self.container_path:
            parts = [
                f"<b>{I18nManager.tr('dash_no_year_loaded')}</b>",
                f"<i>[ {I18nManager.tr('mw_no_container')} ]</i>",
                f"<b>{I18nManager.tr('mw_label_status')}</b> {I18nManager.tr('mw_not_loaded')}",
            ]
        else:
            file_name = os.path.basename(self.container_path)
            parts = [
                f"<b>{I18nManager.tr('mw_label_year')}</b> {self.active_year}",
                f"<i>[ {I18nManager.tr('mw_label_file')} {file_name} ]</i>",
                f"<b>{I18nManager.tr('mw_label_status')}</b> {freeze_str}",
            ]
        text = separator.join(parts)

        self.fiscal_year_label.setText(text)
        if self.fiscal_year_frozen:
            self.freeze_action.setText(I18nManager.tr("mw_frozen_button"))
            icon_key, role = "lock", "danger"
        else:
            self.freeze_action.setText(I18nManager.tr("mw_active_button"))
            icon_key, role = "unlock", "secondary"
        icon = get_hd_action_icon(icon_key)
        if icon:
            self.freeze_action.setIcon(icon)
        # The file button turns red while the fiscal year is frozen, so the state stays visible
        set_button_role(self.file_button, role)
        self.freeze_action.setEnabled(not self.is_partial)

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
        path = ask_file_path(
            self,
            I18nManager.tr("sc_desc_open_exercise"),
            I18nManager.tr("mw_open_filter"),
            mode="open",
        )
        if not path:
            return

        password = None
        if is_encrypted_file(path):
            password = ask_password(
                self,
                I18nManager.tr("pw_open_title"),
                I18nManager.tr("pw_open_prompt").format(name=os.path.basename(path)),
            )
            if not password:
                return

        temp_dir = tempfile.mkdtemp(prefix="asbel_ex_")
        self._set_busy(True)
        run_in_background(
            lambda: AsbelContainerManager.unpack_asbel(path, temp_dir, password=password),
            lambda result: self._finish_open(path, temp_dir, result, password),
            lambda err: self._fail_open(temp_dir, err),
        )

    def _set_busy(self, is_busy: bool):
        """Block (or release) the whole window while a container is read or written in the background."""
        self.centralWidget().setEnabled(not is_busy)

    def _fail_open(self, temp_dir, err):
        """Discard the temporary directory and report the failure of the unpacking."""
        self._set_busy(False)
        shutil.rmtree(temp_dir, ignore_errors=True)
        show_message(self, I18nManager.tr("pm_open_failed_title"), I18nManager.tr("mw_open_failed").format(error=err), "error")

    def _finish_open(self, path, temp_dir, result, password=None):
        """Make the unpacked container the active session, or report why it could not be opened."""
        self._set_busy(False)
        if not result.get("success"):
            shutil.rmtree(temp_dir, ignore_errors=True)
            if result.get("wrong_password"):
                message = I18nManager.tr("pw_wrong")
            else:
                message = I18nManager.tr("mw_open_failed").format(error=result.get("error"))
            show_message(self, I18nManager.tr("pm_open_failed_title"), message, "error")
            return

        SessionManager.set_session_dir(temp_dir)
        self.container_path = path
        if password:
            self.container_passwords[path] = password
        else:
            self.container_passwords.pop(path, None)
        self.active_year = result.get("year") or datetime.date.today().year
        self.update_fiscal_year_display()
        self.refresh_all_views()
        show_message(
            self,
            I18nManager.tr("mw_loaded_title"),
            I18nManager.tr("mw_loaded").format(year=self.active_year, file=os.path.basename(path)),
            "success",
        )
        # A nomad file goes straight to its campaigns. Otherwise, one reminder at a time: the bank statements
        # are only mentioned when no deadline is overdue (the alert stays visible in the documents view anyway).
        if self.is_partial:
            self.display_module("campaigns")
        elif ConfigManager.get("show_legal_reminders", True) and not show_overdue_reminder(self):
            remind_statements(self)

    def save_fiscal_year(self):
        """Save the fiscal year silently in its current .asbel container (export when there is none yet)."""
        if not self.container_path:
            self.export_fiscal_year()
            return

        path = self.container_path
        session_dir = SessionManager.get_session_dir()
        year = self.active_year
        password = self.container_passwords.get(path)
        self._set_busy(True)
        run_in_background(
            lambda: AsbelContainerManager.pack_asbel(path, str(session_dir), year=year, password=password),
            lambda _result: self._finish_quick_save(path),
            self._fail_save,
        )

    def _finish_quick_save(self, path):
        """Release the window and confirm the silent save in the status bar."""
        self._set_busy(False)
        self.statusBar().showMessage(
            I18nManager.tr("mw_saved_status").format(year=self.active_year, file=os.path.basename(path)),
            5000,
        )

    def export_fiscal_year(self):
        """Export the fiscal year as a .asbel container, at a new location or under a new name."""
        if not require_fiscal_year(self, I18nManager.tr("mw_export_title"), allow_frozen=True):
            return
        # A nomad file is never exported as a complete fiscal year
        if self.is_partial:
            default_name = os.path.basename(self.container_path)
            filter_text = I18nManager.tr("nm_filter")
        else:
            default_name = I18nManager.tr("fw_default_filename").format(year=self.active_year)
            filter_text = I18nManager.tr("da_container_filter")
        path = ask_file_path(self, I18nManager.tr("mw_export_title"), filter_text, mode="save", default_name=default_name)
        if not path:
            return

        if self.is_partial:
            if not path.endswith(NOMAD_EXTENSION):
                path += NOMAD_EXTENSION
        elif not path.endswith((".asbel", ".zip")):
            path += ".asbel"
        session_dir = SessionManager.get_session_dir()
        year = self.active_year
        # An encrypted container stays encrypted, with the same password, when it is exported.
        password = self.container_passwords.get(self.container_path)
        self._set_busy(True)
        run_in_background(
            lambda: AsbelContainerManager.pack_asbel(path, str(session_dir), year=year, password=password),
            lambda _result: self._finish_save(path, password),
            self._fail_save,
        )

    def _finish_save(self, path, password=None):
        """Record the new container path once it is written, then refresh the interface."""
        self._set_busy(False)
        self.container_path = path
        if password:
            self.container_passwords[path] = password
        show_message(
            self,
            I18nManager.tr("mw_saved_title"),
            I18nManager.tr("mw_saved").format(year=self.active_year, file=os.path.basename(path)),
            "success",
        )
        self.update_fiscal_year_display()
        self.refresh_all_views()

    def _fail_save(self, err):
        """Release the window and report the failure of the save."""
        self._set_busy(False)
        show_message(self, I18nManager.tr("error"), I18nManager.tr("mw_save_failed").format(error=err), "error")

    def toggle_freeze(self):
        """Freeze or unfreeze the active fiscal year."""
        self.fiscal_year_frozen = not self.fiscal_year_frozen
        status = I18nManager.tr("mw_frozen_long" if self.fiscal_year_frozen else "mw_unfrozen_long")
        show_message(
            self,
            I18nManager.tr("mw_freeze_title"),
            I18nManager.tr("mw_freeze_text").format(year=self.active_year, status=status),
            "info",
        )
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
        if self.is_partial and 0 <= index < len(self.modules) and self.modules[index][0] not in NOMAD_MODULES:
            self.statusBar().showMessage(I18nManager.tr("mw_partial_module"), 5000)
            return
        if 0 <= index < len(self.modules):
            self.current_index = index
            self.stacked_widget.setCurrentIndex(index)
            if hasattr(self, "sidebar_manager") and self.sidebar_manager and not from_sidebar:
                self.sidebar_manager.switch_view(index)
            self.statusBar().showMessage(I18nManager.tr("mw_credit"))
            current_view = self.stacked_widget.currentWidget()
            if current_view:
                if hasattr(current_view, "refresh_data"):
                    try:
                        current_view.refresh_data()
                    except Exception as err:
                        _log_ignored(err)

                for grid in current_view.findChildren(ResponsiveGrid):
                    grid._rearrange(force=True)

    def display_module(self, module_key: str):
        """
        Show a module by its key.

        Args:
            module_key: Key of the module in ``self.modules`` (e.g. "counter" or "campaigns").
        """
        for index, (key, _icon, _label, _view) in enumerate(self.modules):
            if key == module_key:
                self.switch_view(index)
                return

    def closeEvent(self, event):
        if getattr(self, "container_path", None) and os.path.exists(self.container_path):
            try:
                session_dir = SessionManager.get_session_dir()
                AsbelContainerManager.pack_asbel(
                    self.container_path,
                    str(session_dir),
                    year=self.active_year,
                    password=self.container_passwords.get(self.container_path),
                )
            except Exception as err:
                _log_ignored(err)
        SessionManager.cleanup()
        super().closeEvent(event)
