"""
SearchFilterManager — Gestionnaire Visuel Centralisé de Recherche et Filtrage Multi-Critères
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime, re
from typing import List, Dict, Any, Optional, Callable

class SearchFilterManager:
    """
    Gestionnaire centralisé pour le filtrage rapide, la recherche textuelle multi-champs
    et le raccordement dynamique des jeux de données aux tableaux MaterialTable.
    """

    @classmethod
    def filter_dataset(cls, dataset: List[Any], keyword: str = "", filters: Optional[Dict[str, Any]] = None) -> List[Any]:
        """
        Filtre une liste de dictionnaires ou d'objets dataclass selon un mot-clé global et des critères ciblés.
        """
        if not dataset:
            return []

        kw = str(keyword or "").strip().lower()
        opts = filters or {}

        filtered = []
        for item in dataset:
            # Conversion en dict si objet dataclass
            if hasattr(item, "to_dict") and callable(item.to_dict):
                item_dict = item.to_dict()
            elif isinstance(item, dict):
                item_dict = item
            else:
                item_dict = getattr(item, "__dict__", {})

            # 1. Filtre par mot-clé global
            if kw:
                haystack = " ".join(str(v or "") for v in item_dict.values()).lower()
                if kw not in haystack:
                    continue

            # 2. Filtres ciblés (compte, statut, catégorie, etc.)
            match_filters = True
            for field_name, expected_val in opts.items():
                if expected_val is None or expected_val == "" or expected_val == "Tous":
                    continue

                actual_val = item_dict.get(field_name)

                # Traitement spécial des plages de dates
                if field_name == "date_min":
                    d_val = item_dict.get("date", item_dict.get("date_reunion", item_dict.get("date_admission", actual_val)))
                    if d_val and str(d_val) < str(expected_val):
                        match_filters = False
                        break
                elif field_name == "date_max":
                    d_val = item_dict.get("date", item_dict.get("date_reunion", item_dict.get("date_admission", actual_val)))
                    if d_val and str(d_val) > str(expected_val):
                        match_filters = False
                        break
                # Traitement spécial des montants minimum / maximum
                elif field_name == "min_amount":
                    amt = float(item_dict.get("recette", 0) or 0) or float(item_dict.get("depense", 0) or 0) or float(item_dict.get("montant", 0) or 0)
                    if amt < float(expected_val):
                        match_filters = False
                        break
                elif field_name == "max_amount":
                    amt = float(item_dict.get("recette", 0) or 0) or float(item_dict.get("depense", 0) or 0) or float(item_dict.get("montant", 0) or 0)
                    if amt > float(expected_val):
                        match_filters = False
                        break
                # Filtre d'égalité classique
                else:
                    if str(actual_val or "").strip().lower() != str(expected_val).strip().lower():
                        match_filters = False
                        break

            if match_filters:
                filtered.append(item)

        return filtered

    @classmethod
    def apply_to_table(cls, material_table, dataset: List[Any], check_fn: Callable[[Any], List[Any]], empty_message: str = "Aucune donnée correspondant aux critères."):
        """
        Formate et peuple un MaterialTable avec un jeu de données filtré.
        """
        from ui.managers.table import TableManager

        if dataset and callable(check_fn):
            rows = []
            for item in dataset:
                row_items = check_fn(item)
                if row_items:
                    rows.append(row_items)
            TableManager.populate_table(material_table, rows)
        else:
            TableManager.populate_table(material_table, [], empty_message=empty_message)
