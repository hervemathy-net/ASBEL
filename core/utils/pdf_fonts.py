"""
PDF fonts — Registration of the embedded Andika and Hack fonts for ReportLab
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import logging
from functools import lru_cache
from pathlib import Path

logger = logging.getLogger("ASBEL.PdfFonts")

FONTS_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"

_FONT_FILES = {
    "Andika": "Andika-Regular.ttf",
    "Andika-Bold": "Andika-Bold.ttf",
    "Hack": "Hack-Regular.ttf",
    "Hack-Bold": "Hack-Bold.ttf",
}

_FALLBACK_FONTS = {
    "main": "Helvetica",
    "bold": "Helvetica-Bold",
    "italic": "Helvetica-Oblique",
    "mono": "Courier",
    "mono_bold": "Courier-Bold",
}


@lru_cache(maxsize=1)
def get_pdf_fonts() -> dict[str, str]:
    """
    Register the embedded fonts with ReportLab and return the font names to use in the PDF reports.

    Andika is the main font, Hack the monospaced one (amounts, codes, references). Andika has no italic
    variant, so the italic key points to the regular one. The standard PDF fonts are returned when
    ReportLab or a font file is missing.

    Returns:
        A dictionary with the keys ``main``, ``bold``, ``italic``, ``mono`` and ``mono_bold``.
    """
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        for name, filename in _FONT_FILES.items():
            pdfmetrics.registerFont(TTFont(name, str(FONTS_DIR / filename)))
        pdfmetrics.registerFontFamily("Andika", normal="Andika", bold="Andika-Bold", italic="Andika", boldItalic="Andika-Bold")
        pdfmetrics.registerFontFamily("Hack", normal="Hack", bold="Hack-Bold", italic="Hack", boldItalic="Hack-Bold")
    except Exception as err:
        logger.warning(f"Cannot register the embedded PDF fonts, standard fonts used: {err}")
        return dict(_FALLBACK_FONTS)

    return {"main": "Andika", "bold": "Andika-Bold", "italic": "Andika", "mono": "Hack", "mono_bold": "Hack-Bold"}
