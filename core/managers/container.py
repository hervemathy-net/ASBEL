"""
ContainerManager — ``.asbel`` fiscal year containers (ZIP archives): packing, unpacking and integrity checks
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import hashlib
import io
import json
import logging
import os
import zipfile
from pathlib import Path
from typing import Any

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.encryption import DecryptionError, decrypt_data, encrypt_data, is_encrypted_file
from core.utils.filenames import DEADLINES_FILE, JOURNAL_FILE, MEMBERS_FILE, META_FILE
from core.utils.session_files import write_json_file

logger = logging.getLogger("ASBEL.ContainerManager")

_HASH_CHUNK_SIZE = 1024 * 1024  # 1 MiB

# Version of the container format, written in meta.json. A container of another version is refused.
FORMAT_VERSION = "1.0"


class ArchiveManager:
    """Creation of ZIP archives together with the SHA-256 checksum of their content."""

    @classmethod
    def create_asbel_archive(cls, source_dir: str, output_asbel_path: str) -> str:
        """
        Zip a directory and compute the SHA-256 of the archived files.

        The archive is never added to itself when it is created inside ``source_dir``.

        Args:
            source_dir: Directory to archive.
            output_asbel_path: Path of the archive to create.

        Returns:
            The hexadecimal SHA-256 digest of the content of the archived files.
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_asbel_path)), exist_ok=True)
        output_abs = os.path.abspath(output_asbel_path)
        digest = hashlib.sha256()
        with zipfile.ZipFile(output_asbel_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for root, dirs, files in os.walk(source_dir):
                dirs.sort()
                for file_name in sorted(files):
                    full_path = os.path.join(root, file_name)
                    if os.path.abspath(full_path) == output_abs:
                        continue
                    rel_path = os.path.relpath(full_path, source_dir)
                    archive.write(full_path, rel_path)
                    with open(full_path, "rb") as fp:
                        for chunk in iter(lambda fp=fp: fp.read(_HASH_CHUNK_SIZE), b""):
                            digest.update(chunk)
        return digest.hexdigest()


class AsbelContainerManager:
    """
    Creates, unpacks and checks the ``.asbel`` containers holding one fiscal year.

    A container is a ZIP archive of the session directory (journal, members, deadlines,
    metadata, supporting documents...).
    """

    @staticmethod
    def is_fiscal_year_frozen(session_dir: str | Path) -> bool:
        """Return True when ``meta.json`` of the session directory flags the fiscal year as frozen (closed)."""
        root = Path(session_dir).resolve()
        meta_path = root / META_FILE
        if meta_path.exists():
            try:
                with open(meta_path, encoding="utf-8") as f:
                    meta = json.load(f)
                    return bool(meta.get("frozen", False))
            except Exception as err:
                logger.warning(f"Cannot determine whether the fiscal year is frozen: {err}")
        return False

    @staticmethod
    def validate_container_integrity(session_dir: str | Path) -> dict[str, Any]:
        """
        Check that the key JSON files of a session directory exist and are syntactically valid.

        Returns:
            A dictionary with ``valid`` (no error), ``errors`` and ``warnings`` (lists of messages).
        """
        root = Path(session_dir).resolve()
        errors = []
        warnings = []

        meta_file = root / META_FILE
        if not meta_file.exists():
            warnings.append(f"File '{META_FILE}' is missing from the container.")
        else:
            try:
                with open(meta_file, encoding="utf-8") as f:
                    json.load(f)
            except Exception as err:
                errors.append(f"Invalid JSON structure in '{META_FILE}': {err}")

        for json_name in [JOURNAL_FILE, MEMBERS_FILE, DEADLINES_FILE]:
            json_file = root / json_name
            if json_file.exists():
                try:
                    with open(json_file, encoding="utf-8") as f:
                        json.load(f)
                except Exception as err:
                    errors.append(f"Corrupted JSON file '{json_name}': {err}")

        return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}

    @staticmethod
    def pack_asbel(asbel_path: str | Path, source_dir: str | Path, year: int | None = None, password: str | None = None) -> Path:
        """
        Zip a session directory into a ``.asbel`` container.

        ``meta.json`` is updated first (application name, format version, year).
        The archive is written to a temporary file and moved into place atomically, so an
        existing container is never lost when the operation fails. The container being replaced
        is first copied to a ``.bak`` file next to it.

        Args:
            asbel_path: Path of the container to write.
            source_dir: Session directory to archive.
            year: Fiscal year to record. When omitted, the year already stored is kept (2026 as a last resort).
            password: When given, the container is encrypted with it (AES-256-GCM) before being written.

        Returns:
            The resolved path of the container.
        """
        target = Path(asbel_path).resolve()
        source = Path(source_dir).resolve()

        target.parent.mkdir(parents=True, exist_ok=True)
        meta_path = source / META_FILE
        meta_data = {}
        if meta_path.exists():
            try:
                with open(meta_path, encoding="utf-8") as f:
                    meta_data = json.load(f)
            except Exception as err:
                logger.warning(f"Cannot read {META_FILE} while packing: {err}")

        meta_data["application"] = "ASB€L"
        meta_data["format_version"] = FORMAT_VERSION
        if year:
            meta_data["year"] = int(year)
        elif not meta_data.get("year"):
            meta_data["year"] = 2026

        if not write_json_file(meta_path, meta_data):
            logger.error(f"Cannot write {META_FILE} while packing")

        tmp_file = target.with_suffix(target.suffix + ".tmp")
        try:
            with zipfile.ZipFile(tmp_file, "w", zipfile.ZIP_DEFLATED) as archive:
                for item in source.rglob("*"):
                    if item.is_file() and not item.name.endswith(".tmp") and item.resolve() != target:
                        archive.write(item, str(item.relative_to(source)))
            if password:
                tmp_file.write_bytes(encrypt_data(tmp_file.read_bytes(), password))
        except Exception:
            # Never leave a partial temporary file behind.
            try:
                if tmp_file.exists():
                    tmp_file.unlink()
            except Exception:
                pass
            raise

        if tmp_file.exists():
            if target.exists():
                try:
                    SessionManager.create_automatic_backup(str(target))
                except Exception as err:
                    logger.warning(f"Cannot back up '{target}' before overwriting it: {err}")
            os.replace(tmp_file, target)
        return target

    @staticmethod
    def unpack_asbel(asbel_path: str | Path, destination_dir: str | Path, password: str | None = None) -> dict[str, Any]:
        """
        Extract a ``.asbel`` container into a directory.

        Args:
            asbel_path: Container to open.
            destination_dir: Directory to extract into (created if needed).
            password: Password of an encrypted container (ignored for a plain one).

        Returns:
            On failure (including a container whose data files are corrupted or whose format version
            is not ``FORMAT_VERSION``, which are refused),
            ``{"success": False, "error": <message>}``, with ``"wrong_password": True`` added when
            the container is encrypted and the password is missing or wrong. On success, a dictionary with
            ``success``, ``year``, ``meta`` (content of ``meta.json``), ``path`` (the container) and
            ``integrity`` (see ``validate_container_integrity``).
        """
        source = Path(asbel_path).resolve()
        destination = Path(destination_dir).resolve()
        destination.mkdir(parents=True, exist_ok=True)

        if not source.exists():
            logger.error(f"Cannot unpack: container '{source}' not found.")
            return {"success": False, "error": I18nManager.tr("cn_not_found")}

        archive_source = source
        if is_encrypted_file(source):
            if not password:
                return {"success": False, "error": "A password is required to open this container.", "wrong_password": True}
            try:
                archive_source = io.BytesIO(decrypt_data(source.read_bytes(), password))
            except DecryptionError as err:
                logger.warning(f"Cannot decrypt '{source}': {err}")
                return {"success": False, "error": "Wrong password or corrupted container.", "wrong_password": True}

        try:
            with zipfile.ZipFile(archive_source, "r") as archive:
                archive.extractall(destination)
        except Exception as err:
            logger.error(f"Corrupted or unreadable '.asbel' container: {err}")
            return {"success": False, "error": I18nManager.tr("cn_invalid_zip").format(error=err)}

        integrity = AsbelContainerManager.validate_container_integrity(destination)
        if not integrity["valid"]:
            logger.error(f"Container refused, corrupted data files: {integrity['errors']}")
            return {
                "success": False,
                "error": I18nManager.tr("cn_corrupted").format(error="<br>".join(integrity["errors"])),
                "integrity": integrity,
            }

        meta_file = destination / META_FILE
        meta = {"year": 2026}
        if meta_file.exists():
            try:
                with open(meta_file, encoding="utf-8") as f:
                    meta = json.load(f)
            except Exception as err:
                logger.warning(f"{META_FILE} could not be fully read while unpacking: {err}")
            else:
                version = meta.get("format_version")
                if version != FORMAT_VERSION:
                    logger.error(f"Container refused, unsupported format version: {version!r}")
                    return {
                        "success": False,
                        "error": I18nManager.tr("cn_unknown_version").format(version=version or "?", expected=FORMAT_VERSION),
                    }

        return {
            "success": True,
            "year": meta.get("year", 2026),
            "meta": meta,
            "path": str(source),
            "integrity": integrity,
        }
