"""
Mailto — Builds ``mailto:`` links
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from collections.abc import Iterable
from urllib.parse import quote


def build_mailto(bcc: Iterable[str], subject: str, body: str) -> str:
    """
    Build a ``mailto:`` link addressed in blind copy, so that members never see each other's address.

    Args:
        bcc: E-mail addresses of the recipients.
        subject: Subject of the message.
        body: Text of the message; line breaks are kept.

    Returns:
        The percent-encoded link.
    """
    addresses = ",".join(quote(address, safe="@") for address in bcc)
    parts = []
    if addresses:
        parts.append(f"bcc={addresses}")
    parts.append(f"subject={quote(subject, safe='')}")
    parts.append(f"body={quote(body, safe='')}")
    return "mailto:?" + "&".join(parts)
