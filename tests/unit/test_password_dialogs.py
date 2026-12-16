"""
Unit tests for the checks of the password dialog
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from ui.dialogs.password_dialogs import MIN_PASSWORD_LENGTH, get_password_error


def test_empty_password_is_refused():
    assert get_password_error("") == "pw_empty"
    assert get_password_error("", "") == "pw_empty"


def test_existing_password_has_no_other_check():
    assert get_password_error("a") is None


def test_new_password_must_be_long_enough():
    short = "a" * (MIN_PASSWORD_LENGTH - 1)
    assert get_password_error(short, short) == "pw_too_short"


def test_new_password_must_be_confirmed():
    assert get_password_error("a" * MIN_PASSWORD_LENGTH, "b" * MIN_PASSWORD_LENGTH) == "pw_mismatch"
    assert get_password_error("a" * MIN_PASSWORD_LENGTH, "a" * MIN_PASSWORD_LENGTH) is None


def test_error_keys_are_translated():
    for key in ("pw_empty", "pw_too_short", "pw_mismatch"):
        assert I18nManager.tr(key) != key
