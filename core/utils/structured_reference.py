"""
Structured reference — Generation of Belgian structured communications (VCS)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json

from core.managers.session import SessionManager
from core.utils.filenames import META_FILE
from core.utils.organization import load_metadata


def _log_ignored(err: Exception) -> None:
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in structured_reference.py: {err}")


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
    """
    meta = load_metadata()
    year = int(target_year or meta.get("year", 2026) or 2026)
    counter = int(meta.get("vcs_counter", 0)) + 1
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
