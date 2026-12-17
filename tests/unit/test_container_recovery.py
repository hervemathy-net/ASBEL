"""
Tests unitaires : copie .bak avant écrasement et refus d'un conteneur corrompu
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.container import AsbelContainerManager


def _make_session(tmp_path, journal_text="[]"):
    source = tmp_path / "session"
    source.mkdir(exist_ok=True)
    (source / "journal.json").write_text(journal_text, encoding="utf-8")
    return source


def test_first_pack_creates_no_backup(tmp_path):
    source = _make_session(tmp_path)
    target = tmp_path / "year.asbel"

    AsbelContainerManager.pack_asbel(target, source, year=2026)

    assert target.exists()
    assert not (tmp_path / "year.asbel.bak").exists()


def test_pack_keeps_previous_container_as_backup(tmp_path):
    source = _make_session(tmp_path, '[{"id": 1}]')
    target = tmp_path / "year.asbel"
    AsbelContainerManager.pack_asbel(target, source, year=2026)
    first_version = target.read_bytes()

    (source / "journal.json").write_text("[]", encoding="utf-8")
    AsbelContainerManager.pack_asbel(target, source, year=2026)

    assert (tmp_path / "year.asbel.bak").read_bytes() == first_version
    assert target.read_bytes() != first_version


def test_unpack_valid_container(tmp_path):
    source = _make_session(tmp_path, '[{"id": 1}]')
    target = tmp_path / "year.asbel"
    AsbelContainerManager.pack_asbel(target, source, year=2025)

    result = AsbelContainerManager.unpack_asbel(target, tmp_path / "out")

    assert result["success"] is True
    assert result["year"] == 2025


def test_unpack_refuses_corrupted_json(tmp_path):
    source = _make_session(tmp_path, "{not valid json")
    target = tmp_path / "year.asbel"
    AsbelContainerManager.pack_asbel(target, source, year=2025)

    result = AsbelContainerManager.unpack_asbel(target, tmp_path / "out")

    assert result["success"] is False
    assert "journal.json" in result["error"]
    assert result["integrity"]["valid"] is False


def test_unpack_missing_file_returns_error(tmp_path):
    result = AsbelContainerManager.unpack_asbel(tmp_path / "absent.asbel", tmp_path / "out")

    assert result["success"] is False
    assert result["error"]
