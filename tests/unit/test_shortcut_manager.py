"""
Unit tests of the ShortcutManager (ui/managers/shortcut.py).
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import pytest

from ui.managers.shortcut import ShortcutManager


@pytest.fixture(autouse=True)
def clean_registry():
    """Start and finish every test with an empty shortcut registry."""
    ShortcutManager.clear_registry()
    yield
    ShortcutManager.clear_registry()


def test_register_shortcut():
    called = []

    ShortcutManager.register_shortcut(
        parent_widget=None,
        key_sequence="Ctrl+S",
        callback=lambda: called.append(True),
        description="Enregistrer l'exercice",
        category="Test",
    )

    shortcuts = ShortcutManager.get_registered_shortcuts()
    assert len(shortcuts) == 1
    assert shortcuts[0]["key"] == "Ctrl+S"
    assert shortcuts[0]["description"] == "Enregistrer l'exercice"
    assert shortcuts[0]["category"] == "Test"

    # The registered callback is the one that was given
    shortcuts[0]["callback"]()
    assert called == [True]


def test_setup_window_shortcuts_mock():
    class DummyWindow:
        def save_fiscal_year(self):
            pass

        def open_fiscal_year(self):
            pass

        def new_fiscal_year(self):
            pass

        def switch_view(self, idx):
            pass

    ShortcutManager.setup_window_shortcuts(DummyWindow())

    shortcuts = ShortcutManager.get_registered_shortcuts()
    assert len(shortcuts) > 5

    # Check the registered categories
    categories = {shortcut["category"] for shortcut in shortcuts}
    assert "Exercice Comptable" in categories
    assert "Navigation Modules" in categories
    assert "Aide" in categories
