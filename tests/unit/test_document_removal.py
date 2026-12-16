"""
Unit tests for the deletion of the supporting documents of the deleted journal entries
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import pytest

from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_META_FILE
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import delete_document, has_supporting_doc, is_doc_shared


@pytest.fixture
def session_dir(tmp_path):
    previous = SessionManager.get_session_dir()
    SessionManager.set_session_dir(str(tmp_path))
    yield tmp_path
    SessionManager.set_session_dir(str(previous))


def test_has_supporting_doc():
    assert has_supporting_doc({"supporting_doc": "003_Proximus.pdf"})
    for placeholder in ("", "—", "-", "None", "null", None):
        assert not has_supporting_doc({"supporting_doc": placeholder})
    assert not has_supporting_doc({})


def test_unshared_document():
    entry = {"supporting_doc": "001_A.pdf"}
    others = [{"supporting_doc": "002_B.pdf"}, {"supporting_doc": "—"}]
    assert not is_doc_shared(entry, [entry, *others])


def test_shared_document():
    entry = {"supporting_doc": "001_A.pdf"}
    other = {"supporting_doc": "001_A.pdf"}
    assert is_doc_shared(entry, [entry, other])


def test_entry_without_document_is_never_shared():
    entry = {"supporting_doc": "—"}
    assert not is_doc_shared(entry, [entry, {"supporting_doc": "—"}])


def test_delete_document_removes_file_and_filing_info(session_dir):
    docs_dir = session_dir / "documents"
    docs_dir.mkdir()
    (docs_dir / "001_A.pdf").write_bytes(b"a")
    (docs_dir / "002_B.pdf").write_bytes(b"b")
    write_session_json(DOCUMENTS_META_FILE, {"files": {"001_A.pdf": {"category": "x"}, "002_B.pdf": {"category": "y"}}})

    assert delete_document("001_A.pdf", docs_dir)

    assert not (docs_dir / "001_A.pdf").exists()
    assert (docs_dir / "002_B.pdf").exists()
    assert list(read_session_json(DOCUMENTS_META_FILE, {})["files"]) == ["002_B.pdf"]


def test_delete_missing_document_counts_as_deleted(session_dir):
    docs_dir = session_dir / "documents"
    docs_dir.mkdir()
    assert delete_document("009_Absent.pdf", docs_dir)
