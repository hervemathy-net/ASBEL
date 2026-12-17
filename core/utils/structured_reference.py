"""
Structured reference — Generation of Belgian structured communications (VCS)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json
import re

from core.managers.session import SessionManager
from core.utils.filenames import META_FILE
from core.utils.organization import load_metadata
from core.utils.session_files import write_session_json

# The counter takes 6 digits in the 10-digit base number (4 for the year)
MAX_COUNTER = 999_999


def _log_ignored(err: Exception) -> None:
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in structured_reference.py: {err}")


def normalize_reference(text: str) -> str:
    """Return only the digits of a text (``+++123/4567/89012+++`` gives ``123456789012``)."""
    return re.sub(r"\D", "", str(text or ""))


def is_reference_of_year(reference: str, year: int) -> bool:
    """
    Tell whether a structured communication is complete and was generated for the given year.

    Args:
        reference: Structured communication, in any notation.
        year: Year of the fiscal year.

    Returns:
        True when the reference has 12 digits and its base number starts with the year.
    """
    digits = normalize_reference(reference)
    return len(digits) == 12 and digits[:4] == f"{int(year):04d}"


def next_structured_reference(target_year: int | None = None) -> str:
    """
    Generate the next Belgian structured communication (VCS), unique within the container.

    The communication has 12 digits (10-digit base made of the year and a counter, followed by
    2 modulo-97 control digits) and is formatted ``+++XXX/XXXX/XXXXX+++``. The counter is
    persisted in ``meta.json`` (key ``vcs_counter``).

    Args:
        target_year: Year used in the base number. Defaults to the year of the fiscal year.

    Returns:
        The formatted structured communication.

    Raises:
        ValueError: When the counter exceeds ``MAX_COUNTER`` or, on a nomad device, the block of
            counters reserved to it (``vcs_limit`` of ``meta.json``).
    """
    meta = load_metadata()
    year = int(target_year or meta.get("year", 2026) or 2026)
    counter = int(meta.get("vcs_counter", 0)) + 1
    limit = min(int(meta.get("vcs_limit", MAX_COUNTER)), MAX_COUNTER)
    if counter > limit:
        raise ValueError(f"Structured reference counter exceeds {limit}")
    meta["vcs_counter"] = counter

    try:
        with open(SessionManager.get_path(META_FILE), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)

    base_number = int(f"{year:04d}{counter:06d}")
    remainder = base_number % 97
    check_digits = 97 if remainder == 0 else remainder

    full_number = f"{base_number}{check_digits:02d}"
    return f"+++{full_number[:3]}/{full_number[3:7]}/{full_number[7:]}+++"


def reserve_references(count: int) -> tuple[int, int]:
    """
    Reserve a block of consecutive counters of the fiscal year, for a nomad device.

    The device numbers its structured references inside this block, so that they never
    collide with the ones of the fiscal year.

    Args:
        count: Number of references to reserve.

    Returns:
        The first and the last counters of the block.

    Raises:
        ValueError: When the block would exceed ``MAX_COUNTER``.
        OSError: When ``meta.json`` cannot be written.
    """
    meta = load_metadata()
    first = int(meta.get("vcs_counter", 0)) + 1
    last = first + count - 1
    if last > MAX_COUNTER:
        raise ValueError(f"Structured reference counter exceeds {MAX_COUNTER}")
    meta["vcs_counter"] = last
    if not write_session_json(META_FILE, meta):
        raise OSError(f"Cannot write {META_FILE}")
    return first, last
