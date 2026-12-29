"""
DialogManager — Centralized manager of the modal windows and of the file picker
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import getpass
import os
import sys

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from ui.managers.factory import create_button, set_button_role
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QT_AVAILABLE,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSize,
    QSizeGrip,
    QStandardPaths,
    Qt,
    QTimer,
    QToolButton,
    QUrl,
    QVBoxLayout,
    QWidget,
)

# Width in pixels given to the side bar of the file picker
SIDEBAR_WIDTH = 190

# Share of the available screen a dialog may take, so that its title bar and buttons stay reachable
SCREEN_WIDTH_SHARE = 0.95
SCREEN_HEIGHT_SHARE = 0.85

# Largest size Qt accepts for a widget (no limit)
NO_SIZE_LIMIT = 16777215


class _FitScrollArea(QScrollArea):
    """Scroll area asking for the size of its content, without ever exceeding a maximum size."""

    def __init__(self, max_size: QSize, parent=None):
        super().__init__(parent)
        self._max_size = max_size

    def _limit(self, size: QSize) -> QSize:
        """Return the size bounded by the maximum size."""
        return QSize(min(size.width(), self._max_size.width()), min(size.height(), self._max_size.height()))

    def sizeHint(self):
        widget = self.widget()
        if widget is None:
            return super().sizeHint()
        return self._limit(widget.sizeHint())

    def minimumSizeHint(self):
        widget = self.widget()
        if widget is None:
            return super().minimumSizeHint()
        return self._limit(widget.minimumSizeHint())


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in dialog.py: {err}")


def _get_mount_points() -> list[str]:
    """
    Return the usual mount points and active mounted drives for the current platform.

    Windows is not concerned: its drives are already listed by the file picker under "Computer".
    """
    if sys.platform == "darwin":
        volumes = ["/Volumes"]
        with contextlib.suppress(Exception):
            volumes.extend(os.path.join("/Volumes", name) for name in os.listdir("/Volumes"))
        return volumes

    if sys.platform.startswith("linux"):
        candidates = ["/media", "/mnt", "/run/media"]
        user = ""
        with contextlib.suppress(Exception):
            user = getpass.getuser()
        if user:
            candidates.extend([f"/run/media/{user}", f"/media/{user}"])

        discovered = list(candidates)
        # Scan subdirectories where individual removable drives are mounted (e.g. /run/media/$USER/<drive>)
        for base in ("/run/media", "/media", "/mnt"):
            if not os.path.isdir(base):
                continue
            with contextlib.suppress(Exception):
                for entry in os.listdir(base):
                    path = os.path.join(base, entry)
                    if os.path.isdir(path):
                        discovered.append(path)
                        # Also check one level deeper for user-namespaced automounts (/run/media/username/*)
                        with contextlib.suppress(Exception):
                            for sub in os.listdir(path):
                                sub_path = os.path.join(path, sub)
                                if os.path.isdir(sub_path):
                                    discovered.append(sub_path)
        return discovered
    return []


def _get_sidebar_folders() -> list[str]:
    """
    Return the existing folders to offer in the side bar of the file picker.

    The real home folder comes from the user database, because ``HOME`` may be redefined (containers).
    The standard folders (documents, desktop, downloads) and the usual mount points are added when they exist.
    """
    candidates = []
    if os.name == "posix":
        with contextlib.suppress(Exception):
            import pwd

            candidates.append(pwd.getpwuid(os.getuid()).pw_dir)
    candidates.append(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.HomeLocation))
    for location in (
        QStandardPaths.StandardLocation.DocumentsLocation,
        QStandardPaths.StandardLocation.DesktopLocation,
        QStandardPaths.StandardLocation.DownloadLocation,
    ):
        candidates.append(QStandardPaths.writableLocation(location))

    # Documents, desktop and downloads of the real home folder, when HOME points elsewhere
    real_home = candidates[0] if candidates and candidates[0] else ""
    if real_home:
        for name in ("Documents", "Desktop", "Downloads"):
            candidates.append(os.path.join(real_home, name))

    candidates.extend(_get_mount_points())

    folders = []
    seen = set()
    for path in candidates:
        if not path or not os.path.isdir(path):
            continue
        real = os.path.realpath(path)
        if real not in seen:
            seen.add(real)
            folders.append(path)
    return folders


class DialogManager:
    """
    Centralized manager to create, theme and configure
    all the modal windows and dialogs of the application.
    """

    @staticmethod
    def _get_valid_parent(parent):
        """Return the widget to use as the parent of a dialog (the parent itself or its window), or None."""
        if not QT_AVAILABLE or parent is None:
            return None
        try:
            from ui.qt_compat import QWidget

            if isinstance(parent, QWidget):
                return parent
            if hasattr(parent, "window") and callable(parent.window):
                win = parent.window()
                if isinstance(win, QWidget):
                    return win
        except Exception as err:
            _log_ignored(err)
        return None

    @classmethod
    def create_dialog(cls, parent, title: str, min_width: int = 400, min_height: int | None = None) -> QDialog:
        """
        Create a themed dialog titled "ASB€L — <title>", with the application icon.

        Args:
            parent: Parent widget (or any object exposing ``window()``).
            title: Title of the dialog.
            min_width: Minimum width in pixels.
            min_height: Minimum height in pixels (no constraint when None).
        """
        parent_widget = cls._get_valid_parent(parent)
        dlg = QDialog(parent_widget)
        dlg.setWindowTitle(f"ASB€L — {title}")
        dlg.setMinimumWidth(min_width)
        if min_height:
            dlg.setMinimumHeight(min_height)

        if hasattr(Qt, "WA_StyledBackground"):
            dlg.setAttribute(Qt.WA_StyledBackground, True)

        # Free the dialog once closed: as a child of its parent it would otherwise pile up in memory.
        # deleteLater is deferred, so the caller can still read the fields right after exec().
        dlg.finished.connect(dlg.deleteLater)

        try:
            from ui.utils.assets import apply_window_icon

            apply_window_icon(dlg)
        except Exception as err:
            _log_ignored(err)

        cur_theme = getattr(ThemeManager, "current_theme", "light")
        colors = ThemeManager.get_theme_colors(cur_theme)

        dlg.setStyleSheet(f"""
            QDialog {{
                background-color: {colors["dialog_bg"]} !important;
                color: {colors["text"]} !important;
            }}
            QDialog QLabel {{
                background-color: transparent !important;
                color: {colors["text"]} !important;
            }}
            QDialog QGroupBox {{
                background-color: {colors["card_bg"]} !important;
                color: {colors["text"]} !important;
                border: 1.5px solid {colors["border"]} !important;
            }}
            QDialog QComboBox {{
                background-color: {colors["card_bg"]} !important;
                color: {colors["text"]} !important;
                border: 1.5px solid {colors["border"]} !important;
            }}
            QDialog QComboBox QAbstractItemView {{
                background-color: {colors["card_bg"]} !important;
                color: {colors["text"]} !important;
                border: 1.5px solid {colors["border"]} !important;
                selection-background-color: {colors["accent"]} !important;
                selection-color: #ffffff !important;
            }}
            QDialog QComboBox QAbstractItemView::item {{
                background-color: {colors["card_bg"]} !important;
                color: {colors["text"]} !important;
            }}
        """)

        return dlg

    @staticmethod
    def _get_screen_limit(dlg: QDialog) -> QSize:
        """Return the largest content size a dialog may ask for: a share of the available screen."""
        with contextlib.suppress(Exception):
            screen = dlg.screen()
            if screen is not None:
                area = screen.availableGeometry()
                return QSize(int(area.width() * SCREEN_WIDTH_SHARE), int(area.height() * SCREEN_HEIGHT_SHARE))
        return QSize(NO_SIZE_LIMIT, NO_SIZE_LIMIT)

    @classmethod
    def setup_scroll(cls, dlg: QDialog) -> QVBoxLayout:
        """
        Install a scrollable content area filling the dialog.

        The area never asks for more than the available screen: on a small screen the content
        scrolls, on a large one the dialog keeps the size of its content. A fixed footer (buttons)
        can be added below the area with ``dlg.layout().addLayout(...)``.

        Returns:
            The vertical layout of the scrollable content.
        """
        outer = QVBoxLayout(dlg)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = _FitScrollArea(cls._get_screen_limit(dlg))
        scroll.setObjectName("dialogScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea#dialogScroll { background: transparent; border: none; } QWidget#dialogBody { background: transparent; }")
        scroll.viewport().setAutoFillBackground(False)

        body = QWidget()
        body.setObjectName("dialogBody")
        lay = QVBoxLayout(body)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        return lay

    @classmethod
    def setup_header(cls, dlg: QDialog, title: str, icon_key: str | None = None, subtext: str | None = None) -> QVBoxLayout:
        """
        Install the main layout of a dialog with its header (optional icon, title, optional subtext).

        Returns:
            The main vertical layout, ready to receive the content of the dialog.
        """
        lay = cls.setup_scroll(dlg)

        hdr_lay = QHBoxLayout()
        hdr_lay.setContentsMargins(0, 0, 0, 0)
        hdr_lay.setSpacing(8)

        if icon_key:
            from ui.managers.icons import get_icon

            dialog_bg = ThemeManager.get_theme_colors()["dialog_bg"]
            ic = get_icon(icon_key, color_hex="#059669", size=22, background_hex=dialog_bg)
            if ic and hasattr(ic, "pixmap"):
                pix = ic.pixmap(22, 22)
                if not pix.isNull():
                    lbl_ic = QLabel()
                    lbl_ic.setPixmap(pix)
                    lbl_ic.setStyleSheet("background: transparent;")
                    hdr_lay.addWidget(lbl_ic)

        lbl_title = QLabel(f"<b>{title}</b>")
        lbl_title.setObjectName("viewTitle")
        hdr_lay.addWidget(lbl_title, 1)
        lay.addLayout(hdr_lay)

        if subtext:
            lbl_sub = QLabel(subtext)
            lbl_sub.setObjectName("subText")
            lbl_sub.setWordWrap(True)
            lay.addWidget(lbl_sub)

        return lay

    @classmethod
    def create_button_box(
        cls,
        dlg: QDialog,
        on_accept=None,
        on_reject=None,
        accept_text: str = "Valider",
        cancel_text: str = "Annuler",
        accept_icon: str = "check",
        cancel_icon: str = "close",
    ) -> QHBoxLayout:
        """
        Build the row of buttons (validate / cancel) of a dialog.

        The callbacks default to ``dlg.accept`` and ``dlg.reject``.
        """
        b_lay = QHBoxLayout()
        b_lay.setSpacing(10)

        btn_accept = create_button(accept_text, role="primary", icon=accept_icon, on_click=on_accept or dlg.accept)
        btn_cancel = create_button(cancel_text, role="cancel", icon=cancel_icon, on_click=on_reject or dlg.reject)

        b_lay.addWidget(btn_accept, 2)
        b_lay.addWidget(btn_cancel, 1)
        return b_lay

    @staticmethod
    def _keep_accept_label(dlg: QFileDialog, text: str):
        """
        Keep the text of the accept button when the selection changes.

        A non-native ``QFileDialog`` rewrites it with its own label ("Open") on each selection change.
        """

        def apply_label():
            # The dialog may already be closed when the timer fires
            with contextlib.suppress(RuntimeError):
                for box in dlg.findChildren(QDialogButtonBox):
                    for btn in box.buttons():
                        if box.buttonRole(btn) == QDialogButtonBox.ButtonRole.AcceptRole and btn.text() != text:
                            btn.setText(text)

        def schedule(*_args):
            # Qt rewrites the text after the signal: reapply it once its own update is done
            QTimer.singleShot(0, apply_label)

        for signal in (dlg.currentChanged, dlg.directoryEntered, dlg.filterSelected):
            signal.connect(schedule)

    @staticmethod
    def _setup_sidebar(dlg: QFileDialog):
        """
        Fill the side bar of a non-native ``QFileDialog`` with the usual folders and widen it.

        The existing shortcuts are kept; the home, documents, desktop and downloads folders are added
        when they exist.
        """
        try:
            urls = list(dlg.sidebarUrls())
            known = {os.path.realpath(url.toLocalFile()) for url in urls if url.toLocalFile()}
            for path in _get_sidebar_folders():
                real = os.path.realpath(path)
                if real not in known:
                    urls.append(QUrl.fromLocalFile(path))
                    known.add(real)
            dlg.setSidebarUrls(urls)
        except Exception as err:
            _log_ignored(err)

        try:
            sidebar = dlg.findChild(QWidget, "sidebar")
            if sidebar is not None:
                sidebar.setMinimumWidth(SIDEBAR_WIDTH)
            splitter = dlg.findChild(QWidget, "splitter")
            if splitter is not None and hasattr(splitter, "setSizes"):
                splitter.setSizes([SIDEBAR_WIDTH, max(dlg.width() - SIDEBAR_WIDTH, 400)])
        except Exception as err:
            _log_ignored(err)

    @classmethod
    def configure_file_dialog(cls, dlg: QFileDialog):
        """Translate (language of the application) and theme a non-native ``QFileDialog`` (labels, icons, navigation buttons)."""
        if not QT_AVAILABLE:
            return

        accept_label = I18nManager.tr("validate")
        cancel_label = I18nManager.tr("cancel")

        if hasattr(QFileDialog, "DialogLabel"):
            try:
                if hasattr(QFileDialog.DialogLabel, "Accept"):
                    dlg.setLabelText(QFileDialog.DialogLabel.Accept, accept_label)
                if hasattr(QFileDialog.DialogLabel, "Reject"):
                    dlg.setLabelText(QFileDialog.DialogLabel.Reject, cancel_label)
                if hasattr(QFileDialog.DialogLabel, "LookIn"):
                    dlg.setLabelText(QFileDialog.DialogLabel.LookIn, I18nManager.tr("file_dialog_folder"))
                if hasattr(QFileDialog.DialogLabel, "FileName"):
                    dlg.setLabelText(QFileDialog.DialogLabel.FileName, I18nManager.tr("file_dialog_name"))
                if hasattr(QFileDialog.DialogLabel, "FileType"):
                    dlg.setLabelText(QFileDialog.DialogLabel.FileType, I18nManager.tr("file_dialog_type"))
            except Exception as err:
                _log_ignored(err)

        try:
            from ui.utils.assets import get_asbel_file_icon_provider

            provider = get_asbel_file_icon_provider()
            if provider:
                dlg.setIconProvider(provider)
        except Exception as err:
            _log_ignored(err)

        try:
            for grip in dlg.findChildren(QSizeGrip):
                grip.setStyleSheet("background: transparent; image: none; max-width: 0px; max-height: 0px;")
                try:
                    grip.setVisible(False)
                except Exception as err:
                    _log_ignored(err)
            for box in dlg.findChildren(QDialogButtonBox):
                box.setStyleSheet("QDialogButtonBox { margin-right: 14px; margin-bottom: 4px; }")
        except Exception as err:
            _log_ignored(err)

        cls._setup_sidebar(dlg)

        from ui.managers.icons import get_icon

        cur_theme = getattr(ThemeManager, "current_theme", "light")
        is_dark = cur_theme in ["dark", "contrast"]
        nav_icon_color = "#f8fafc" if is_dark else "#334155"

        tool_buttons = dlg.findChildren(QToolButton)
        for btn in tool_buttons:
            obj_name = str(btn.objectName() or "").lower()
            tooltip_cur = str(btn.toolTip() or "").lower()
            text_cur = str(btn.text() or "").lower()

            btn.setAutoRaise(False)
            btn.setCheckable(False)
            btn.setIconSize(QSize(20, 20))

            if "back" in obj_name or "back" in tooltip_cur or "back" in text_cur:
                btn.setToolTip(I18nManager.tr("file_dialog_back"))
                ic = get_icon("nav_back", color_hex=nav_icon_color, size=20)
                if ic:
                    btn.setIcon(ic)
                btn.setText("")
            elif "forward" in obj_name or "forward" in tooltip_cur or "forward" in text_cur:
                btn.setToolTip(I18nManager.tr("file_dialog_forward"))
                ic = get_icon("nav_forward", color_hex=nav_icon_color, size=20)
                if ic:
                    btn.setIcon(ic)
                btn.setText("")
            elif "parent" in obj_name or "up" in obj_name or "toparent" in obj_name or "parent" in tooltip_cur or "up" in tooltip_cur:
                btn.setToolTip(I18nManager.tr("file_dialog_up"))
                ic = get_icon("nav_up", color_hex=nav_icon_color, size=20)
                if ic:
                    btn.setIcon(ic)
                btn.setText("")
            elif "new" in obj_name or "create" in obj_name or "folder" in obj_name or "new" in tooltip_cur or "folder" in tooltip_cur:
                btn.setToolTip(I18nManager.tr("file_dialog_new_folder"))
                ic = get_icon("nav_new_folder", color_hex=nav_icon_color, size=20)
                if ic:
                    btn.setIcon(ic)
                btn.setText("")
            elif "list" in obj_name or "list" in tooltip_cur:
                btn.setToolTip(I18nManager.tr("file_dialog_list"))
                ic = get_icon("nav_list", color_hex=nav_icon_color, size=20)
                if ic:
                    btn.setIcon(ic)
                btn.setText("")
            elif "detail" in obj_name or "detail" in tooltip_cur:
                btn.setToolTip(I18nManager.tr("file_dialog_details"))
                ic = get_icon("nav_details", color_hex=nav_icon_color, size=20)
                if ic:
                    btn.setIcon(ic)
                btn.setText("")

        # The cancel button is found by its role, whatever the language of its text
        reject_buttons = [
            btn for box in dlg.findChildren(QDialogButtonBox) for btn in box.buttons() if box.buttonRole(btn) == QDialogButtonBox.ButtonRole.RejectRole
        ]
        for btn in dlg.findChildren(QPushButton):
            txt = str(btn.text() or "").lower()
            is_cancel = btn in reject_buttons or txt == cancel_label.lower() or "cancel" in txt
            set_button_role(btn, "cancel" if is_cancel else "primary")

        cls._keep_accept_label(dlg, accept_label)
