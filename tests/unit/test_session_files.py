"""
Tests unitaires pour l'écriture atomique des fichiers JSON de la session
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json

import pytest

from core.managers.session import SessionManager
from core.utils.session_files import read_json_file, read_session_json, write_json_file, write_session_json


@pytest.fixture
def session_dir(monkeypatch, tmp_path):
    """Point the session directory to ``tmp_path``."""
    monkeypatch.setattr(SessionManager, "get_path", classmethod(lambda cls, rel_path="": tmp_path / rel_path))
    return tmp_path


def test_write_then_read_roundtrip(tmp_path):
    target = tmp_path / "data.json"
    assert write_json_file(target, {"name": "Café", "amount": "12.50"}) is True
    assert read_json_file(target) == {"name": "Café", "amount": "12.50"}


def test_no_temporary_file_left(tmp_path):
    target = tmp_path / "data.json"
    write_json_file(target, [1, 2, 3])
    assert [path.name for path in tmp_path.iterdir()] == ["data.json"]


def test_existing_file_kept_when_data_is_not_serialisable(tmp_path):
    target = tmp_path / "data.json"
    write_json_file(target, {"version": 1})

    assert write_json_file(target, {"bad": object()}) is False

    assert json.loads(target.read_text(encoding="utf-8")) == {"version": 1}
    assert [path.name for path in tmp_path.iterdir()] == ["data.json"]


def test_write_fails_cleanly_when_directory_is_missing(tmp_path):
    assert write_json_file(tmp_path / "missing" / "data.json", {}) is False


def test_write_session_json_uses_session_directory(session_dir):
    assert write_session_json("journal.json", [{"id": 1}]) is True
    assert (session_dir / "journal.json").exists()
    assert read_session_json("journal.json") == [{"id": 1}]
