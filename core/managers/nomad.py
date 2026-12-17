"""
NomadManager — Nomad files (.pasbel): campaigns and counter carried to another device
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

A nomad file is a container like a ``.asbel`` one, limited to the campaigns and the counter. Its
``meta.json`` holds the identity of the association, the flag ``partial``, the block of structured
references reserved to the device (``vcs_counter`` and ``vcs_limit``) and the prefix of its tickets
(``ticket_prefix``).
"""

import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

from core.managers.campaign import CampaignManager
from core.managers.container import AsbelContainerManager
from core.managers.i18n import I18nManager
from core.utils.filenames import CAMPAIGNS_FILE, COUNTER_SESSION_FILE, COUNTER_TICKETS_FILE, META_FILE
from core.utils.organization import load_metadata
from core.utils.session_files import read_json_file, read_session_json, write_session_json
from core.utils.structured_reference import reserve_references

# Number of structured references reserved to each nomad file
NOMAD_VCS_BLOCK = 1000

# Keys of meta.json copied into a nomad file
_IDENTITY_KEYS = ("org_name", "cbe_number", "iban", "year")


class NomadManager:
    """Creates the nomad files from the active fiscal year and merges them back."""

    @staticmethod
    def is_partial() -> bool:
        """Tell whether the active container is a nomad file (partial container)."""
        return bool(load_metadata().get("partial"))

    @classmethod
    def create_package(cls, target_path: str | Path) -> Path:
        """
        Write a nomad file with the open campaigns and the counter session of the active fiscal year.

        A block of structured references and a ticket prefix are reserved to the file in the fiscal year.

        Args:
            target_path: Path of the ``.pasbel`` file to create.

        Returns:
            The resolved path of the file.

        Raises:
            ValueError: When no more structured reference can be reserved.
            OSError: When the file cannot be written.
        """
        orders = read_session_json(CAMPAIGNS_FILE, [])
        open_orders = [order for order in orders if isinstance(order, dict) and not order.get("closed")]
        session = read_session_json(COUNTER_SESSION_FILE, None)

        first, last = reserve_references(NOMAD_VCS_BLOCK)
        meta = load_metadata()
        device = int(meta.get("nomad_count", 0)) + 1
        meta["nomad_count"] = device
        if not write_session_json(META_FILE, meta):
            raise OSError(f"Cannot write {META_FILE}")

        nomad_meta = {key: meta[key] for key in _IDENTITY_KEYS if key in meta}
        nomad_meta.update({"partial": True, "vcs_counter": first - 1, "vcs_limit": last, "ticket_prefix": f"N{device}"})

        files: dict[str, Any] = {META_FILE: nomad_meta, CAMPAIGNS_FILE: open_orders, COUNTER_TICKETS_FILE: []}
        if isinstance(session, dict):
            files[COUNTER_SESSION_FILE] = session

        temp_dir = Path(tempfile.mkdtemp(prefix="asbel_nomad_"))
        try:
            for name, data in files.items():
                (temp_dir / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            return AsbelContainerManager.pack_asbel(target_path, temp_dir, year=nomad_meta.get("year"))
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    @classmethod
    def merge_package(cls, package_path: str | Path) -> dict[str, int]:
        """
        Merge a nomad file into the active fiscal year.

        The orders are merged field by field (see ``CampaignManager.merge_orders``). The tickets of the counter
        are appended when their id is unknown. The counter session of the file is only adopted when the fiscal
        year has no open session.

        Args:
            package_path: Path of the ``.pasbel`` file.

        Returns:
            The counts ``added`` and ``updated`` (orders) and ``tickets`` (tickets appended).

        Raises:
            ValueError: When the file cannot be read, is not a nomad file or belongs to another fiscal year.
        """
        temp_dir = Path(tempfile.mkdtemp(prefix="asbel_pasbel_"))
        try:
            result = AsbelContainerManager.unpack_asbel(package_path, temp_dir)
            if not result.get("success"):
                raise ValueError(str(result.get("error")))
            meta = result["meta"]
            if not meta.get("partial"):
                raise ValueError(I18nManager.tr("nm_not_nomad"))
            year = load_metadata().get("year")
            if int(meta.get("year") or 0) != int(year or 0):
                raise ValueError(I18nManager.tr("nm_wrong_year").format(nomad=meta.get("year"), year=year))

            imported_orders = read_json_file(temp_dir / CAMPAIGNS_FILE, [])
            imported_tickets = read_json_file(temp_dir / COUNTER_TICKETS_FILE, [])
            imported_session = read_json_file(temp_dir / COUNTER_SESSION_FILE, None)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        orders = read_session_json(CAMPAIGNS_FILE, [])
        added, updated = CampaignManager.merge_orders(orders, imported_orders if isinstance(imported_orders, list) else [])
        if added or updated:
            write_session_json(CAMPAIGNS_FILE, orders)

        tickets = read_session_json(COUNTER_TICKETS_FILE, [])
        known_ids = {ticket.get("ticket_id") for ticket in tickets if isinstance(ticket, dict)}
        new_tickets = [
            ticket
            for ticket in (imported_tickets if isinstance(imported_tickets, list) else [])
            if isinstance(ticket, dict) and ticket.get("ticket_id") not in known_ids
        ]
        if new_tickets:
            write_session_json(COUNTER_TICKETS_FILE, tickets + new_tickets)

        session = read_session_json(COUNTER_SESSION_FILE, None)
        is_session_open = isinstance(session, dict) and session.get("status") == "open"
        if isinstance(imported_session, dict) and imported_session.get("status") == "open" and not is_session_open:
            write_session_json(COUNTER_SESSION_FILE, imported_session)

        return {"added": added, "updated": updated, "tickets": len(new_tickets)}
