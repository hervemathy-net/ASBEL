"""
Text PDF — Writes a plain text document (such as a closing report) as a real PDF file
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from collections.abc import Mapping
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

from core.utils.pdf_fonts import get_pdf_fonts

_MARGIN = 50
_FONT_SIZE = 9
_LEADING = 12
_FALLBACK_FONT = "Courier"


def _pick_font(fonts: Mapping[str, str]) -> str:
    """Return the name of a registered embedded font (monospace preferred), or Courier when none is usable."""
    for name in (fonts.get("mono"), fonts.get("regular"), *fonts.values()):
        if not name:
            continue
        try:
            pdfmetrics.getFont(name)
        except KeyError:
            continue
        return name
    return _FALLBACK_FONT


def write_text_pdf(path: str | Path, text: str, title: str = "") -> None:
    """
    Write a text as a PDF file, on A4 pages, wrapping the long lines.

    Args:
        path: File to create.
        text: Text to print; its line breaks are kept.
        title: Title stored in the properties of the PDF.

    Raises:
        OSError: When the file cannot be written.
    """
    font_name = _pick_font(get_pdf_fonts())
    page_width, page_height = A4
    max_width = page_width - 2 * _MARGIN

    pdf = canvas.Canvas(str(path), pagesize=A4)
    if title:
        pdf.setTitle(title)
    pdf.setFont(font_name, _FONT_SIZE)

    y = page_height - _MARGIN
    for line in text.splitlines():
        for part in simpleSplit(line, font_name, _FONT_SIZE, max_width) or [""]:
            if y < _MARGIN:
                pdf.showPage()
                pdf.setFont(font_name, _FONT_SIZE)
                y = page_height - _MARGIN
            pdf.drawString(_MARGIN, y, part)
            y -= _LEADING
    pdf.save()
