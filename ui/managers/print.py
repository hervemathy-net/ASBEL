"""
PrintManager — Centralized manager of document preview and printing
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from ui.managers.notification import NotificationManager
from ui.qt_compat import (
    QT_AVAILABLE,
    QDesktopServices,
    QPainter,
    QPrintDialog,
    QPrinter,
    QPrintPreviewDialog,
    QUrl,
)


class PrintManager:
    """
    Centralized manager of the preview, printing and export
    of the reports and official documents.
    """

    @classmethod
    def preview_pdf(cls, parent_widget, pdf_path: str) -> bool:
        """
        Open the given PDF file in the default system viewer.

        Returns:
            True when the file was opened.
        """
        p = Path(pdf_path).resolve()
        if not p.exists() or not p.is_file():
            NotificationManager.show_error(
                parent_widget,
                I18nManager.tr("pm_not_found_title"),
                I18nManager.tr("pm_not_found").format(name=p.name),
            )
            return False

        try:
            if QT_AVAILABLE and hasattr(QDesktopServices, "openUrl"):
                url = QUrl.fromLocalFile(str(p))
                QDesktopServices.openUrl(url)
            else:
                import subprocess
                import sys

                if sys.platform == "win32":
                    os.startfile(str(p))
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(p)])
                else:
                    subprocess.Popen(["xdg-open", str(p)])

            NotificationManager.show_toast(parent_widget, I18nManager.tr("pm_opened").format(name=p.name), type_msg="info")
            return True
        except Exception as err:
            NotificationManager.show_error(
                parent_widget,
                I18nManager.tr("pm_open_failed_title"),
                I18nManager.tr("pm_open_failed").format(error=err),
            )
            return False

    @classmethod
    def print_widget(cls, widget, title: str | None = None) -> bool:
        """
        Print a widget (or table) through the system print dialog.

        Args:
            widget: Widget to print.
            title: Title of the document (generic label when omitted).

        Returns:
            True when the document was sent to the printer.
        """
        title = title or I18nManager.tr("pm_print_default")
        if not QT_AVAILABLE or QPrinter is None or QPrintDialog is None:
            NotificationManager.show_info(widget, I18nManager.tr("pm_print_heading"), I18nManager.tr("pm_print_unavailable"))
            return False

        try:
            printer = QPrinter(QPrinter.HighResolution)
            if hasattr(printer, "setDocName"):
                printer.setDocName(title)

            dialog = QPrintDialog(printer, widget)
            dialog.setWindowTitle(f"ASB€L — {title}")

            if dialog.exec() == QPrintDialog.Accepted:
                painter = QPainter(printer)
                if hasattr(widget, "render"):
                    widget.render(painter)
                painter.end()
                NotificationManager.show_toast(widget, I18nManager.tr("pm_print_sent"), type_msg="success")
                return True
        except Exception as err:
            NotificationManager.show_error(
                widget,
                I18nManager.tr("pm_print_failed_title"),
                I18nManager.tr("pm_print_failed").format(error=err),
            )

        return False

    @classmethod
    def show_print_preview(cls, parent_widget, render_callback, title: str | None = None) -> bool:
        """
        Show the Qt print preview dialog.

        Args:
            parent_widget: Parent of the dialog.
            render_callback: Called with the printer when the preview needs to be painted.
            title: Title of the dialog (generic label when omitted).
        """
        title = title or I18nManager.tr("pm_preview_default")
        if not QT_AVAILABLE or QPrinter is None or QPrintPreviewDialog is None:
            NotificationManager.show_info(parent_widget, I18nManager.tr("pm_preview_heading"), I18nManager.tr("pm_preview_unavailable"))
            return False

        try:
            printer = QPrinter(QPrinter.HighResolution)
            preview_dlg = QPrintPreviewDialog(printer, parent_widget)
            preview_dlg.setWindowTitle(f"ASB€L — {title}")

            if callable(render_callback):
                preview_dlg.paintRequested.connect(render_callback)

            preview_dlg.exec()
            return True
        except Exception as err:
            NotificationManager.show_error(
                parent_widget,
                I18nManager.tr("pm_preview_failed_title"),
                I18nManager.tr("pm_preview_failed").format(error=err),
            )
            return False

    @classmethod
    def export_and_preview_report(cls, parent_widget, title: str, default_filename: str, text_content: str) -> str:
        """
        Save a report in the documents folder of the fiscal year and open it immediately.

        Returns:
            The path of the saved file, or an empty string on failure.
        """
        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        target_path = doc_dir / default_filename

        try:
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(text_content)

            cls.preview_pdf(parent_widget, str(target_path))
            return str(target_path)
        except Exception as err:
            NotificationManager.show_error(
                parent_widget,
                I18nManager.tr("pm_report_failed_title"),
                I18nManager.tr("pm_report_failed").format(name=default_filename, error=err),
            )
            return ""
