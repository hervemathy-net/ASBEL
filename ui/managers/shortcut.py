"""
ShortcutManager — Central registry of the keyboard shortcuts
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
from collections.abc import Callable
from typing import Any, ClassVar

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from ui.qt_compat import QT_AVAILABLE, QKeySequence, QShortcut, Qt


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in shortcut.py: {err}")


def _translate(key: str | None, params: dict[str, Any] | None, fallback: str) -> str:
    """Translate an i18n key (with optional parameters); fall back to the given text."""
    if not key:
        return fallback
    txt = I18nManager.tr(key)
    if txt == key:
        return fallback
    if params:
        try:
            return txt.format(**params)
        except Exception:
            return fallback
    return txt


class ShortcutManager:
    """
    Registers, lists and runs the global and contextual keyboard shortcuts of the application.
    """

    _registry: ClassVar[list[dict[str, Any]]] = []

    @classmethod
    def clear_registry(cls):
        """Empty the list of registered shortcuts (useful for reloads and tests)."""
        cls._registry.clear()

    @classmethod
    def register_shortcut(
        cls,
        parent_widget,
        key_sequence: str,
        callback: Callable,
        description: str = "",
        category: str = "Général",
        description_key: str | None = None,
        category_key: str | None = None,
        description_params: dict[str, Any] | None = None,
    ) -> Any:
        """
        Register a keyboard shortcut on a parent widget (e.g. the main window).

        Args:
            parent_widget: Widget that owns the shortcut.
            key_sequence: Key combination (e.g. "Ctrl+S").
            callback: Function called when the shortcut is activated.
            description: Text shown in the shortcut list.
            category: Category shown in the shortcut list.
            description_key: ``I18nManager`` key used to translate the description when displayed
                (language switch without restart).
            category_key: ``I18nManager`` key used to translate the category when displayed.
            description_params: Parameters substituted in the translated description.

        Returns:
            The underlying ``QShortcut`` object (None when Qt is unavailable).
        """
        shortcut_obj = None
        if QT_AVAILABLE and parent_widget:
            try:
                seq = QKeySequence(key_sequence)
                shortcut_obj = QShortcut(seq, parent_widget)
                if hasattr(shortcut_obj, "activated") and hasattr(shortcut_obj.activated, "connect"):
                    shortcut_obj.activated.connect(callback)
            except Exception as err:
                _log_ignored(err)

        entry = {
            "key": key_sequence,
            "description": description,
            "category": category,
            "description_key": description_key,
            "category_key": category_key,
            "description_params": description_params,
            "callback": callback,
            "shortcut_obj": shortcut_obj,
        }
        cls._registry.append(entry)
        return shortcut_obj

    @classmethod
    def get_registered_shortcuts(cls) -> list[dict[str, Any]]:
        """
        Return all the registered shortcuts, with description and category translated
        into the active language.
        """
        result = []
        for entry in cls._registry:
            item = dict(entry)
            item["description"] = _translate(entry.get("description_key"), entry.get("description_params"), entry.get("description", ""))
            item["category"] = _translate(entry.get("category_key"), None, entry.get("category", "Général"))
            result.append(item)
        return result

    @classmethod
    def _register_i18n(
        cls, parent_widget, key_sequence: str, callback: Callable, description_key: str, category_key: str, description_params: dict[str, Any] | None = None
    ) -> Any:
        """Register a shortcut whose description and category are translated."""
        return cls.register_shortcut(
            parent_widget,
            key_sequence,
            callback,
            description=_translate(description_key, description_params, ""),
            category=_translate(category_key, None, "Général"),
            description_key=description_key,
            category_key=category_key,
            description_params=description_params,
        )

    @classmethod
    def setup_window_shortcuts(cls, main_window) -> list[Any]:
        """
        Set up the standard keyboard shortcuts of the main window.

        Args:
            main_window: The main window; it may expose ``new_fiscal_year``, ``open_fiscal_year``,
                ``save_fiscal_year``, ``switch_view`` and ``stacked_widget``.

        Returns:
            The list of the created ``QShortcut`` objects.
        """
        cls.clear_registry()
        created = []

        if not main_window:
            return created

        # 1. Fiscal year management
        if hasattr(main_window, "new_fiscal_year"):
            created.append(cls._register_i18n(main_window, "Ctrl+Shift+N", main_window.new_fiscal_year, "sc_desc_new_exercise", "sc_cat_exercise"))

        if hasattr(main_window, "open_fiscal_year"):
            created.append(cls._register_i18n(main_window, "Ctrl+O", main_window.open_fiscal_year, "sc_desc_open_exercise", "sc_cat_exercise"))

        if hasattr(main_window, "save_fiscal_year"):
            created.append(cls._register_i18n(main_window, "Ctrl+S", main_window.save_fiscal_year, "sc_desc_save_exercise", "sc_cat_exercise"))

        # 2. Navigation between the modules (Ctrl+1 to Ctrl+0)
        def make_switch_fn(index):
            return lambda: main_window.switch_view(index) if hasattr(main_window, "switch_view") else None

        module_name_keys = [
            "nav_dashboard",
            "nav_journal",
            "nav_campaigns",
            "nav_counter",
            "nav_members",
            "nav_satellites",
            "nav_governance",
            "nav_documents",
            "nav_reports",
            "nav_settings",
        ]

        for i in range(min(10, len(module_name_keys))):
            key_num = str((i + 1) % 10)
            created.append(
                cls._register_i18n(
                    main_window,
                    f"Ctrl+{key_num}",
                    make_switch_fn(i),
                    "sc_desc_switch_module",
                    "sc_cat_navigation",
                    description_params={"module": I18nManager.tr(module_name_keys[i])},
                )
            )

        # 3. Contextual quick actions: the first method exposed by the current view is called
        def on_action_new():
            current = main_window.stacked_widget.currentWidget() if hasattr(main_window, "stacked_widget") else None
            if current is None:
                return
            for method_name in ("_edit_entry_action", "_edit_member_dialog", "_launch_campaign_action", "_open_counter_action"):
                if hasattr(current, method_name):
                    getattr(current, method_name)()
                    return

        created.append(cls._register_i18n(main_window, "Ctrl+N", on_action_new, "sc_desc_new_item", "sc_cat_quick"))

        def on_action_search():
            current = main_window.stacked_widget.currentWidget() if hasattr(main_window, "stacked_widget") else None
            if current and hasattr(current, "_search_action"):
                current._search_action()
            elif hasattr(main_window, "switch_view"):
                main_window.switch_view(1)  # Switch to the journal

        created.append(cls._register_i18n(main_window, "Ctrl+F", on_action_search, "sc_desc_search", "sc_cat_quick"))

        # 4. Contextual help: F1 and Ctrl+H open the help guide,
        #    which itself offers a button towards the shortcut list.
        def open_help():
            from ui.managers.help import HelpManager

            HelpManager.show_help_dialog(main_window)

        created.append(cls._register_i18n(main_window, "F1", open_help, "sc_desc_help_guide", "sc_cat_help"))
        created.append(cls._register_i18n(main_window, "Ctrl+H", open_help, "sc_desc_help_guide", "sc_cat_help"))

        return created

    @classmethod
    def show_shortcuts_dialog(cls, parent_widget):
        """
        Show a modal window listing all the active keyboard shortcuts.

        Args:
            parent_widget: Widget the dialog is attached to.
        """
        from ui.managers.dialog import DialogManager
        from ui.managers.factory import create_button
        from ui.managers.table import TableManager
        from ui.qt_compat import QLabel, QVBoxLayout

        dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("sc_dialog_title"), min_width=640, min_height=480)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        header = QLabel(f"<b>{I18nManager.tr('sc_header')}</b>")
        header.setObjectName("viewTitle")
        layout.addWidget(header)

        subtitle = QLabel(f"<i>{I18nManager.tr('sc_subtitle')}</i>")
        subtitle.setObjectName("subText")
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)

        # Shortcut table
        headers = [I18nManager.tr("sc_col_keys"), I18nManager.tr("sc_col_action"), I18nManager.tr("sc_col_category")]
        table = TableManager.create_table(headers=headers, parent=dlg)

        shortcuts = cls.get_registered_shortcuts()
        if shortcuts:
            rows = []
            for shortcut in shortcuts:
                key_item = TableManager.format_cell_item(shortcut.get("key", "—"), align="center")
                description_item = TableManager.format_cell_item(shortcut.get("description", "—"))
                category_item = TableManager.format_cell_item(shortcut.get("category", I18nManager.tr("sc_cat_general")), align="center")
                rows.append([key_item, description_item, category_item])
            TableManager.populate_table(table, rows)
        else:
            TableManager.populate_table(table, [], empty_message=I18nManager.tr("sc_empty"))

        table_widget = TableManager.get_widget(table, parent=dlg)
        if table_widget:
            layout.addWidget(table_widget, 1)

        layout.addWidget(create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept), 0, Qt.AlignCenter)

        dlg.exec()
