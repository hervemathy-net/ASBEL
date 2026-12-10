"""
Session Files — Read and write the JSON data files of the active session
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

The file names come from ``core.utils.filenames``.
"""

import contextlib
import json
from pathlib import Path
from typing import Any

from core.managers.session import SessionManager


def _log_failure(action: str, filename: str, err: Exception) -> None:
    """Log a failed file operation at debug level without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Could not {action} {filename}: {err}")


def read_json_file(path: str | Path, default: Any = None) -> Any:
    """
    Read a JSON file from any path.

    Args:
        path: Path of the file.
        default: Value returned when the file is missing or unreadable.

    Returns:
        The decoded content, or ``default``.
    """
    path = Path(path)
    if not path.exists():
        return default
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except Exception as err:
        _log_failure("read", path.name, err)
        return default


def read_session_json(filename: str, default: Any = None) -> Any:
    """
    Read a JSON file of the active session.

    Args:
        filename: Name of the file inside the session directory.
        default: Value returned when the file is missing or unreadable.

    Returns:
        The decoded content, or ``default``.
    """
    return read_json_file(SessionManager.get_path(filename), default)


def write_session_json(filename: str, data: Any) -> bool:
    """
    Write a JSON file in the active session directory.

    Args:
        filename: Name of the file inside the session directory.
        data: JSON-serialisable content.

    Returns:
        True if the file was written, False otherwise.
    """
    try:
        with open(SessionManager.get_path(filename), "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
        return True
    except Exception as err:
        _log_failure("write", filename, err)
        return False
