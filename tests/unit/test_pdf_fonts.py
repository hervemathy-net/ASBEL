import unittest

from reportlab.pdfbase import pdfmetrics

from core.utils.pdf_fonts import FONTS_DIR, get_pdf_fonts


class TestPdfFonts(unittest.TestCase):
    def test_font_files_exist(self):
        for filename in ["Andika-Regular.ttf", "Andika-Bold.ttf", "Hack-Regular.ttf", "Hack-Bold.ttf"]:
            self.assertTrue((FONTS_DIR / filename).exists(), filename)

    def test_embedded_fonts_are_registered(self):
        fonts = get_pdf_fonts()
        self.assertEqual(fonts["main"], "Andika")
        self.assertEqual(fonts["mono"], "Hack")
        for name in fonts.values():
            self.assertIsNotNone(pdfmetrics.getFont(name))


if __name__ == "__main__":
    unittest.main()
