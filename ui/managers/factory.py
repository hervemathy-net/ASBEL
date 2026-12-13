"""
UIFactory — Fabrique Centralisée de Composants Visuels (Boutons, Cartes, Saisies)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.managers.icons import BUTTON_ROLES, adjust_icon, get_hd_action_icon
from ui.qt_compat import QFrame, QLabel, QPushButton

# Role -> object name targeted by the QSS of the theme (inverse of BUTTON_ROLES)
BUTTON_NAMES = {role: name for name, role in BUTTON_ROLES.items() if name}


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

        btn.setObjectName(BUTTON_NAMES.get(role, role))

        if icon:
            ic = get_hd_action_icon(icon)
            if ic:
                btn.setIcon(ic)
                # The icon must stand out from the real background of the role, whatever the theme
                adjust_icon(btn)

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


def set_button_role(button: QPushButton, role: str) -> None:
    """
    Change the role (primary, secondary, danger, cancel) of an existing button.

    Qt does not restyle a widget when its object name changes: the style is reapplied here,
    then the icon is adapted to the new background.
    """
    button.setObjectName(BUTTON_NAMES.get(role, role))
    style = button.style()
    style.unpolish(button)
    style.polish(button)
    button.update()
    adjust_icon(button)
