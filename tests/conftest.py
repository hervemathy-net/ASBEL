"""
Configuration globale pytest pour ASB€L.

Neutralise toutes les boîtes de dialogue modales Qt afin qu'aucun test ne reste
bloqué en attente d'un clic utilisateur (exécution en mode offscreen / CI).

Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest


@pytest.fixture(autouse=True)
def _no_blocking_modal_dialogs(monkeypatch):
    """
    Remplace les appels bloquants (exec() et méthodes statiques de QMessageBox,
    QFileDialog, QInputDialog, QMenu...) par des retours immédiats et déterministes.
    Les patchs sont annulés automatiquement à la fin de chaque test.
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

    # --- exec() des dialogues modaux ---
    monkeypatch.setattr(QDialog, "exec", lambda self, *a, **k: accepted, raising=False)
    monkeypatch.setattr(
        QMessageBox, "exec",
        lambda self, *a, **k: QMessageBox.StandardButton.Ok,
        raising=False
    )
    monkeypatch.setattr(QFileDialog, "exec", lambda self, *a, **k: accepted, raising=False)
    monkeypatch.setattr(QMenu, "exec", lambda self, *a, **k: None, raising=False)

    # Dialogues d'impression (module optionnel QtPrintSupport)
    try:
        from PySide6.QtPrintSupport import QPrintDialog, QPrintPreviewDialog
        monkeypatch.setattr(QPrintDialog, "exec", lambda self, *a, **k: accepted, raising=False)
        monkeypatch.setattr(QPrintPreviewDialog, "exec", lambda self, *a, **k: accepted, raising=False)
    except ImportError:
        pass

    # --- Méthodes statiques de QMessageBox ---
    ok = QMessageBox.StandardButton.Ok
    no = QMessageBox.StandardButton.No
    for name in ("information", "warning", "critical", "about"):
        monkeypatch.setattr(QMessageBox, name, staticmethod(lambda *a, **k: ok), raising=False)
    # Par sécurité, une question est refusée (aucune action destructrice validée par erreur)
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: no), raising=False)

    # --- Méthodes statiques de QFileDialog (annulation simulée) ---
    monkeypatch.setattr(QFileDialog, "getOpenFileName", staticmethod(lambda *a, **k: ("", "")), raising=False)
    monkeypatch.setattr(QFileDialog, "getOpenFileNames", staticmethod(lambda *a, **k: ([], "")), raising=False)
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda *a, **k: ("", "")), raising=False)
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", staticmethod(lambda *a, **k: ""), raising=False)

    # --- Méthodes statiques de QInputDialog (annulation simulée) ---
    monkeypatch.setattr(QInputDialog, "getText", staticmethod(lambda *a, **k: ("", False)), raising=False)
    monkeypatch.setattr(QInputDialog, "getInt", staticmethod(lambda *a, **k: (0, False)), raising=False)
    monkeypatch.setattr(QInputDialog, "getDouble", staticmethod(lambda *a, **k: (0.0, False)), raising=False)
    monkeypatch.setattr(QInputDialog, "getItem", staticmethod(lambda *a, **k: ("", False)), raising=False)

    yield
