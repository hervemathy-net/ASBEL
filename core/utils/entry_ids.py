"""
Entry ids — Stable identifiers of the journal entries
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from typing import Any


def _to_int(value: Any) -> int | None:
    """Return a value as an integer, or None when it is not one."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def next_entry_id(entries: list[dict[str, Any]]) -> int:
    """
    Return the first identifier above all those used by the journal entries.

    Args:
        entries: Journal entries (dictionaries with an optional ``entry_id``).

    Returns:
        The next free identifier (1 when no entry has one).
    """
    used = [number for number in (_to_int(entry.get("entry_id")) for entry in entries) if number is not None]
    return max(used, default=0) + 1


def assign_entry_ids(entries: list[dict[str, Any]]) -> bool:
    """
    Give an identifier to every journal entry that has none.

    The identifiers never change afterwards, even when the journal is renumbered, so that other
    records (campaign orders) can refer to an entry.

    Args:
        entries: Journal entries, modified in place.

    Returns:
        True when at least one entry received an identifier.
    """
    next_id = next_entry_id(entries)
    changed = False
    for entry in entries:
        if _to_int(entry.get("entry_id")) is None:
            entry["entry_id"] = next_id
            next_id += 1
            changed = True
    return changed
