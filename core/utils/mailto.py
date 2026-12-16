"""
Mailto — Builds ``mailto:`` links
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from collections.abc import Iterable
from urllib.parse import quote


def build_mailto(bcc: Iterable[str], subject: str, body: str, to: Iterable[str] = ()) -> str:
    """
    Build a ``mailto:`` link. Group mailings use the blind copy, so that members never see each other's address.

    Args:
        bcc: E-mail addresses of the recipients in blind copy.
        subject: Subject of the message.
        body: Text of the message; line breaks are kept (written as CRLF, as RFC 6068 requires).
        to: E-mail addresses of the direct recipients, for a message addressed to a single person.

    Returns:
        The percent-encoded link.
    """
    recipients = ",".join(quote(address, safe="@") for address in to)
    addresses = ",".join(quote(address, safe="@") for address in bcc)
    parts = []
    if addresses:
        parts.append(f"bcc={addresses}")
    parts.append(f"subject={quote(subject, safe='')}")
    parts.append(f"body={quote(body.replace(chr(13) + chr(10), chr(10)).replace(chr(10), chr(13) + chr(10)), safe='')}")
    return f"mailto:{recipients}?" + "&".join(parts)
