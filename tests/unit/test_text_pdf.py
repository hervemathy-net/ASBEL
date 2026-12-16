"""Tests of the writing of a text as a PDF file."""

from core.utils.text_pdf import write_text_pdf


def test_text_is_written_as_a_real_pdf(tmp_path):
    target = tmp_path / "report.pdf"
    write_text_pdf(target, "ASB€L — Bilan\nCommandes payées : 3\n", title="Bilan")
    assert target.read_bytes().startswith(b"%PDF")


def test_long_text_goes_over_several_pages(tmp_path):
    target = tmp_path / "long.pdf"
    write_text_pdf(target, "\n".join(f"Ligne {number} " + "mot " * 40 for number in range(200)))
    assert target.read_bytes().count(b"/Type /Page\n") + target.read_bytes().count(b"/Type /Page ") >= 2


def test_empty_text_gives_a_valid_pdf(tmp_path):
    target = tmp_path / "empty.pdf"
    write_text_pdf(target, "")
    assert target.read_bytes().startswith(b"%PDF")
