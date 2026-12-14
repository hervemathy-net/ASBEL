"""
Organization — Identity of the organization and metadata of the active fiscal year
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import META_FILE


def _log_ignored(err: Exception) -> None:
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in organization.py: {err}")


def load_metadata() -> dict:
    """
    Read the metadata of the active fiscal year.

    Returns:
        The content of ``meta.json``, or an empty dictionary when the file is missing,
        unreadable or not a JSON object.
    """
    meta_path = SessionManager.get_path(META_FILE)
    if not meta_path.exists():
        return {}
    try:
        with open(meta_path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception as err:
        _log_ignored(err)
        return {}


def get_organization_metadata() -> dict:
    """
    Return the official identity of the organization, read from the active container.

    Returns:
        A dictionary with the keys ``name``, ``cbe_number``, ``iban``, ``year`` (int) and
        ``raw`` (the whole content of ``meta.json``). Placeholders are used for the missing values.
    """
    meta = load_metadata()
    return {
        "name": meta.get("org_name") or I18nManager.tr("org_default_name"),
        "cbe_number": meta.get("cbe_number") or "0000.000.000",
        "iban": meta.get("iban") or "BE68 0000 0000 0000",
        "year": int(meta.get("year", 2026) or 2026),
        "raw": meta,
    }
