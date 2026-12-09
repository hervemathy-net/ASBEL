"""
UI Managers — Package Centralisé des Gestionnaires Graphiques d'ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from ui.managers.dialog import DialogManager
from ui.managers.export import ExportManager
from ui.managers.factory import UIFactory, create_button
from ui.managers.filter import SearchFilterManager
from ui.managers.form import FormManager, FormValidator
from ui.managers.help import HELP_TOPICS, HelpManager
from ui.managers.icons import (
    IconKey,
    IconManager,
    get_hd_action_icon,
    get_icon,
    get_lucide_icon,
)
from ui.managers.notification import NotificationManager
from ui.managers.print import PrintManager
from ui.managers.responsive import ResponsiveBreakpoint, ResponsiveManager
from ui.managers.shortcut import ShortcutManager
from ui.managers.sidebar import SidebarManager
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager

__all__ = [
    "HELP_TOPICS",
    "DialogManager",
    "ExportManager",
    "FormManager",
    "FormValidator",
    "HelpManager",
    "I18nManager",
    "IconKey",
    "IconManager",
    "NotificationManager",
    "PrintManager",
    "ResponsiveBreakpoint",
    "ResponsiveManager",
    "SearchFilterManager",
    "ShortcutManager",
    "SidebarManager",
    "TableManager",
    "ThemeManager",
    "UIFactory",
    "create_button",
    "get_hd_action_icon",
    "get_icon",
    "get_lucide_icon",
]
