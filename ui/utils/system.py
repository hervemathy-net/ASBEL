"""
System — Opening of files and folders with the default application of the operating system
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import os
import subprocess
import sys
from pathlib import Path

from core.managers.session import SessionManager


def _log_ignored(err: Exception) -> None:
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in system.py: {err}")


def open_with_system(path) -> bool:
    """
    Open a file or a folder with the default application of the operating system.

    Qt's ``QDesktopServices`` is tried first, then ``xdg-open`` (Linux), ``os.startfile``
    (Windows) or ``open`` (macOS).

    Args:
        path: Path of the file or folder.

    Returns:
        True if an opening command was launched, False when the path is empty, missing or
        when every method failed.
    """
    if not path:
        return False
    target = Path(path).resolve()
    if not target.exists():
        return False
    try:
        from ui.qt_compat import QDesktopServices, QUrl

        if QDesktopServices.openUrl(QUrl.fromLocalFile(str(target))):
            return True
    except Exception as err:
        _log_ignored(err)

    try:
        if sys.platform.startswith("linux"):
            subprocess.run(["xdg-open", str(target)], check=False)
            return True
        if sys.platform == "win32":
            os.startfile(str(target))
            return True
        if sys.platform == "darwin":
            subprocess.run(["open", str(target)], check=False)
            return True
    except Exception as err:
        _log_ignored(err)

    return False
