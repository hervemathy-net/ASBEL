import datetime

import pytest

from core.managers import bank_statements
from core.managers.bank_statements import CONFIRMED_KEY, STATEMENTS_CATEGORY, BankStatementManager
from core.utils.filenames import DOCUMENTS_META_FILE, META_FILE


@pytest.fixture
def store(monkeypatch, tmp_path):
    """Replace the session files by an in-memory dictionary, and the session directory by ``tmp_path``."""
    files = {META_FILE: {"year": 2026}}

    def write(name, data):
        files[name] = data
        return True

    monkeypatch.setattr(bank_statements, "read_session_json", lambda name, default=None: files.get(name, default))
    monkeypatch.setattr(bank_statements, "write_session_json", write)
    monkeypatch.setattr(bank_statements.SessionManager, "get_path", lambda rel_path="": tmp_path / rel_path)
    return files


def test_last_due_month():
    today = datetime.date(2026, 3, 15)
    assert BankStatementManager.get_last_due_month(2026, today) == 2
    assert BankStatementManager.get_last_due_month(2026, datetime.date(2026, 1, 20)) == 0
    assert BankStatementManager.get_last_due_month(2025, today) == 12
    assert BankStatementManager.get_last_due_month(2027, today) == 0


def test_no_fiscal_year(store):
    store.clear()
    assert BankStatementManager.get_status() is None
    assert BankStatementManager.confirm_due_months() is False


def test_missing_months(store):
    status = BankStatementManager.get_status(datetime.date(2026, 4, 10))
    assert status["first_month"] == 1
    assert status["last_month"] == 3
    assert status["missing_count"] == 3
    assert status["is_complete"] is False
    assert BankStatementManager.format_period(status) == "01/2026 – 03/2026"


def test_nothing_due_in_january(store):
    status = BankStatementManager.get_status(datetime.date(2026, 1, 10))
    assert status["is_complete"] is True


def test_confirmation_then_next_month(store):
    assert BankStatementManager.confirm_due_months(datetime.date(2026, 4, 10)) is True
    assert store[DOCUMENTS_META_FILE][CONFIRMED_KEY] == "2026-03"
    assert BankStatementManager.get_status(datetime.date(2026, 4, 20))["is_complete"] is True

    status = BankStatementManager.get_status(datetime.date(2026, 6, 1))
    assert status["first_month"] == 4
    assert status["last_month"] == 5
    assert BankStatementManager.format_period(status) == "04/2026 – 05/2026"


def test_single_month_period(store):
    status = BankStatementManager.get_status(datetime.date(2026, 2, 10))
    assert BankStatementManager.format_period(status) == "01/2026"


def test_confirmation_keeps_other_keys(store):
    store[DOCUMENTS_META_FILE] = {"categories": ["x"], "files": {}}
    BankStatementManager.confirm_due_months(datetime.date(2026, 4, 10))
    assert store[DOCUMENTS_META_FILE]["categories"] == ["x"]


def test_confirmation_of_another_year_is_ignored(store):
    store[DOCUMENTS_META_FILE] = {CONFIRMED_KEY: "2025-12"}
    status = BankStatementManager.get_status(datetime.date(2026, 4, 10))
    assert status["missing_count"] == 3


def test_count_archived(store, tmp_path):
    docs = tmp_path / "documents"
    docs.mkdir()
    (docs / "a.pdf").write_bytes(b"x")
    (docs / "c.pdf").write_bytes(b"x")
    store[DOCUMENTS_META_FILE] = {
        "files": {
            "a.pdf": {"category": STATEMENTS_CATEGORY},
            "b.pdf": {"category": STATEMENTS_CATEGORY},
            "c.pdf": {"category": "other"},
        }
    }
    assert BankStatementManager.count_archived() == 1
