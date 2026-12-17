"""
Unit tests of the nomad files (.pasbel), of the structured references reserved to them and of the campaign listings.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
from pathlib import Path

import pytest

from core.managers.campaign import CampaignManager
from core.managers.container import AsbelContainerManager
from core.managers.nomad import NOMAD_VCS_BLOCK, NomadManager
from core.managers.order_form import OrderFormPdfExporter
from core.managers.pdf_report import PdfReportManager
from core.managers.session import SessionManager
from core.models.campaign import ORDER_PAID_TRANSFER, ORDER_PENDING
from core.utils.filenames import CAMPAIGNS_FILE, COUNTER_TICKETS_FILE, META_FILE, NOMAD_EXTENSION
from core.utils.organization import load_metadata
from core.utils.session_files import read_session_json, write_session_json
from core.utils.structured_reference import next_structured_reference, reserve_references

IDENTITY = {"org_name": "Asso Test", "cbe_number": "0123.456.789", "iban": "BE68 5390 0754 7034", "year": 2026}
ORG_META = {"name": "Asso Test", "cbe_number": "0123.456.789", "iban": "BE68 5390 0754 7034", "year": 2026}


def _use(monkeypatch, directory: Path, **meta) -> Path:
    """Make a directory the active session directory, with a meta.json made of the identity and ``meta``."""
    directory.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(SessionManager, "_session_dir", str(directory))
    (directory / META_FILE).write_text(json.dumps({**IDENTITY, **meta}), encoding="utf-8")
    return directory


def _order(name: str, reference: str, amount: float = 10.0, status: str = ORDER_PENDING) -> dict:
    return {
        "name": name,
        "campaign": "Souper",
        "amount": amount,
        "structured_reference": reference,
        "status": status,
        "items": {"Pain": 2},
        "catalog": {"Pain": 5.0},
    }


def _pack_nomad(directory: Path, meta: dict, orders: list, tickets: list) -> Path:
    """Build a nomad file by hand and return its path."""
    directory.mkdir(parents=True, exist_ok=True)
    for name, data in ((META_FILE, meta), (CAMPAIGNS_FILE, orders), (COUNTER_TICKETS_FILE, tickets)):
        (directory / name).write_text(json.dumps(data), encoding="utf-8")
    return AsbelContainerManager.pack_asbel(directory.with_suffix(NOMAD_EXTENSION), directory)


def test_reserved_block_keeps_the_nomad_references_apart(monkeypatch, tmp_path):
    _use(monkeypatch, tmp_path / "main")
    assert reserve_references(NOMAD_VCS_BLOCK) == (1, NOMAD_VCS_BLOCK)
    assert load_metadata()["vcs_counter"] == NOMAD_VCS_BLOCK
    next_structured_reference()
    assert load_metadata()["vcs_counter"] == NOMAD_VCS_BLOCK + 1


def test_nomad_references_stop_at_the_reserved_limit(monkeypatch, tmp_path):
    _use(monkeypatch, tmp_path / "nomad", vcs_counter=0, vcs_limit=2)
    assert next_structured_reference() != next_structured_reference()
    with pytest.raises(ValueError):
        next_structured_reference()


def test_split_orders_keeps_the_placed_orders_only():
    orders = [
        _order("Paid", "+++202/6000/00101+++", 10.0, ORDER_PAID_TRANSFER),
        _order("Pending", "+++202/6000/00102+++", 5.0),
        _order("Cancelled", "+++202/6000/00103+++", 7.0, "cancelled"),
        _order("Empty", "+++202/6000/00104+++", 0.0),
    ]
    paid, unpaid = CampaignManager.split_orders(orders)
    assert [order["name"] for order in paid] == ["Paid"]
    assert [order["name"] for order in unpaid] == ["Pending"]


def test_merge_orders_keeps_the_payment_of_the_fiscal_year():
    reference = "+++202/6000/00101+++"
    existing = [{**_order("Alice", reference, 10.0, ORDER_PAID_TRANSFER), "payment_date": "2026-03-01"}]
    imported = [_order("Alice", reference, 20.0), _order("Bob", "+++202/6000/00102+++", 5.0, ORDER_PAID_TRANSFER)]
    assert CampaignManager.merge_orders(existing, imported) == (1, 1)
    assert existing[0]["amount"] == 20.0
    assert existing[0]["status"] == ORDER_PAID_TRANSFER
    assert existing[0]["payment_date"] == "2026-03-01"
    assert existing[1]["status"] == ORDER_PENDING


def test_nomad_file_round_trip(monkeypatch, tmp_path):
    main = _use(monkeypatch, tmp_path / "main")
    write_session_json(CAMPAIGNS_FILE, [_order("Alice", "+++202/6000/00101+++"), {**_order("Old", "+++202/6000/00102+++"), "closed": True}])
    package = NomadManager.create_package(tmp_path / "device.pasbel")
    assert load_metadata()["nomad_count"] == 1

    nomad = tmp_path / "nomad"
    result = AsbelContainerManager.unpack_asbel(package, nomad)
    assert result["meta"]["partial"] is True
    assert result["meta"]["vcs_limit"] == NOMAD_VCS_BLOCK
    assert result["meta"]["ticket_prefix"] == "N1"

    monkeypatch.setattr(SessionManager, "_session_dir", str(nomad))
    assert NomadManager.is_partial()
    orders = read_session_json(CAMPAIGNS_FILE, [])
    assert [order["name"] for order in orders] == ["Alice"]  # the closed campaign is not exported
    orders[0]["amount"] = 20.0
    orders.append(_order("Bob", next_structured_reference()))
    write_session_json(CAMPAIGNS_FILE, orders)
    AsbelContainerManager.pack_asbel(package, nomad)

    monkeypatch.setattr(SessionManager, "_session_dir", str(main))
    assert not NomadManager.is_partial()
    paid_orders = read_session_json(CAMPAIGNS_FILE, [])
    paid_orders[0]["status"] = ORDER_PAID_TRANSFER
    write_session_json(CAMPAIGNS_FILE, paid_orders)

    summary = NomadManager.merge_package(package)
    assert (summary["added"], summary["updated"]) == (1, 1)
    merged = {order["name"]: order for order in read_session_json(CAMPAIGNS_FILE, [])}
    assert merged["Alice"]["amount"] == 20.0
    assert merged["Alice"]["status"] == ORDER_PAID_TRANSFER
    assert merged["Bob"]["status"] == ORDER_PENDING
    assert merged["Old"]["closed"]


def test_merge_appends_unknown_tickets_only(monkeypatch, tmp_path):
    _use(monkeypatch, tmp_path / "main")
    write_session_json(COUNTER_TICKETS_FILE, [{"ticket_id": "TK-001"}])
    package = _pack_nomad(
        tmp_path / "nomad",
        {**IDENTITY, "partial": True},
        [],
        [{"ticket_id": "TK-001"}, {"ticket_id": "TK-N1-001"}],
    )
    assert NomadManager.merge_package(package)["tickets"] == 1
    assert NomadManager.merge_package(package)["tickets"] == 0
    assert [ticket["ticket_id"] for ticket in read_session_json(COUNTER_TICKETS_FILE, [])] == ["TK-001", "TK-N1-001"]


def test_merge_refuses_a_file_of_another_fiscal_year(monkeypatch, tmp_path):
    _use(monkeypatch, tmp_path / "main")
    package = _pack_nomad(tmp_path / "nomad", {**IDENTITY, "partial": True, "year": 2025}, [], [])
    with pytest.raises(ValueError):
        NomadManager.merge_package(package)


def test_merge_refuses_a_complete_container(monkeypatch, tmp_path):
    _use(monkeypatch, tmp_path / "main")
    package = _pack_nomad(tmp_path / "complete", dict(IDENTITY), [], [])
    with pytest.raises(ValueError):
        NomadManager.merge_package(package)


def test_supplier_and_closing_reports_are_written(tmp_path):
    paid = [_order("Alice", "+++202/6000/00101+++", 10.0, ORDER_PAID_TRANSFER)]
    unpaid = [_order("Bob", "+++202/6000/00102+++", 5.0)]
    PdfReportManager.generate_supplier_summary_pdf(paid, unpaid, "Souper", ORG_META, tmp_path / "supplier.pdf")
    summary = CampaignManager.summarize_closing(paid + unpaid)
    PdfReportManager.generate_campaign_closing_pdf("Souper", summary, paid, ORG_META, tmp_path / "closing.pdf")
    assert (tmp_path / "supplier.pdf").stat().st_size > 0
    assert (tmp_path / "closing.pdf").stat().st_size > 0


def test_payment_page_is_written(monkeypatch, tmp_path):
    _use(monkeypatch, tmp_path / "main")
    page = tmp_path / "page.pdf"
    OrderFormPdfExporter.export_payment_page(str(page), "Alice Dupont", "+++202/6000/00101+++", 12.5)
    assert page.stat().st_size > 0
