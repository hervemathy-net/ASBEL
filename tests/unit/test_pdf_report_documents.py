"""Tests of the short PDF documents of PdfReportManager (supplier summary, campaign closing report, cash sheet)."""

from pathlib import Path

from pypdf import PdfReader

from core.managers.campaign import CampaignManager
from core.managers.pdf_report import PdfReportManager

ORG = {"name": "Test ASBL", "cbe_number": "0123.456.789", "iban": "BE00 0000 0000 0000", "year": 2026}


def assert_is_pdf(path, min_pages=1):
    assert Path(path).read_bytes().startswith(b"%PDF")
    assert len(PdfReader(str(path)).pages) >= min_pages


def test_supplier_summary_is_a_pdf(tmp_path):
    orders = [
        {"name": "Dupont", "amount": 12.5, "items": {"Pain": 3, "Dessert": 1}},
        {"name": "Martin", "amount": 5.0, "items": {"Pain": 2}},
    ]
    path = PdfReportManager.generate_supplier_summary_pdf(orders, "Souper", ORG, tmp_path / "summary.pdf")
    assert_is_pdf(path)


def test_supplier_summary_without_catalog_and_with_special_characters(tmp_path):
    orders = [{"name": "Dupont & Fils <test>", "amount": 12.5}]
    path = PdfReportManager.generate_supplier_summary_pdf(orders, "Fête & <Souper>", ORG, tmp_path / "summary.pdf")
    assert_is_pdf(path)


def test_supplier_summary_with_many_orders_goes_over_several_pages(tmp_path):
    orders = [{"name": f"Client {number}", "amount": 5.0, "items": {"Pain": 2}} for number in range(120)]
    path = PdfReportManager.generate_supplier_summary_pdf(orders, "Souper", ORG, tmp_path / "summary.pdf")
    assert_is_pdf(path, min_pages=2)


def test_campaign_closing_report_is_a_pdf(tmp_path):
    orders = [
        {"amount": 10.0, "status": "paid_transfer"},
        {"amount": 20.0, "status": "amount_check", "received_amount": 15.0},
        {"amount": 5.0, "status": "pending"},
    ]
    summary = CampaignManager.summarize_closing(orders)
    path = PdfReportManager.generate_campaign_closing_pdf("Souper", summary, ORG, tmp_path / "closing.pdf")
    assert_is_pdf(path)


def test_cash_sheet_is_a_pdf(tmp_path):
    figures = {"initial": 100.0, "counted": 340.5, "net": 240.5, "electronic": 60.0, "total": 300.5}
    path = PdfReportManager.generate_cash_sheet_pdf("Bar / Buvette", figures, ORG, tmp_path / "cash.pdf")
    assert_is_pdf(path)
