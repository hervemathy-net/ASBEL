"""
Journal numbering — Chronological ordering and numbering of the journal entries
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from pathlib import Path
from typing import Any

from core.utils.supporting_docs import rename_documents, update_documents_meta


def renumber_entries(entries: list[dict[str, Any]], year: int, docs_dir: str | Path | None = None) -> None:
    """
    Sort the journal entries by date and number them ``<year>-<index>`` in place.

    Args:
        entries: Journal entries, modified in place.
        year: Year of the fiscal year, used as the prefix of the numbers.
        docs_dir: Documents directory. When given, the supporting documents named after the
            previous numbers are renamed to follow the new ones, and the filing information
            (``documents_meta.json``) follows them.
    """
    entries.sort(key=lambda entry: (str(entry.get("date", "")), str(entry.get("number", ""))))
    for index, entry in enumerate(entries, 1):
        entry["number"] = f"{int(year):04d}-{index:03d}"

    if docs_dir is not None:
        update_documents_meta(rename_documents(entries, docs_dir))
