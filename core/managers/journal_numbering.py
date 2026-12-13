"""
Journal numbering — Chronological ordering and numbering of the journal entries
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from typing import Any


def renumber_entries(entries: list[dict[str, Any]], year: int) -> None:
    """
    Sort the journal entries by date and number them ``<year>-<index>`` in place.

    Args:
        entries: Journal entries, modified in place.
        year: Year of the fiscal year, used as the prefix of the numbers.
    """
    entries.sort(key=lambda entry: (str(entry.get("date", "")), str(entry.get("number", ""))))
    for index, entry in enumerate(entries, 1):
        entry["number"] = f"{int(year):04d}-{index:03d}"
