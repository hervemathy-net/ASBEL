"""
Text PDF — Writes a plain text document (such as a closing report) as a real PDF file
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

from core.utils.pdf_fonts import get_pdf_fonts

_MARGIN = 50
_MIN_RULE_LENGTH = 10
_RULE_GAP = 8

_BODY_SIZE = 10
_BODY_LEADING = 14
_TITLE_SIZE = 14
_TITLE_LEADING = 20
_HEADING_SIZE = 11
_HEADING_LEADING = 16
_NOTE_SIZE = 8
_NOTE_LEADING = 11

_THICK_RULE = 1.2
_THIN_RULE = 0.5


def _is_rule(line: str, char: str) -> bool:
    """Return True when the line is only made of a repeated character (a separator such as ``=====``)."""
    stripped = line.strip()
    return len(stripped) >= _MIN_RULE_LENGTH and set(stripped) == {char}


class _PageWriter:
    """Writes lines and rules on A4 pages, starting a new page when the current one is full."""

    def __init__(self, path: str | Path, title: str):
        self.pdf = canvas.Canvas(str(path), pagesize=A4)
        if title:
            self.pdf.setTitle(title)
        self.width, self.height = A4
        self.max_width = self.width - 2 * _MARGIN
        self.y = self.height - _MARGIN

    def _ensure_space(self) -> None:
        """Start a new page when the cursor went under the bottom margin."""
        if self.y < _MARGIN:
            self.pdf.showPage()
            self.y = self.height - _MARGIN

    def write_text(self, text: str, font: str, size: int, leading: int) -> None:
        """Write a text with the given font, wrapping the long lines."""
        for part in simpleSplit(text, font, size, self.max_width) or [""]:
            self._ensure_space()
            self.pdf.setFont(font, size)
            self.pdf.drawString(_MARGIN, self.y, part)
            self.y -= leading

    def draw_rule(self, thickness: float) -> None:
        """Draw a horizontal line across the text area."""
        self._ensure_space()
        self.pdf.setLineWidth(thickness)
        self.pdf.line(_MARGIN, self.y + 3, self.width - _MARGIN, self.y + 3)
        self.y -= _RULE_GAP

    def save(self) -> None:
        """Write the file."""
        self.pdf.save()


def write_text_pdf(path: str | Path, text: str, title: str = "") -> None:
    """
    Write a text report as a formatted PDF file, on A4 pages, wrapping the long lines.

    The layout follows the shape of the text: a line framed by two ``=====`` lines is the title,
    a line underlined by ``-----`` is a heading, a line between square brackets is a small
    closing note, and the separators are drawn as rules. Any other line is body text.

    Args:
        path: File to create.
        text: Text to print; its line breaks are kept.
        title: Title stored in the properties of the PDF.

    Raises:
        OSError: When the file cannot be written.
    """
    fonts = get_pdf_fonts()
    body_font = fonts.get("main", "Helvetica")
    bold_font = fonts.get("bold", "Helvetica-Bold")
    italic_font = fonts.get("italic", "Helvetica-Oblique")

    lines = text.splitlines()
    writer = _PageWriter(path, title)
    for index, line in enumerate(lines):
        previous_line = lines[index - 1] if index > 0 else ""
        next_line = lines[index + 1] if index + 1 < len(lines) else ""
        stripped = line.strip()

        if _is_rule(line, "="):
            writer.draw_rule(_THICK_RULE)
        elif _is_rule(line, "-"):
            writer.draw_rule(_THIN_RULE)
        elif stripped and _is_rule(previous_line, "=") and _is_rule(next_line, "="):
            writer.write_text(stripped, bold_font, _TITLE_SIZE, _TITLE_LEADING)
        elif stripped and _is_rule(next_line, "-"):
            writer.write_text(stripped, bold_font, _HEADING_SIZE, _HEADING_LEADING)
        elif stripped.startswith("[") and stripped.endswith("]"):
            writer.write_text(stripped, italic_font, _NOTE_SIZE, _NOTE_LEADING)
        else:
            writer.write_text(line, body_font, _BODY_SIZE, _BODY_LEADING)
    writer.save()
