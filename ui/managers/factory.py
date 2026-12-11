"""
UIFactory — Fabrique Centralisée de Composants Visuels (Boutons, Cartes, Saisies)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.managers.icons import get_hd_action_icon, get_icon
from ui.managers.theme import ThemeManager
from ui.qt_compat import QFrame, QLabel, QPushButton


class UIFactory:
    @staticmethod
    def create_button(text: str, role: str = "secondary", icon: str | None = None, tooltip: str | None = None, on_click=None) -> QPushButton:
        """
        Fabrique un QPushButton standardisé avec son style QSS, son icône Lucide vectorielle et son infobulle.

        Roles acceptés:
        - 'primary'   : Bouton d'action principale / validation (#primaryBtn - Vert émeraude)
        - 'secondary' : Bouton d'action secondaire / navigation (#secondaryBtn - Fond neutre)
        - 'danger'    : Bouton d'action destructrice (#dangerBtn - Rouge vif)
        - 'cancel'    : Bouton d'annulation / fermeture (#cancelBtn - Ardoise neutre)
        """
        btn = QPushButton(text)

        role_map = {"primary": "primaryBtn", "secondary": "secondaryBtn", "danger": "dangerBtn", "cancel": "cancelBtn"}
        obj_name = role_map.get(role, role)
        btn.setObjectName(obj_name)

        if icon:
            if role in ("primary", "danger"):
                ic = get_icon(icon, color_hex="#ffffff") or get_hd_action_icon(icon)
            else:
                # The icon must stand out from the real background of the button, whatever the theme
                background = ThemeManager.get_button_background(role)
                ic = get_icon(icon, background_hex=background) or get_hd_action_icon(icon)

            if ic:
                btn.setIcon(ic)

        if tooltip:
            btn.setToolTip(tooltip)

        if on_click and callable(on_click):
            btn.clicked.connect(on_click)

        return btn

    @staticmethod
    def create_card_frame(class_name: str = "card-frame") -> QFrame:
        frame = QFrame()
        frame.setProperty("class", class_name)
        return frame

    @staticmethod
    def create_title_label(text: str, object_name: str = "viewTitle") -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName(object_name)
        return lbl

    @staticmethod
    def create_subtext_label(text: str, object_name: str = "subText") -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName(object_name)
        lbl.setWordWrap(True)
        return lbl


def create_button(text: str, role: str = "secondary", icon: str | None = None, tooltip: str | None = None, on_click=None) -> QPushButton:
    return UIFactory.create_button(text, role=role, icon=icon, tooltip=tooltip, on_click=on_click)
