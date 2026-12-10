"""
SearchFilterManager — Centralized multi-criteria search and filtering manager
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from collections.abc import Callable
from typing import Any


class SearchFilterManager:
    """
    Centralized manager of the quick filtering, the multi-field text search
    and the binding of the datasets to the MaterialTable tables.
    """

    @classmethod
    def filter_dataset(cls, dataset: list[Any], keyword: str = "", filters: dict[str, Any] | None = None) -> list[Any]:
        """
        Filter a list of dictionaries or dataclass objects with a global keyword and targeted criteria.

        Args:
            dataset: Dictionaries, or objects with a ``to_dict()`` method.
            keyword: Text searched (case-insensitive) in every value of an item.
            filters: Criteria by field name. A value that is None, empty or "Tous" is ignored.
                ``date_min`` and ``date_max`` compare the ``date``, ``meeting_date`` or ``admission_date``
                of the item; ``min_amount`` and ``max_amount`` compare its ``income``, ``expense`` or
                ``amount``; any other field must be equal (case-insensitive).

        Returns:
            The items that match every criterion, in their original order.
        """
        if not dataset:
            return []

        kw = str(keyword or "").strip().lower()
        opts = filters or {}

        filtered = []
        for item in dataset:
            # Convert to a dict when the item is a dataclass object
            if hasattr(item, "to_dict") and callable(item.to_dict):
                item_dict = item.to_dict()
            elif isinstance(item, dict):
                item_dict = item
            else:
                item_dict = getattr(item, "__dict__", {})

            # 1. Global keyword filter
            if kw:
                haystack = " ".join(str(v or "") for v in item_dict.values()).lower()
                if kw not in haystack:
                    continue

            # 2. Targeted filters (account, status, category, etc.)
            match_filters = True
            for field_name, expected_val in opts.items():
                if expected_val is None or expected_val == "" or expected_val == "Tous":
                    continue

                actual_val = item_dict.get(field_name)

                # Special handling of the date ranges
                if field_name == "date_min":
                    d_val = item_dict.get("date", item_dict.get("meeting_date", item_dict.get("admission_date", actual_val)))
                    if d_val and str(d_val) < str(expected_val):
                        match_filters = False
                        break
                elif field_name == "date_max":
                    d_val = item_dict.get("date", item_dict.get("meeting_date", item_dict.get("admission_date", actual_val)))
                    if d_val and str(d_val) > str(expected_val):
                        match_filters = False
                        break
                # Special handling of the minimum / maximum amounts
                elif field_name == "min_amount":
                    amt = float(item_dict.get("income", 0) or 0) or float(item_dict.get("expense", 0) or 0) or float(item_dict.get("amount", 0) or 0)
                    if amt < float(expected_val):
                        match_filters = False
                        break
                elif field_name == "max_amount":
                    amt = float(item_dict.get("income", 0) or 0) or float(item_dict.get("expense", 0) or 0) or float(item_dict.get("amount", 0) or 0)
                    if amt > float(expected_val):
                        match_filters = False
                        break
                # Plain equality filter
                else:
                    if str(actual_val or "").strip().lower() != str(expected_val).strip().lower():
                        match_filters = False
                        break

            if match_filters:
                filtered.append(item)

        return filtered

    @classmethod
    def apply_to_table(
        cls, material_table, dataset: list[Any], check_fn: Callable[[Any], list[Any]], empty_message: str = "Aucune donnée correspondant aux critères."
    ):
        """
        Fill a MaterialTable with a filtered dataset.

        Args:
            material_table: The table to fill.
            dataset: Items to display.
            check_fn: Called with an item, returns the cells of its row (empty to skip the item).
            empty_message: Message shown when there is no row to display.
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
