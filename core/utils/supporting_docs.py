"""
Supporting documents — File names given to the documents attached to a journal entry
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import logging
import re
import shutil
import unicodedata
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from core.utils.filenames import DOCUMENTS_META_FILE
from core.utils.session_files import read_session_json, write_session_json

logger = logging.getLogger("ASBEL.SupportingDocs")

_MAX_LENGTH = 30
_MANAGED_PATTERN = re.compile(r"^\d{3,}_")

# Values stored in ``supporting_doc`` when an entry has no document.
_NO_DOCUMENT = ("", "—", "-", "None", "null")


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

    The number of an entry is its order number in the journal (``003``). A numeric suffix (``-2``,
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


def has_supporting_doc(entry: dict[str, Any]) -> bool:
    """Tell whether a journal entry has a supporting document attached."""
    return str(entry.get("supporting_doc") or "") not in _NO_DOCUMENT


def is_doc_shared(entry: dict[str, Any], entries: list[dict[str, Any]]) -> bool:
    """
    Tell whether another entry of the journal uses the same supporting document as an entry.

    Args:
        entry: Journal entry whose document is checked.
        entries: Journal entries; the entry itself (same object) is ignored.

    Returns:
        True when at least one other entry references the same document.
    """
    if not has_supporting_doc(entry):
        return False
    doc = str(entry["supporting_doc"])
    return any(other is not entry and str(other.get("supporting_doc") or "") == doc for other in entries)


def delete_document(name: str, docs_dir: str | Path) -> bool:
    """
    Delete a supporting document and its filing information (``documents_meta.json``).

    A document that is already missing counts as deleted.

    Args:
        name: File name of the document.
        docs_dir: Documents directory.

    Returns:
        True when the document is gone, False when the file could not be deleted.
    """
    file_name = Path(str(name)).name
    try:
        (Path(docs_dir) / file_name).unlink(missing_ok=True)
    except OSError as err:
        logger.warning(f"Cannot delete the document {file_name}: {err}")
        return False

    meta = read_session_json(DOCUMENTS_META_FILE, {})
    files = meta.get("files") if isinstance(meta, dict) else None
    if isinstance(files, dict) and files.pop(file_name, None) is not None:
        write_session_json(DOCUMENTS_META_FILE, meta)
    return True


def is_managed_name(name: str) -> bool:
    """Tell whether a document name follows the ``<number>_<counterparty>`` convention."""
    return bool(_MANAGED_PATTERN.match(str(name or "")))


def get_doc_label(name: Any) -> str:
    """
    Return what is shown for a supporting document: its number when its name follows the
    naming convention, otherwise the name itself.

    Args:
        name: File name of the document as stored (``003_Proximus.pdf``), or a placeholder such as "—".

    Returns:
        The order number (``003``) for a managed document, else the name unchanged.
    """
    text = str(name or "")
    if is_managed_name(text):
        return text.split("_", 1)[0]
    return text


def copy_document(source: str | Path, number: str, counterparty: str, docs_dir: str | Path) -> str:
    """
    Copy a supporting document into the documents directory under its conventional name.

    Args:
        source: File to copy.
        number: Order number of the journal entry.
        counterparty: Third party of the entry.
        docs_dir: Documents directory, created when missing.

    Returns:
        The name of the copied file.

    Raises:
        OSError: When the file cannot be copied.
    """
    docs_path = Path(docs_dir)
    docs_path.mkdir(parents=True, exist_ok=True)
    name = build_doc_name(number, counterparty, str(source), (path.name for path in docs_path.iterdir()))
    shutil.copy(source, docs_path / name)
    return name


def rename_documents(entries: list[dict[str, Any]], docs_dir: str | Path) -> dict[str, str]:
    """
    Rename the documents whose entry number or counterparty no longer matches their name.

    Only the documents already following the naming convention are renamed. A document shared by
    several entries is named after the first of them (the lowest number), and the ``supporting_doc``
    key of every entry sharing it is updated in place.
    The files go through a temporary name first, so that shifted numbers cannot collide.

    Args:
        entries: Journal entries, modified in place.
        docs_dir: Documents directory.

    Returns:
        A dictionary ``{old name: new name}`` of the renamed documents.
    """
    docs_path = Path(docs_dir)
    if not docs_path.is_dir():
        return {}

    groups: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        doc = str(entry.get("supporting_doc") or "")
        if is_managed_name(doc) and (docs_path / doc).is_file():
            groups.setdefault(doc, []).append(entry)

    to_rename = []
    for doc, group in groups.items():
        numbered = [entry for entry in group if entry.get("number")]
        if not numbered:
            continue
        first = min(numbered, key=lambda entry: str(entry["number"]))
        stem = f"{first['number']}_{clean_name(first.get('counterparty', ''))}"
        if re.fullmatch(re.escape(stem) + r"(-\d+)?", Path(doc).stem):
            continue
        to_rename.append((group, first, doc))

    temporary_paths = []
    for index, (_group, _first, doc) in enumerate(to_rename):
        temporary_path = docs_path / f"{doc}.renaming{index}"
        (docs_path / doc).rename(temporary_path)
        temporary_paths.append(temporary_path)

    existing = {path.name for path in docs_path.iterdir()} - {path.name for path in temporary_paths}
    renamed = {}
    for (group, first, doc), temporary_path in zip(to_rename, temporary_paths, strict=True):
        new_name = build_doc_name(first["number"], first.get("counterparty", ""), doc, existing)
        temporary_path.rename(docs_path / new_name)
        existing.add(new_name)
        for entry in group:
            entry["supporting_doc"] = new_name
        renamed[doc] = new_name
    return renamed


def update_documents_meta(renamed: dict[str, str]) -> None:
    """
    Carry a renaming over to the filing information (``documents_meta.json``) of the session.

    Nothing is written when the file does not exist or does not mention a renamed document.

    Args:
        renamed: Dictionary ``{old name: new name}`` returned by ``rename_documents``.
    """
    if not renamed:
        return
    meta = read_session_json(DOCUMENTS_META_FILE, {})
    files = meta.get("files") if isinstance(meta, dict) else None
    if not isinstance(files, dict):
        return

    # Every old key is removed before the new ones are added, so that shifted names cannot collide
    moved = {new: files.pop(old) for old, new in renamed.items() if old in files}
    if not moved:
        return
    files.update(moved)
    write_session_json(DOCUMENTS_META_FILE, meta)
