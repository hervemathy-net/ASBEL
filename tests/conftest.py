"""
Global pytest configuration for ASB€L.

Neutralizes every Qt modal dialog so that no test stays blocked waiting for a user
click (offscreen / CI execution), and provides one shared QApplication for the whole
session (QPixmap, QIcon and widgets crash the process when no application exists).

Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest


@pytest.fixture(scope="session", autouse=True)
def _qt_application():
    """Create one QApplication shared by all the tests (does nothing when PySide6 is missing)."""
    try:
        from PySide6.QtWidgets import QApplication
    except ImportError:
        yield None
        return

    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture(autouse=True)
def _no_blocking_modal_dialogs(monkeypatch):
    """
    Replace the blocking calls (exec() and static methods of QMessageBox,
    QFileDialog, QInputDialog, QMenu...) with immediate, deterministic returns.
    The patches are automatically undone at the end of each test.
    """
    try:
        from PySide6.QtWidgets import (
            QDialog,
            QFileDialog,
            QInputDialog,
            QMenu,
            QMessageBox,
        )
    except ImportError:
        yield
        return

    accepted = QDialog.DialogCode.Accepted

    # --- exec() of the modal dialogs ---
    monkeypatch.setattr(QDialog, "exec", lambda self, *a, **k: accepted, raising=False)
    monkeypatch.setattr(QMessageBox, "exec", lambda self, *a, **k: QMessageBox.StandardButton.Ok, raising=False)
    monkeypatch.setattr(QFileDialog, "exec", lambda self, *a, **k: accepted, raising=False)
    monkeypatch.setattr(QMenu, "exec", lambda self, *a, **k: None, raising=False)

    # Print dialogs (optional QtPrintSupport module)
    try:
        from PySide6.QtPrintSupport import QPrintDialog, QPrintPreviewDialog

        monkeypatch.setattr(QPrintDialog, "exec", lambda self, *a, **k: accepted, raising=False)
        monkeypatch.setattr(QPrintPreviewDialog, "exec", lambda self, *a, **k: accepted, raising=False)
    except ImportError:
        pass

    # --- Static methods of QMessageBox ---
    ok = QMessageBox.StandardButton.Ok
    no = QMessageBox.StandardButton.No
    for name in ("information", "warning", "critical", "about"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *a, **k: ok), raising=False)
    # For safety, a question is refused (no destructive action validated by mistake)
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: no), raising=False)

    # --- Static methods of QFileDialog (simulated cancellation) ---
    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(lambda *a, **k: ("", "")), raising=False)
    monkeypatch.setattr(QFileDialog, "getOpenFileNames", staticmethod(lambda *a, **k: ([], "")), raising=False)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda *a, **k: ("", "")), raising=False)
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", staticmethod(lambda *a, **k: ""), raising=False)

    # --- Static methods of QInputDialog (simulated cancellation) ---
    monkeypatch.setattr(QInputDialog, "getText", staticmethod(lambda *a, **k: ("", False)), raising=False)
    monkeypatch.setattr(QInputDialog, "getInt", staticmethod(lambda *a, **k: (0, False)), raising=False)
    monkeypatch.setattr(QInputDialog, "getDouble", staticmethod(lambda *a, **k: (0.0, False)), raising=False)
    monkeypatch.setattr(QInputDialog, "getItem", staticmethod(lambda *a, **k: ("", False)), raising=False)

    yield
