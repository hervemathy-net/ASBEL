"""
ShortcutManager — Gestionnaire Centralisé des Raccourcis Clavier
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from typing import Callable, List, Dict, Any, Optional
from core.managers.i18n import I18nManager
from ui.qt_compat import QShortcut, QKeySequence, QT_AVAILABLE, Qt


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    try:
        from core.storage.session import SessionManager
        SessionManager.get_logger().debug(f"Incident ignoré dans shortcut.py: {err}")
    except Exception:
        pass


def _translate(key: Optional[str], params: Optional[Dict[str, Any]], fallback: str) -> str:
    """Traduit une clé i18n (avec paramètres optionnels) ; repli sur le texte d'origine."""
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
    Gestionnaire centralisé pour enregistrer, répertorier et exécuter
    les raccourcis clavier globaux et contextuels de l'application ASB€L.
    """
    _registry: List[Dict[str, Any]] = []

    @classmethod
    def clear_registry(cls):
        """Réinitialise la liste des raccourcis enregistrés (utile pour les rechargements/tests)."""
        cls._registry.clear()

    @classmethod
    def register_shortcut(
        cls,
        parent_widget,
        key_sequence: str,
        callback: Callable,
        description: str = "",
        category: str = "Général",
        description_key: Optional[str] = None,
        category_key: Optional[str] = None,
        description_params: Optional[Dict[str, Any]] = None
    ) -> Any:
        """
        Enregistre un raccourci clavier sur un widget parent (ex. MainWindow).
        Retourne l'objet QShortcut sous-jacent.

        description_key / category_key : clés I18nManager permettant de retraduire
        la description et la catégorie à l'affichage (changement de langue à chaud).
        """
        shortcut_obj = None
        if QT_AVAILABLE and parent_widget:
            try:
                seq = QKeySequence(key_sequence)
                shortcut_obj = QShortcut(seq, parent_widget)
                if hasattr(shortcut_obj, 'activated') and hasattr(shortcut_obj.activated, 'connect'):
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
            "shortcut_obj": shortcut_obj
        }
        cls._registry.append(entry)
        return shortcut_obj

    @classmethod
    def get_registered_shortcuts(cls) -> List[Dict[str, Any]]:
        """
        Retourne la liste structurée de tous les raccourcis actuellement enregistrés,
        avec description et catégorie traduites dans la langue active.
        """
        result = []
        for entry in cls._registry:
            item = dict(entry)
            item["description"] = _translate(
                entry.get("description_key"), entry.get("description_params"), entry.get("description", "")
            )
            item["category"] = _translate(
                entry.get("category_key"), None, entry.get("category", "Général")
            )
            result.append(item)
        return result

    @classmethod
    def _register_i18n(cls, parent_widget, key_sequence: str, callback: Callable,
                       description_key: str, category_key: str,
                       description_params: Optional[Dict[str, Any]] = None) -> Any:
        """Enregistre un raccourci dont la description et la catégorie sont traduites."""
        return cls.register_shortcut(
            parent_widget, key_sequence, callback,
            description=_translate(description_key, description_params, ""),
            category=_translate(category_key, None, "Général"),
            description_key=description_key,
            category_key=category_key,
            description_params=description_params
        )

    @classmethod
    def setup_window_shortcuts(cls, main_window) -> List[Any]:
        """
        Configure l'ensemble des raccourcis clavier standards de la fenêtre principale ASB€L.
        """
        cls.clear_registry()
        created = []

        if not main_window:
            return created

        # 1. Gestion de l'exercice comptable
        if hasattr(main_window, 'creer_nouvel_exercice'):
            created.append(cls._register_i18n(
                main_window, "Ctrl+Shift+N", main_window.creer_nouvel_exercice,
                "sc_desc_new_exercise", "sc_cat_exercise"
            ))

        if hasattr(main_window, 'ouvrir_exercice'):
            created.append(cls._register_i18n(
                main_window, "Ctrl+O", main_window.ouvrir_exercice,
                "sc_desc_open_exercise", "sc_cat_exercise"
            ))

        if hasattr(main_window, 'enregistrer_exercice'):
            created.append(cls._register_i18n(
                main_window, "Ctrl+S", main_window.enregistrer_exercice,
                "sc_desc_save_exercise", "sc_cat_exercise"
            ))

        # 2. Navigation entre les modules (Ctrl+1 à Ctrl+0)
        def make_switch_fn(idx):
            return lambda: main_window.switch_view(idx) if hasattr(main_window, 'switch_view') else None

        module_name_keys = [
            "nav_dashboard", "nav_journal", "nav_campaigns", "nav_counter",
            "nav_members", "nav_satellites", "nav_governance",
            "nav_documents", "nav_reports", "nav_settings"
        ]

        for i in range(min(10, len(module_name_keys))):
            key_num = str((i + 1) % 10)
            created.append(cls._register_i18n(
                main_window, f"Ctrl+{key_num}", make_switch_fn(i),
                "sc_desc_switch_module", "sc_cat_navigation",
                description_params={"module": I18nManager.tr(module_name_keys[i])}
            ))

        # 3. Actions rapides contextuelles
        def on_action_new():
            cur_widget = main_window.stacked_widget.currentWidget() if hasattr(main_window, 'stacked_widget') else None
            if cur_widget and hasattr(cur_widget, '_saisie_manuelle_action'):
                cur_widget._saisie_manuelle_action()
            elif cur_widget and hasattr(cur_widget, '_editer_membre_dialog'):
                cur_widget._editer_membre_dialog()
            elif cur_widget and hasattr(cur_widget, '_lancer_campagne_csv'):
                cur_widget._lancer_campagne_csv()
            elif cur_widget and hasattr(cur_widget, '_ouvrir_comptoir'):
                cur_widget._ouvrir_comptoir()

        created.append(cls._register_i18n(
            main_window, "Ctrl+N", on_action_new,
            "sc_desc_new_item", "sc_cat_quick"
        ))

        def on_action_search():
            cur_widget = main_window.stacked_widget.currentWidget() if hasattr(main_window, 'stacked_widget') else None
            if cur_widget and hasattr(cur_widget, '_rechercher_filtres_action'):
                cur_widget._rechercher_filtres_action()
            elif hasattr(main_window, 'switch_view'):
                main_window.switch_view(1) # Bascule sur le Livre-Journal

        created.append(cls._register_i18n(
            main_window, "Ctrl+F", on_action_search,
            "sc_desc_search", "sc_cat_quick"
        ))

        # 4. Aide contextuelle : F1 et Ctrl+H ouvrent le guide d'aide,
        #    qui propose lui-même un bouton vers la liste des raccourcis.
        def open_help():
            from ui.managers.help import HelpManager
            HelpManager.show_help_dialog(main_window)

        created.append(cls._register_i18n(
            main_window, "F1", open_help,
            "sc_desc_help_guide", "sc_cat_help"
        ))
        created.append(cls._register_i18n(
            main_window, "Ctrl+H", open_help,
            "sc_desc_help_guide", "sc_cat_help"
        ))

        return created

    @classmethod
    def show_shortcuts_dialog(cls, parent_widget):
        """
        Affiche une fenêtre modale récapitulant tous les raccourcis clavier actifs.
        """
        from ui.managers.dialog import DialogManager
        from ui.managers.table import TableManager
        from ui.managers.factory import create_button
        from ui.qt_compat import QVBoxLayout, QLabel

        dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("sc_dialog_title"), min_width=640, min_height=480)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel(f"<b>{I18nManager.tr('sc_header')}</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        sub = QLabel(f"<i>{I18nManager.tr('sc_subtitle')}</i>")
        sub.setObjectName("subText")
        sub.setWordWrap(True)
        lay.addWidget(sub)

        # Tableau des raccourcis
        headers = [
            I18nManager.tr("sc_col_keys"),
            I18nManager.tr("sc_col_action"),
            I18nManager.tr("sc_col_category")
        ]
        tbl_shortcuts = TableManager.create_table(headers=headers, parent=dlg)

        shortcuts = cls.get_registered_shortcuts()
        rows = []
        if shortcuts:
            for item in shortcuts:
                k_item = TableManager.format_cell_item(item.get("key", "—"), align="center")
                d_item = TableManager.format_cell_item(item.get("description", "—"))
                c_item = TableManager.format_cell_item(item.get("category", I18nManager.tr("sc_cat_general")), align="center")
                rows.append([k_item, d_item, c_item])
            TableManager.populate_table(tbl_shortcuts, rows)
        else:
            TableManager.populate_table(tbl_shortcuts, [], empty_message=I18nManager.tr("sc_empty"))

        w = TableManager.get_widget(tbl_shortcuts, parent=dlg)
        if w:
            lay.addWidget(w, 1)

        btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
        lay.addWidget(btn_close, 0, Qt.AlignCenter)

        dlg.exec()
