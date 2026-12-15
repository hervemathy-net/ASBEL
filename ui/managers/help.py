"""
HelpManager — Gestionnaire Centralisé de l'Aide Contextuelle, des Guides Réglementaires et des Raccourcis Clavier
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

Les titres et contenus des fiches proviennent de I18nManager (clés help_title_* et help_content_*),
sans aucun émoji texte (voir CONVENTIONS.md).
"""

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

# Sujets d'aide (ordre d'affichage) et icône Lucide associée.
# Les textes se trouvent dans I18nManager : help_title_<sujet> et help_content_<sujet>.
HELP_TOPICS = {
    "guide_general": {"icon": "book-open"},
    "tableau_bord": {"icon": "layout-dashboard"},
    "journal": {"icon": "file-text"},
    "membres": {"icon": "users"},
    "campagnes": {"icon": "shopping-cart"},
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


class HelpManager:
    """
    Gestionnaire centralisé pour afficher les aides contextuelles,
    les fiches réglementaires belges et les raccourcis clavier.
    """

    @classmethod
    def get_topic_info(cls, topic_key: str) -> dict:
        """Retourne les informations traduites d'un sujet : clé, icône, titre et contenu HTML."""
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
        Affiche une fenêtre modale récapitulative et interactive de tous les guides
        d'aide d'ASB€L avec navigation par sujets.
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

        # Liste latérale des sujets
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

        # Zone d'affichage du texte d'aide HTML
        txt_display = QTextEdit(dlg)
        txt_display.setReadOnly(True)
        txt_display.document().setDocumentMargin(20)
        txt_display.document().setDefaultStyleSheet(
            "p, li { line-height: 150%; } li { margin-bottom: 4px; } h3 { margin-top: 16px; margin-bottom: 6px; }"
        )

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
        btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)

        btn_bar.addWidget(btn_sc)
        btn_bar.addStretch()
        btn_bar.addWidget(btn_close)
        main_lay.addLayout(btn_bar)

        dlg.exec()

    @classmethod
    def create_help_button(cls, parent_widget, topic_key: str = "guide_general", text: str | None = None, tooltip: str | None = None) -> QPushButton:
        """
        Crée un bouton d'aide compact connecté directement au sujet d'aide spécifié.
        Sans texte ni info-bulle fournis, les libellés traduits par défaut sont utilisés.
        """
        from ui.managers.factory import create_button

        btn_text = text if text else I18nManager.tr("help_button_default")
        btn_tip = tooltip if tooltip else I18nManager.tr("help_button_tooltip")

        btn = create_button(btn_text, role="secondary", icon="eye", tooltip=btn_tip, on_click=lambda: cls.show_help_dialog(parent_widget, topic_key))
        btn.setStyleSheet("min-height: 26px; max-height: 28px; padding: 2px 10px; font-size: 11.5px;")
        return btn

    @classmethod
    def attach_tooltip(cls, widget, help_text: str):
        """Attache une bulle d'aide textuelle à un composant Qt."""
        if widget and hasattr(widget, "setToolTip"):
            widget.setToolTip(help_text)
