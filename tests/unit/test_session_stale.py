"""
Tests unitaires : confidentialité du dossier de session et nettoyage des sessions abandonnées
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import stat
import sys
import tempfile
import time

import pytest

from core.managers.session import STALE_SESSION_SECONDS, SessionManager


@pytest.fixture
def temp_root(monkeypatch, tmp_path):
    """Use ``tmp_path`` as the system temporary directory and start without a session."""
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    monkeypatch.setattr(SessionManager, "_session_dir", None)
    monkeypatch.setattr(SessionManager, "_logger", None)
    yield tmp_path
    SessionManager.cleanup()


def _make_old(path, extra_seconds=3600):
    old = time.time() - STALE_SESSION_SECONDS - extra_seconds
    os.utime(path, (old, old))


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permissions only")
def test_session_dir_is_owner_only(temp_root):
    session_dir = SessionManager.get_session_dir()

    assert stat.S_IMODE(session_dir.stat().st_mode) == 0o700


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permissions only")
def test_existing_dir_becomes_owner_only(temp_root):
    custom = temp_root / "custom"
    custom.mkdir()
    custom.chmod(0o755)

    SessionManager.set_session_dir(str(custom))

    assert stat.S_IMODE(custom.stat().st_mode) == 0o700


def test_stale_session_is_removed(temp_root):
    stale = temp_root / "asbel_session_old"
    stale.mkdir()
    _make_old(stale)

    assert SessionManager.cleanup_stale_sessions() == 1
    assert not stale.exists()


def test_recent_session_is_kept(temp_root):
    recent = temp_root / "asbel_session_recent"
    recent.mkdir()

    assert SessionManager.cleanup_stale_sessions() == 0
    assert recent.exists()


def test_unrelated_directory_is_kept(temp_root):
    other = temp_root / "something_else"
    other.mkdir()
    _make_old(other)

    assert SessionManager.cleanup_stale_sessions() == 0
    assert other.exists()


def test_active_session_is_never_removed(temp_root):
    active = SessionManager.get_session_dir()
    _make_old(active)

    assert SessionManager.cleanup_stale_sessions() == 0
    assert active.exists()
