"""
NotificationManager — Centralized messages and floating toasts
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib

from core.managers.session import SessionManager
from ui.qt_compat import QT_AVAILABLE, QFrame, QHBoxLayout, QLabel, Qt, QTimer


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in notification.py: {err}")


class ToastNotification(QFrame):
    """
    Non-blocking floating banner (toast) shown temporarily
    on top of the window.
    """

    def __init__(self, parent_widget, message: str, type_msg: str = "success", duration_ms: int = 3000):
        super().__init__(parent_widget)
        if hasattr(Qt, "SubWindow") and hasattr(Qt, "FramelessWindowHint"):
            self.setWindowFlags(Qt.SubWindow | Qt.FramelessWindowHint)
        if hasattr(Qt, "WA_StyledBackground"):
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
                "info": ("#2563eb", "search"),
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
            if ic and hasattr(ic, "pixmap"):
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
                if hasattr(p_rect, "width") and callable(p_rect.width):
                    self.setGeometry(p_rect.width() - w - 24, p_rect.height() - h - 24, w, h)

            self.show()
            self.raise_()

            if QT_AVAILABLE and hasattr(QTimer, "singleShot"):
                QTimer.singleShot(duration_ms, self.close)
        except Exception as err:
            _log_ignored(err)


class NotificationManager:
    """
    Single entry point for the notifications shown by the managers:
    message boxes and floating toasts. Confirmations, prompts and file pickers
    come from ``ui.dialogs.messages``.
    """

    @staticmethod
    def show_toast(parent, message: str, type_msg: str = "success", duration_ms: int = 3000):
        """Show a temporary, non-blocking floating banner."""
        if QT_AVAILABLE and parent:
            try:
                ToastNotification(parent, message, type_msg=type_msg, duration_ms=duration_ms)
            except Exception as err:
                _log_ignored(err)

    @staticmethod
    def show_info(parent, title: str, message: str):
        """Show an information message box."""
        from ui.dialogs.messages import show_message

        show_message(parent, title, message, type_msg="info")

    @staticmethod
    def show_warning(parent, title: str, message: str):
        """Show a warning message box."""
        from ui.dialogs.messages import show_message

        show_message(parent, title, message, type_msg="warning")

    @staticmethod
    def show_error(parent, title: str, message: str):
        """Show an error message box."""
        from ui.dialogs.messages import show_message

        show_message(parent, title, message, type_msg="error")
