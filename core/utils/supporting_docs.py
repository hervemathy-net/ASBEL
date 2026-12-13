"""
Supporting documents — File names given to the documents attached to a journal entry
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path

_MAX_LENGTH = 30


def clean_name(text: str) -> str:
    """
    Turn a free text into a string safe for a file name.

    Accents are removed, every run of other characters becomes one underscore and the result is
    cut to 30 characters.

    Args:
        text: Text to clean (a counterparty name for instance).

    Returns:
        The cleaned text, or "Divers" when nothing usable remains.
    """
    ascii_text = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", ascii_text).strip("_")
    return cleaned[:_MAX_LENGTH].strip("_") or "Divers"


def build_doc_name(number: str, counterparty: str, source_name: str, existing_names: Iterable[str] = ()) -> str:
    """
    Build the file name of a supporting document: ``<number>_<counterparty>.<extension>``.

    The number of an entry already starts with the year (``2026-003``). A numeric suffix (``-2``,
    ``-3``...) is added when the name is already taken.

    Args:
        number: Order number of the journal entry (may be empty when not assigned yet).
        counterparty: Third party of the entry.
        source_name: Name or path of the original file, used for its extension.
        existing_names: File names already present in the documents directory.

    Returns:
        The unique file name to use.
    """
    extension = Path(str(source_name)).suffix.lower()
    name_part = clean_name(counterparty)
    stem = f"{number}_{name_part}" if number else name_part

    taken = {str(name).lower() for name in existing_names}
    name = f"{stem}{extension}"
    index = 2
    while name.lower() in taken:
        name = f"{stem}-{index}{extension}"
        index += 1
    return name
