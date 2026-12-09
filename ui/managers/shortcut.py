"""
ShortcutManager — Gestionnaire Centralisé des Raccourcis Clavier
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from typing import Callable, List, Dict, Any
from ui.qt_compat import QShortcut, QKeySequence, QT_AVAILABLE, Qt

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
        category: str = "Général"
    ) -> Any:
        """
        Enregistre un raccourci clavier sur un widget parent (ex. MainWindow).
        Retourne l'objet QShortcut sous-jacent.
        """
        shortcut_obj = None
        if QT_AVAILABLE and parent_widget:
            try:
                seq = QKeySequence(key_sequence)
                shortcut_obj = QShortcut(seq, parent_widget)
                if hasattr(shortcut_obj, 'activated') and hasattr(shortcut_obj.activated, 'connect'):
                    shortcut_obj.activated.connect(callback)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans shortcut.py: {err}")

                except Exception:

                    pass

        entry = {
            "key": key_sequence,
            "description": description,
            "category": category,
            "callback": callback,
            "shortcut_obj": shortcut_obj
        }
        cls._registry.append(entry)
        return shortcut_obj

    @classmethod
    def get_registered_shortcuts(cls) -> List[Dict[str, Any]]:
        """Retourne la liste structurée de tous les raccourcis actuellement enregistrés."""
        return list(cls._registry)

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
            created.append(cls.register_shortcut(
                main_window, "Ctrl+Shift+N", main_window.creer_nouvel_exercice,
                "Créer un nouvel exercice comptable (.asbel)", "Exercice Comptable"
            ))

        if hasattr(main_window, 'ouvrir_exercice'):
            created.append(cls.register_shortcut(
                main_window, "Ctrl+O", main_window.ouvrir_exercice,
                "Ouvrir un conteneur d'exercice (.asbel)", "Exercice Comptable"
            ))

        if hasattr(main_window, 'enregistrer_exercice'):
            created.append(cls.register_shortcut(
                main_window, "Ctrl+S", main_window.enregistrer_exercice,
                "Enregistrer l'exercice comptable sous (.asbel)", "Exercice Comptable"
            ))

        # 2. Navigation entre les modules (Ctrl+1 à Ctrl+0)
        def make_switch_fn(idx):
            return lambda: main_window.switch_view(idx) if hasattr(main_window, 'switch_view') else None

        module_names = [
            "Tableau de Bord", "Livre-Journal", "Campagnes", "Comptoir",
            "Membres et Cotisations", "Fiscalité et Satellites", "Gouvernance et AG",
            "Documents et Archives", "Générateur Rapports", "Paramètres et Thème"
        ]

        for i in range(min(10, len(module_names))):
            key_num = str((i + 1) % 10)
            created.append(cls.register_shortcut(
                main_window, f"Ctrl+{key_num}", make_switch_fn(i),
                f"Basculer vers le module '{module_names[i]}'", "Navigation Modules"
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

        created.append(cls.register_shortcut(
            main_window, "Ctrl+N", on_action_new,
            "Créer/Encoder un nouvel élément dans la vue active", "Actions Rapides"
        ))

        def on_action_search():
            cur_widget = main_window.stacked_widget.currentWidget() if hasattr(main_window, 'stacked_widget') else None
            if cur_widget and hasattr(cur_widget, '_rechercher_filtres_action'):
                cur_widget._rechercher_filtres_action()
            elif hasattr(main_window, 'switch_view'):
                main_window.switch_view(1) # Bascule sur le Livre-Journal

        created.append(cls.register_shortcut(
            main_window, "Ctrl+F", on_action_search,
            "Rechercher et filtrer dans la vue active / Livre-Journal", "Actions Rapides"
        ))

        # 4. Aide contextuelle et liste des raccourcis
        created.append(cls.register_shortcut(
            main_window, "F1", lambda: cls.show_shortcuts_dialog(main_window),
            "Afficher la liste des raccourcis clavier et l'aide", "Aide"
        ))
        created.append(cls.register_shortcut(
            main_window, "Ctrl+H", lambda: cls.show_shortcuts_dialog(main_window),
            "Afficher la liste des raccourcis clavier", "Aide"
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
        from ui.qt_compat import QVBoxLayout, QLabel, QWidget, QScrollArea

        dlg = DialogManager.create_dialog(parent_widget, "Raccourcis Clavier d'ASB€L", min_width=640, min_height=480)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>⌨️ Raccourcis Clavier Officiels d'ASB€L</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        sub = QLabel("<i>Naviguez encore plus rapidement au clavier dans l'ensemble des modules d'ASB€L.</i>")
        sub.setObjectName("subText")
        sub.setWordWrap(True)
        lay.addWidget(sub)

        # Tableau des raccourcis
        headers = ["Combinaisons de touches", "Action / Fonctionnalité", "Catégorie"]
        tbl_shortcuts = TableManager.create_table(headers=headers, parent=dlg)

        shortcuts = cls.get_registered_shortcuts()
        rows = []
        if shortcuts:
            for item in shortcuts:
                k_item = TableManager.format_cell_item(item.get("key", "—"), align="center")
                d_item = TableManager.format_cell_item(item.get("description", "—"))
                c_item = TableManager.format_cell_item(item.get("category", "Général"), align="center")
                rows.append([k_item, d_item, c_item])
            TableManager.populate_table(tbl_shortcuts, rows)
        else:
            TableManager.populate_table(tbl_shortcuts, [], empty_message="Aucun raccourci enregistré actuellement.")

        w = TableManager.get_widget(tbl_shortcuts, parent=dlg)
        if w:
            lay.addWidget(w, 1)

        btn_close = create_button("Fermer", role="cancel", icon="close", on_click=dlg.accept)
        lay.addWidget(btn_close, 0, Qt.AlignCenter)

        dlg.exec()
