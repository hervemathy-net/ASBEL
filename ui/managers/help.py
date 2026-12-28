"""
HelpManager — Central manager of the contextual help, the regulatory guides and the keyboard shortcuts
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

The titles and contents of the topics come from I18nManager (keys help_title_* and help_content_*),
without any text emoji (see CONVENTIONS.md).
"""

from pathlib import Path

from core.managers.i18n import I18nManager
from ui.qt_compat import (
    QT_AVAILABLE,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSize,
    Qt,
    QTextEdit,
    QVBoxLayout,
)

# Help topics (display order) and their Lucide icon.
# The texts are in I18nManager: help_title_<topic> and help_content_<topic>.
HELP_TOPICS = {
    "guide_general": {"icon": "book-open"},
    "tableau_bord": {"icon": "layout-grid"},
    "journal": {"icon": "file-text"},
    "membres": {"icon": "users"},
    "campagnes": {"icon": "shopping-bag"},
    "comptoir": {"icon": "calculator"},
    "gouvernance": {"icon": "scale"},
    "documents": {"icon": "folder"},
    "rapports": {"icon": "printer"},
    "parametres": {"icon": "settings"},
    "raccourcis": {"icon": "keyboard"},
    "tva": {"icon": "pie-chart"},
    "ipm": {"icon": "building"},
    "ubo": {"icon": "shield-check"},
    "volontaires": {"icon": "users"},
    "exercices": {"icon": "archive"},
    "licences": {"icon": "shield-check"},
}


# Languages tried, in this order, when the manual does not exist in the language of the interface
MANUAL_FALLBACK_LANGUAGES = ("en", "fr")


class HelpManager:
    """
    Central manager to show the contextual help,
    the Belgian regulatory guides and the keyboard shortcuts.
    """

    @classmethod
    def get_topic_info(cls, topic_key: str) -> dict:
        """Return the translated information of a topic: key, icon, title and HTML content."""
        key = topic_key if topic_key in HELP_TOPICS else "guide_general"
        return {
            "key": key,
            "icon": HELP_TOPICS[key]["icon"],
            "title": I18nManager.tr(f"help_title_{key}"),
            "content": I18nManager.tr(f"help_content_{key}"),
        }

    @classmethod
    def show_help_dialog(cls, parent_widget, initial_topic: str = "guide_general"):
        """
        Show a modal window listing all the help guides of ASB€L,
        with navigation by topic.
        """
        if not QT_AVAILABLE:
            return

        from ui.managers.dialog import DialogManager
        from ui.managers.factory import create_button
        from ui.managers.icons import get_icon
        from ui.managers.shortcut import ShortcutManager

        dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("help_dialog_title"), min_width=980, min_height=680)

        main_lay = QVBoxLayout(dlg)
        main_lay.setContentsMargins(24, 24, 24, 24)
        main_lay.setSpacing(16)

        hdr = QLabel(f"<b>{I18nManager.tr('help_center_header')}</b>")
        hdr.setObjectName("viewTitle")
        main_lay.addWidget(hdr)

        body_lay = QHBoxLayout()
        body_lay.setSpacing(20)

        # Side list of the topics
        topic_list = QListWidget(dlg)
        topic_list.setFixedWidth(320)
        topic_list.setSpacing(6)
        topic_list.setIconSize(QSize(24, 24))
        topic_list.setWordWrap(True)

        selected_row = 0
        for idx, key in enumerate(HELP_TOPICS):
            info = cls.get_topic_info(key)
            item = QListWidgetItem(info["title"])
            item.setData(Qt.UserRole, key)
            item.setSizeHint(QSize(280, 56))
            ic = get_icon(info["icon"], size=24)
            if ic:
                item.setIcon(ic)
            topic_list.addItem(item)
            if key == initial_topic:
                selected_row = idx

        topic_list.setCurrentRow(selected_row)
        body_lay.addWidget(topic_list)

        # Display area of the HTML help text
        txt_display = QTextEdit(dlg)
        txt_display.setReadOnly(True)
        txt_display.document().setDocumentMargin(20)
        txt_display.document().setDefaultStyleSheet("p, li { line-height: 150%; } li { margin-bottom: 4px; } h3 { margin-top: 16px; margin-bottom: 6px; }")

        def update_content():
            cur_item = topic_list.currentItem()
            if cur_item:
                t_key = cur_item.data(Qt.UserRole)
                txt_display.setHtml(cls.get_topic_info(t_key)["content"])

        topic_list.currentRowChanged.connect(lambda _: update_content())
        update_content()

        body_lay.addWidget(txt_display, 1)
        main_lay.addLayout(body_lay, 1)

        btn_bar = QHBoxLayout()

        btn_sc = create_button(
            I18nManager.tr("help_view_shortcuts"),
            role="secondary",
            icon="eye",
            tooltip=I18nManager.tr("shortcuts_tooltip"),
            on_click=lambda: (dlg.accept(), ShortcutManager.show_shortcuts_dialog(parent_widget)),
        )
        btn_manual = create_button(
            I18nManager.tr("help_user_manual"),
            role="secondary",
            icon="book-open",
            tooltip=I18nManager.tr("help_user_manual_tooltip"),
            on_click=lambda: cls.open_user_manual(dlg),
        )
        btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)

        btn_bar.addWidget(btn_sc)
        btn_bar.addWidget(btn_manual)
        btn_bar.addStretch()
        btn_bar.addWidget(btn_close)
        main_lay.addLayout(btn_bar)

        dlg.exec()

    @classmethod
    def get_manual_path(cls, lang: str | None = None) -> Path | None:
        """
        Return the HTML user manual to open.

        Args:
            lang: Language code; the language of the interface when omitted.

        Returns:
            The manual of that language, else the English then the French one, else None.
        """
        from ui.utils.assets import get_base_dir

        manual_dir = get_base_dir() / "assets" / "manual"
        wanted = lang or I18nManager.get_current_language()
        for code in dict.fromkeys((wanted, *MANUAL_FALLBACK_LANGUAGES)):
            candidate = manual_dir / f"user_manual.{code}.html"
            if candidate.is_file():
                return candidate
        return None

    @classmethod
    def open_user_manual(cls, parent_widget) -> bool:
        """
        Open the user manual with the default application of the system (the web browser).

        Args:
            parent_widget: Parent of the error message.

        Returns:
            True when the manual was opened, False otherwise (the user is told why).
        """
        from ui.dialogs.messages import show_message
        from ui.utils.system import open_with_system

        path = cls.get_manual_path()
        if path is None:
            show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("help_manual_missing"), "error")
            return False
        if not open_with_system(path):
            show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("help_manual_open_failed"), "error")
            return False
        return True

    @classmethod
    def create_help_button(cls, parent_widget, topic_key: str = "guide_general", text: str | None = None, tooltip: str | None = None) -> QPushButton:
        """
        Create a compact help button wired to the given help topic.
        Without a given text or tooltip, the default translated labels are used.
        """
        from ui.managers.factory import create_button

        btn_text = text if text else I18nManager.tr("help_button_default")
        btn_tip = tooltip if tooltip else I18nManager.tr("help_button_tooltip")

        btn = create_button(btn_text, role="secondary", icon="eye", tooltip=btn_tip, on_click=lambda: cls.show_help_dialog(parent_widget, topic_key))
        btn.setStyleSheet("min-height: 26px; max-height: 28px; padding: 2px 10px; font-size: 11.5px;")
        return btn

    @classmethod
    def attach_tooltip(cls, widget, help_text: str):
        """Attach a text tooltip to a Qt widget."""
        if widget and hasattr(widget, "setToolTip"):
            widget.setToolTip(help_text)
