"""
NotificationManager — Centralisation des Messages, Toasts Volants et Dialogues de Confirmation
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.qt_compat import QT_AVAILABLE, QFrame, QHBoxLayout, QLabel, Qt, QTimer


class ToastNotification(QFrame):
    """
    Bannière flottante non-bloquante (Toast Notification)
    apparaissant temporairement en superposition sur la fenêtre.
    """
    def __init__(self, parent_widget, message: str, type_msg: str = "success", duration_ms: int = 3000):
        super().__init__(parent_widget)
        if hasattr(Qt, 'SubWindow') and hasattr(Qt, 'FramelessWindowHint'):
            self.setWindowFlags(Qt.SubWindow | Qt.FramelessWindowHint)
        if hasattr(Qt, 'WA_StyledBackground'):
            self.setAttribute(Qt.WA_StyledBackground, True)

        try:
            from ui.managers.icons import get_icon
            from ui.managers.theme import ThemeManager

            cur_theme = getattr(ThemeManager, "current_theme", "light")
            colors = ThemeManager.get_theme_colors(cur_theme)

            type_styles = {
                "success": (colors.get("primary", "#059669"), "check"),
                "warning": ("#d97706", "calendar"),
                "error": ("#dc2626", "cancel"),
                "info": ("#2563eb", "search")
            }
            accent_color, icon_key = type_styles.get(type_msg, type_styles["info"])

            bg_col = colors.get("card_bg", "#ffffff")
            text_col = colors.get("text", "#0f172a")

            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {bg_col} !important;
                    border: 2px solid {accent_color} !important;
                    border-radius: 8px;
                    padding: 8px 14px;
                }}
                QLabel {{
                    color: {text_col} !important;
                    font-size: 12.5px;
                    font-weight: bold;
                    background: transparent !important;
                }}
            """)

            lay = QHBoxLayout(self)
            lay.setContentsMargins(10, 8, 10, 8)
            lay.setSpacing(10)

            lbl_ic = QLabel()
            ic = get_icon(icon_key, color_hex=accent_color, size=20)
            if ic and hasattr(ic, 'pixmap'):
                pix = ic.pixmap(20, 20)
                if not pix.isNull():
                    lbl_ic.setPixmap(pix)
            lay.addWidget(lbl_ic)

            lbl_msg = QLabel(message)
            lbl_msg.setWordWrap(True)
            lay.addWidget(lbl_msg, 1)

            if parent_widget and hasattr(parent_widget, "rect"):
                p_rect = parent_widget.rect()
                w, h = 340, 56
                if hasattr(p_rect, 'width') and callable(p_rect.width):
                    self.setGeometry(p_rect.width() - w - 24, p_rect.height() - h - 24, w, h)

            self.show()
            self.raise_()

            if QT_AVAILABLE and hasattr(QTimer, "singleShot"):
                QTimer.singleShot(duration_ms, self.close)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans notification.py: {err}")

            except Exception:

                pass


class NotificationManager:
    """
    Façade centralisée pour toutes les notifications utilisateur,
    alertes, confirmations, toasters volants et sélecteurs.
    """

    @staticmethod
    def show_toast(parent, message: str, type_msg: str = "success", duration_ms: int = 3000):
        """Affiche une bannière volante temporaire et non-bloquante."""
        if QT_AVAILABLE and parent:
            try:
                ToastNotification(parent, message, type_msg=type_msg, duration_ms=duration_ms)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans notification.py: {err}")

                except Exception:

                    pass

    @staticmethod
    def show_info(parent, title: str, message: str):
        from ui.dialogs.messages import afficher_message_asbel
        afficher_message_asbel(parent, title, message, type_msg="info")

    @staticmethod
    def show_success(parent, title: str, message: str):
        from ui.dialogs.messages import afficher_message_asbel
        afficher_message_asbel(parent, title, message, type_msg="success")

    @staticmethod
    def show_warning(parent, title: str, message: str):
        from ui.dialogs.messages import afficher_message_asbel
        afficher_message_asbel(parent, title, message, type_msg="warning")

    @staticmethod
    def show_error(parent, title: str, message: str):
        from ui.dialogs.messages import afficher_message_asbel
        afficher_message_asbel(parent, title, message, type_msg="error")

    @staticmethod
    def ask_confirmation(parent, title: str, message: str) -> bool:
        from ui.dialogs.messages import demander_confirmation_asbel
        return demander_confirmation_asbel(parent, title, message)

    @staticmethod
    def ask_text(parent, title: str, message: str, default_value: str = "") -> tuple[str, bool]:
        from ui.dialogs.messages import demander_texte_asbel
        return demander_texte_asbel(parent, title, message, valeur_defaut=default_value)

    @staticmethod
    def ask_number(parent, title: str, message: str, min_val: int = 2000, max_val: int = 2100, val_defaut: int = 2026) -> tuple[int, bool]:
        from ui.dialogs.messages import demander_nombre_asbel
        return demander_nombre_asbel(parent, title, message, min_val=min_val, max_val=max_val, val_defaut=val_defaut)

    @staticmethod
    def select_file(parent, title: str, filter_str: str = "Tous (*.*)", mode: str = "open", default_name: str = "") -> str:
        from ui.dialogs.messages import demander_fichier_asbel
        return demander_fichier_asbel(parent, title, filtre=filter_str, mode=mode, default_name=default_name)
