"""
Migration — Upgrade of legacy ASB€L containers to the current (English) data schema
ASB€L v0.7.73
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

Before the English naming refactoring, the JSON files stored in a ``.asbel`` container
used French file names and French keys (``recette``, ``tiers``, ``membres.json``...).
This module converts such a legacy session directory in place, the first time it is
opened. It is the only module of the code base that still mentions the French names.

The conversion is idempotent: a key is renamed only when the legacy key is present, and
the ``schema_version`` stored in ``meta.json`` lets already converted containers be
skipped immediately.
"""

import json
import logging
from collections.abc import Callable
from pathlib import Path
from typing import Any

from core.utils import filenames

logger = logging.getLogger("ASBEL.Migration")

# Version of the on-disk schema written by the current code (1 = legacy French schema).
SCHEMA_VERSION = 2

# Legacy file name -> current file name.
_LEGACY_FILE_RENAMES: dict[str, str] = {
    "membres.json": filenames.MEMBERS_FILE,
    "echeances.json": filenames.DEADLINES_FILE,
    "caisse.json": filenames.COUNTER_TICKETS_FILE,
    "caisse_session.json": filenames.COUNTER_SESSION_FILE,
    "gouvernance.json": filenames.GOVERNANCE_FILE,
    "motifs_categories.json": filenames.REASONS_CATEGORIES_FILE,
}

# Legacy key -> current key, per file. When several legacy keys map to the same new key,
# the first one present in the record wins and the others are dropped.
_META_KEYS: dict[str, str] = {
    "annee": "year",
    "solde_initial_banque": "initial_bank_balance",
    "solde_initial_caisse": "initial_cash_balance",
    "bce": "cbe_number",
    "numero_compte_bancaire": "iban",
}
# Several legacy keys all held the organization name (ordered by priority).
_META_LEGACY_NAME_KEYS = ("asbl_name", "asbel_name", "nom_asbl", "nom")
# Two legacy flags both meant "fiscal year frozen / closed".
_META_LEGACY_FROZEN_KEYS = ("exercice_gele", "cloture")

_JOURNAL_KEYS: dict[str, str] = {
    "id_op": "entry_id",
    "numero": "number",
    "tiers": "counterparty",
    "motif": "reason",
    "categorie": "category",
    "sous_categorie": "category",
    "recette": "income",
    "depense": "expense",
    "solde": "balance",
    "compte": "account",
    "mode": "account",
    "pj": "supporting_doc",
}

_MEMBER_KEYS: dict[str, str] = {
    "nom": "name",
    "qualite": "member_type",
    "telephone": "phone",
    "adresse": "address",
    "date_admission": "admission_date",
    "cotisation_montant": "dues_amount",
    "statut_cotisation": "dues_status",
}

_DEADLINE_KEYS: dict[str, str] = {
    "ech": "due_date",
    "titre": "title",
    "dest": "recipient",
    "statut": "status",
}

# The legacy format stored every value twice (ticket_id + numero, total + montant...);
# duplicates are merged into the current key.
_TICKET_KEYS: dict[str, str] = {
    "numero": "ticket_id",
    "horodatage": "timestamp",
    "montant": "total",
    "description": "detail",
    "quantite_tickets": "ticket_count",
}

_COUNTER_SESSION_KEYS: dict[str, str] = {
    "evenement": "event_name",
    "formule": "formula",
    "fond_initial": "initial_float",
    "fond_caisse_initial": "initial_float",
    "fond_caisse_final_compte": "counted_final_float",
    "total_recettes_cash": "cash_receipts",
    "total_recettes_qr": "qr_receipts",
    "statut": "status",
    "date_ouverture": "opened_at",
    "date_cloture": "closed_at",
    "comptage_reel": "counted_cash",
    "ecart": "variance",
}
# Internal codes (not display labels) that were stored in French; lower-cased lookup.
_COUNTER_SESSION_VALUES: dict[str, dict[str, str]] = {
    "status": {"ouverte": "open", "fermee": "closed", "fermée": "closed", "clôturée": "closed", "cloturee": "closed"},
    "formula": {"produits": "products"},
}

_GOVERNANCE_KEYS: dict[str, str] = {
    "nature": "kind",
    "organe": "body",
    "fichier": "file_name",
    "statut": "status",
}


def _read_json(path: Path) -> Any | None:
    """Read a JSON file; return None (and log) when it is unreadable or corrupted."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as err:
        logger.warning(f"Cannot read {path.name} during migration: {err}")
        return None


def _write_json(path: Path, data: Any) -> bool:
    """Write a JSON file (UTF-8, indented); return False (and log) on failure."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as err:
        logger.error(f"Cannot write {path.name} during migration: {err}")
        return False


def _rename_keys(record: dict[str, Any], key_map: dict[str, str]) -> bool:
    """
    Rename the legacy keys of a record in place.

    A legacy key is removed even when the new key already exists (the existing value wins).

    Args:
        record: Dictionary to update.
        key_map: Mapping legacy key -> new key.

    Returns:
        True if the record was modified.
    """
    changed = False
    for legacy_key, new_key in key_map.items():
        if legacy_key in record:
            if new_key not in record:
                record[new_key] = record[legacy_key]
            del record[legacy_key]
            changed = True
    return changed


def _translate_value(record: dict[str, Any], field: str, value_map: dict[str, str]) -> bool:
    """
    Translate a legacy internal code stored in ``record[field]``.

    Args:
        record: Dictionary to update.
        field: Key holding the code.
        value_map: Mapping lower-cased legacy value -> new value.

    Returns:
        True if the record was modified.
    """
    value = record.get(field)
    if isinstance(value, str):
        new_value = value_map.get(value.strip().lower())
        if new_value is not None and new_value != value:
            record[field] = new_value
            return True
    return False


def _migrate_records(data: Any, key_map: dict[str, str], value_maps: dict[str, dict[str, str]] | None = None) -> bool:
    """
    Migrate a list of records (or a single record) in place.

    Args:
        data: List of dictionaries, or a single dictionary.
        key_map: Mapping legacy key -> new key.
        value_maps: Optional mapping field -> (legacy value -> new value).

    Returns:
        True if at least one record was modified.
    """
    records = data if isinstance(data, list) else [data]
    changed = False
    for record in records:
        if not isinstance(record, dict):
            continue
        if _rename_keys(record, key_map):
            changed = True
        for field, value_map in (value_maps or {}).items():
            if _translate_value(record, field, value_map):
                changed = True
    return changed


def _migrate_meta(meta: Any) -> bool:
    """Migrate the content of ``meta.json`` in place and stamp the schema version."""
    if not isinstance(meta, dict):
        return False
    changed = _rename_keys(meta, _META_KEYS)

    legacy_name = None
    for key in _META_LEGACY_NAME_KEYS:
        if key in meta:
            if legacy_name is None and meta[key]:
                legacy_name = meta[key]
            del meta[key]
            changed = True
    if legacy_name is not None and not meta.get("org_name"):
        meta["org_name"] = legacy_name

    present_frozen_keys = [key for key in _META_LEGACY_FROZEN_KEYS if key in meta]
    if present_frozen_keys:
        meta["frozen"] = bool(meta.get("frozen", False)) or any(bool(meta[key]) for key in present_frozen_keys)
        for key in present_frozen_keys:
            del meta[key]
        changed = True

    if meta.get("schema_version") != SCHEMA_VERSION:
        meta["schema_version"] = SCHEMA_VERSION
        changed = True
    return changed


# File name -> function migrating its parsed content in place (returns True if modified).
_CONTENT_MIGRATIONS: tuple[tuple[str, Callable[[Any], bool]], ...] = (
    (filenames.META_FILE, _migrate_meta),
    (filenames.JOURNAL_FILE, lambda data: _migrate_records(data, _JOURNAL_KEYS)),
    (filenames.MEMBERS_FILE, lambda data: _migrate_records(data, _MEMBER_KEYS)),
    (filenames.DEADLINES_FILE, lambda data: _migrate_records(data, _DEADLINE_KEYS)),
    (filenames.COUNTER_TICKETS_FILE, lambda data: _migrate_records(data, _TICKET_KEYS)),
    (filenames.COUNTER_SESSION_FILE, lambda data: _migrate_records(data, _COUNTER_SESSION_KEYS, _COUNTER_SESSION_VALUES)),
    (filenames.GOVERNANCE_FILE, lambda data: _migrate_records(data, _GOVERNANCE_KEYS)),
)


def _rename_legacy_files(root: Path) -> bool:
    """
    Rename the legacy files of a session directory.

    When both the legacy and the new file exist, the new one is kept and the legacy file
    is left untouched (a warning is logged) so that no data is ever lost.

    Returns:
        True if at least one file was renamed.
    """
    changed = False
    for legacy_name, new_name in _LEGACY_FILE_RENAMES.items():
        legacy_path = root / legacy_name
        new_path = root / new_name
        if not legacy_path.exists():
            continue
        if new_path.exists():
            logger.warning(f"Both {legacy_name} and {new_name} exist; {legacy_name} left untouched.")
            continue
        legacy_path.replace(new_path)
        changed = True
    return changed


def _is_up_to_date(root: Path) -> bool:
    """Return True when ``meta.json`` already carries the current schema version."""
    meta_path = root / filenames.META_FILE
    if not meta_path.exists():
        return False
    meta = _read_json(meta_path)
    if not isinstance(meta, dict):
        return False
    version = meta.get("schema_version", 1)
    return isinstance(version, int) and version >= SCHEMA_VERSION


def migrate_session_dir(session_dir: str | Path) -> bool:
    """
    Upgrade an unpacked legacy container to the current data schema, in place.

    Safe to call on an already migrated directory (nothing is changed).

    Args:
        session_dir: Directory containing the unpacked files of a ``.asbel`` container.

    Returns:
        True if at least one file was renamed or rewritten.
    """
    root = Path(session_dir)
    if not root.is_dir() or _is_up_to_date(root):
        return False

    changed = _rename_legacy_files(root)

    for file_name, migrate in _CONTENT_MIGRATIONS:
        path = root / file_name
        if not path.exists():
            continue
        data = _read_json(path)
        if data is None:
            continue
        if migrate(data) and _write_json(path, data):
            changed = True

    if changed:
        logger.info(f"Container migrated to schema version {SCHEMA_VERSION}.")
    return changed
