"""
Unit tests for the mailto link builder
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.utils.mailto import build_mailto


def test_build_mailto_encodes_every_part():
    url = build_mailto(["a@b.be", "c@d.be"], "Sujet é", "Ligne 1\nLigne 2")
    assert url.startswith("mailto:?bcc=a@b.be,c@d.be&subject=")
    assert "%0A" in url
    assert " " not in url


def test_build_mailto_without_recipient_has_no_bcc():
    assert "bcc=" not in build_mailto([], "Sujet", "Corps")


def test_build_mailto_with_direct_recipient():
    url = build_mailto([], "Sujet", "Corps", to=["a@b.be"])
    assert url.startswith("mailto:a@b.be?subject=")
    assert "bcc=" not in url


def test_build_mailto_writes_line_breaks_as_crlf():
    assert "Ligne%0D%0A2" in build_mailto([], "S", "Ligne\n2")
    assert "Ligne%0D%0A2" in build_mailto([], "S", "Ligne\r\n2")
