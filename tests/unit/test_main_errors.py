"""
Tests unitaires : gestion globale des exceptions non interceptées
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import pytest

import main
from core.managers.session import SessionManager


class FakeLogger:
    def __init__(self):
        self.errors = []

    def error(self, message, exc_info=None):
        self.errors.append((message, exc_info))


@pytest.fixture
def fake_logger(monkeypatch):
    logger = FakeLogger()
    monkeypatch.setattr(SessionManager, "get_logger", classmethod(lambda cls: logger))
    return logger


@pytest.fixture
def shown(monkeypatch):
    """Capture the messages passed to ``show_message``."""
    calls = []
    monkeypatch.setattr("ui.dialogs.messages.show_message", lambda *args, **kwargs: calls.append(args))
    return calls


def test_uncaught_exception_is_logged_and_shown(fake_logger, shown):
    error = ValueError("boom")

    main._handle_uncaught(ValueError, error, None)

    assert len(fake_logger.errors) == 1
    assert fake_logger.errors[0][1][1] is error
    assert len(shown) == 1
    assert "boom" in shown[0][2]


def test_error_detail_is_escaped(fake_logger, shown):
    main._handle_uncaught(ValueError, ValueError("<b>bad</b>"), None)

    assert "<b>bad</b>" not in shown[0][2]
    assert "&lt;b&gt;bad&lt;/b&gt;" in shown[0][2]


def test_keyboard_interrupt_is_not_reported(fake_logger, shown):
    main._handle_uncaught(KeyboardInterrupt, KeyboardInterrupt(), None)

    assert fake_logger.errors == []
    assert shown == []


def test_error_during_reporting_does_not_stack_dialogs(fake_logger, monkeypatch):
    calls = []

    def reentrant(exc_value):
        calls.append(exc_value)
        main._handle_uncaught(RuntimeError, RuntimeError("again"), None)

    monkeypatch.setattr(main, "_show_error_dialog", reentrant)

    main._handle_uncaught(ValueError, ValueError("first"), None)

    assert len(calls) == 1
    assert len(fake_logger.errors) == 2


def test_excepthook_is_installed(monkeypatch):
    monkeypatch.setattr("sys.excepthook", None)

    main._install_excepthook()

    import sys

    assert sys.excepthook is main._handle_uncaught
