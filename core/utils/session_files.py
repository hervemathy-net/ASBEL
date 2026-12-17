"""
Session Files — Read and write the JSON data files of the active session
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

The file names come from ``core.utils.filenames``.
"""

import contextlib
import json
import os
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


def write_json_file(path: str | Path, data: Any) -> bool:
    """
    Write a JSON file atomically at any path.

    The content is serialised in memory first, written to a temporary file of the same
    directory, flushed to disk, then moved over the target with ``os.replace``. An existing
    file is therefore never left truncated by a crash or a serialisation error.

    Args:
        path: Path of the file.
        data: JSON-serialisable content.

    Returns:
        True if the file was written, False otherwise.
    """
    path = Path(path)
    tmp_path = path.with_name(path.name + ".tmp")
    try:
        content = json.dumps(data, indent=2, ensure_ascii=False)
        with open(tmp_path, "w", encoding="utf-8") as file:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        os.replace(tmp_path, path)
        return True
    except Exception as err:
        _log_failure("write", path.name, err)
        with contextlib.suppress(OSError):
            tmp_path.unlink(missing_ok=True)
        return False


def write_session_json(filename: str, data: Any) -> bool:
    """
    Write a JSON file atomically in the active session directory.

    Args:
        filename: Name of the file inside the session directory.
        data: JSON-serialisable content.

    Returns:
        True if the file was written, False otherwise.
    """
    return write_json_file(SessionManager.get_path(filename), data)
