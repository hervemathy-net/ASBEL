"""
ExportManager — Gestionnaire Centralisé des Exportations (CSV, Excel, PDF, Texte, Presse-papier)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, csv, logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from ui.qt_compat import QT_AVAILABLE, QGuiApplication
from ui.managers.notification import NotificationManager
from ui.managers.print import PrintManager

logger = logging.getLogger("ASBEL.ExportManager")

class ExportManager:
    """
    Gestionnaire unifié d'exportation de données pour tous les composants et vues UI.
    """

    @classmethod
    def export_to_csv(cls, parent_widget, data: List[Dict[str, Any]], target_path: str, headers: Optional[List[str]] = None) -> bool:
        """
        Exporte une liste de données au format CSV encodé en UTF-8 avec signature BOM (lisibilité Excel sans bogue d'accent).
        """
        if not data:
            NotificationManager.show_warning(parent_widget, "Exportation CSV", "Aucune donnée à exporter.")
            return False

        try:
            p = Path(target_path).resolve()
            p.parent.mkdir(parents=True, exist_ok=True)

            fieldnames = headers or list(data[0].keys())

            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore", delimiter=";")
                writer.writeheader()
                writer.writerows(data)

            NotificationManager.show_toast(
                parent_widget,
                f"Exportation CSV réussie ({len(data)} ligne(s)) : {p.name}",
                type_msg="success"
            )
            return True
        except Exception as err:
            logger.error(f"Échec de l'exportation CSV : {err}")
            NotificationManager.show_error(
                parent_widget,
                "Erreur d'Exportation",
                f"Impossible d'enregistrer le fichier CSV :<br>{err}"
            )
            return False

    @classmethod
    def export_to_excel(cls, parent_widget, data: List[Dict[str, Any]], target_path: str) -> bool:
        """
        Exporte les données vers un classeur Excel (.xlsx).
        """
        if not data:
            NotificationManager.show_warning(parent_widget, "Exportation Excel", "Aucune donnée à exporter.")
            return False

        try:
            p = Path(target_path).resolve()
            p.parent.mkdir(parents=True, exist_ok=True)

            import pandas as pd
            df = pd.DataFrame(data)
            df.to_excel(p, index=False, engine="openpyxl")

            NotificationManager.show_toast(
                parent_widget,
                f"Classeur Excel généré avec succès : {p.name}",
                type_msg="success"
            )
            return True
        except Exception as err:
            logger.warning(f"Pandas/Openpyxl non disponible, repli sur CSV : {err}")
            return cls.export_to_csv(parent_widget, data, target_path)

    @classmethod
    def export_to_pdf(cls, parent_widget, title: str, default_filename: str, text_content: str) -> str:
        """
        Délègue l'exportation et la prévisualisation PDF au PrintManager.
        """
        return PrintManager.export_and_preview_report(parent_widget, title, default_filename, text_content)

    @classmethod
    def copy_to_clipboard(cls, parent_widget, data: List[Dict[str, Any]]) -> bool:
        """
        Copie les données tabulées dans le presse-papier système.
        """
        if not data:
            NotificationManager.show_warning(parent_widget, "Presse-papier", "Aucune donnée à copier.")
            return False

        try:
            headers = list(data[0].keys())
            lines = ["\t".join(headers)]
            for item in data:
                line = "\t".join(str(item.get(h, "")) for h in headers)
                lines.append(line)
            
            text = "\n".join(lines)
            if QT_AVAILABLE:
                clipboard = QGuiApplication.clipboard()
                if clipboard:
                    clipboard.setText(text)
            
            NotificationManager.show_toast(parent_widget, f"{len(data)} ligne(s) copiée(s) dans le presse-papier !", type_msg="info")
            return True
        except Exception as err:
            logger.error(f"Échec du copier dans le presse-papier : {err}")
            return False
