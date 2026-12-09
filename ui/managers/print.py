"""
PrintManager — Gestionnaire Centralisé de Prévisualisation et Impression de Documents
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
from pathlib import Path

from core.storage.session import SessionManager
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
    Gestionnaire centralisé de la prévisualisation, de l'impression
    et de l'exportation des rapports et documents officiels.
    """

    @classmethod
    def preview_pdf(cls, parent_widget, pdf_path: str) -> bool:
        """
        Ouvre le fichier PDF spécifié dans la visionneuse système par défaut.
        """
        p = Path(pdf_path).resolve()
        if not p.exists() or not p.is_file():
            NotificationManager.show_error(
                parent_widget,
                "Document Introuvable",
                f"Le fichier PDF <b>'{p.name}'</b> n'existe pas ou ne peut pas être lu."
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

            NotificationManager.show_toast(
                parent_widget,
                f"Document '{p.name}' ouvert dans la visionneuse PDF",
                type_msg="info"
            )
            return True
        except Exception as err:
            NotificationManager.show_error(
                parent_widget,
                "Erreur d'Ouverture",
                f"Impossible d'ouvrir le document PDF :<br>{err}"
            )
            return False

    @classmethod
    def print_widget(cls, widget, title: str = "Impression ASB€L") -> bool:
        """
        Imprime un widget (ou tableau) via la boîte de dialogue d'impression système.
        """
        if not QT_AVAILABLE or QPrinter is None or QPrintDialog is None:
            NotificationManager.show_info(
                widget,
                "Impression",
                "Le module d'impression n'est pas disponible dans cet environnement."
            )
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
                NotificationManager.show_toast(widget, "Impression envoyée à l'imprimante avec succès !", type_msg="success")
                return True
        except Exception as err:
            NotificationManager.show_error(widget, "Erreur d'Impression", f"L'impression a échoué :<br>{err}")

        return False

    @classmethod
    def show_print_preview(cls, parent_widget, render_callback, title: str = "Prévisualisation d'impression") -> bool:
        """
        Affiche la boîte de dialogue de prévisualisation avant impression Qt.
        """
        if not QT_AVAILABLE or QPrinter is None or QPrintPreviewDialog is None:
            NotificationManager.show_info(
                parent_widget,
                "Prévisualisation",
                "La prévisualisation d'impression n'est pas disponible dans cet environnement."
            )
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
            NotificationManager.show_error(parent_widget, "Erreur de Prévisualisation", f"Impossible d'afficher la prévisualisation :<br>{err}")
            return False

    @classmethod
    def export_and_preview_report(cls, parent_widget, title: str, default_filename: str, text_content: str) -> str:
        """
        Enregistre un rapport dans le dossier de documents de l'exercice et l'ouvre immédiatement.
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
                "Erreur de Génération",
                f"Impossible de générer le rapport '{default_filename}' :<br>{err}"
            )
            return ""
