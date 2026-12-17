"""
SessionManager — Temporary session directory, automatic backups and session log
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import logging
import os
import shutil
import tempfile
import time
from pathlib import Path

from core.utils.filenames import SESSION_LOG_FILE

SESSION_DIR_PREFIX = "asbel_session_"
STALE_SESSION_SECONDS = 24 * 60 * 60  # A session directory untouched for a day is considered abandoned.

_module_logger = logging.getLogger("ASBEL.SessionManager")


def _restrict_to_owner(path: str | Path) -> None:
    """Make a directory accessible to its owner only (mode 0700 on POSIX, best effort elsewhere)."""
    with contextlib.suppress(OSError):
        os.chmod(path, 0o700)


class SessionManager:
    """
    Central access point to the temporary working directory of the active fiscal year.

    The directory holds the unpacked content of the ``.asbel`` container being edited.
    The manager also creates safety backups (``.bak``) and owns the session logger.
    """

    _session_dir = None
    _logger = None

    @classmethod
    def get_session_dir(cls) -> Path:
        """Return the session directory, creating an owner-only temporary one if none exists yet."""
        if cls._session_dir is None or not os.path.exists(cls._session_dir):
            cls._session_dir = tempfile.mkdtemp(prefix=SESSION_DIR_PREFIX)
            _restrict_to_owner(cls._session_dir)
        return Path(cls._session_dir)

    @classmethod
    def cleanup_stale_sessions(cls) -> int:
        """
        Delete the session directories left behind by a crashed run.

        Only the directories of the current user whose last modification is older than
        ``STALE_SESSION_SECONDS`` are removed, so that the session of another running instance is kept.

        Returns:
            The number of directories removed.
        """
        removed = 0
        now = time.time()
        current = Path(cls._session_dir).resolve() if cls._session_dir else None
        for candidate in Path(tempfile.gettempdir()).glob(f"{SESSION_DIR_PREFIX}*"):
            try:
                if candidate.is_symlink() or not candidate.is_dir():
                    continue
                if current is not None and candidate.resolve() == current:
                    continue
                info = candidate.stat()
                if hasattr(os, "getuid") and info.st_uid != os.getuid():
                    continue
                if now - info.st_mtime < STALE_SESSION_SECONDS:
                    continue
                shutil.rmtree(candidate, ignore_errors=True)
                removed += 1
            except OSError as err:
                _module_logger.warning(f"Cannot inspect stale session directory '{candidate}': {err}")
        if removed:
            _module_logger.info(f"Removed {removed} stale session directory(ies)")
        return removed

    @classmethod
    def set_session_dir(cls, path_dir: str):
        """
        Use an existing directory as the session directory.

        The previous session directory is deleted.

        Args:
            path_dir: Directory to use from now on.
        """
        cls.cleanup()
        cls._session_dir = str(Path(path_dir).resolve())
        _restrict_to_owner(cls._session_dir)

    @classmethod
    def get_path(cls, rel_path: str = "") -> Path:
        """
        Return a path inside the session directory.

        Args:
            rel_path: Path relative to the session directory (empty for the directory itself).
        """
        session_dir = cls.get_session_dir()
        if not rel_path:
            return session_dir
        return session_dir / rel_path

    @classmethod
    def create_automatic_backup(cls, container_path: str) -> Path | None:
        """
        Copy the active container next to itself as ``<name>.asbel.bak`` before a critical operation.

        Args:
            container_path: Path of the container to back up.

        Returns:
            The backup path, or None when there is nothing to back up or the copy failed.
        """
        if not container_path or not os.path.exists(container_path):
            return None

        try:
            source = Path(container_path).resolve()
            backup = source.with_suffix(source.suffix + ".bak")
            shutil.copy2(source, backup)
            cls.get_logger().info(f"Safety backup created: {backup.name}")
            return backup
        except Exception as err:
            cls.get_logger().error(f"Safety backup failed: {err}")
            return None

    @classmethod
    def get_logger(cls) -> logging.Logger:
        """Return the application logger, writing to the log file of the session directory."""
        if cls._logger is None:
            logger = logging.getLogger("ASBEL")
            logger.setLevel(logging.INFO)
            log_file = cls.get_path(SESSION_LOG_FILE)
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
            file_handler.setFormatter(formatter)
            if not logger.handlers:
                logger.addHandler(file_handler)
            cls._logger = logger
        return cls._logger

    @classmethod
    def cleanup(cls):
        """Delete the session directory and forget the logger."""
        if cls._session_dir and os.path.exists(cls._session_dir):
            try:
                shutil.rmtree(cls._session_dir, ignore_errors=True)
            except Exception as err:
                with contextlib.suppress(Exception):
                    cls.get_logger().debug(f"Ignored incident in session.py: {err}")

        cls._session_dir = None
        cls._logger = None
