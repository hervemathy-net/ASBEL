import unittest

from core.utils.supporting_docs import build_doc_name, clean_name


class TestSupportingDocs(unittest.TestCase):
    def test_clean_name_removes_accents_and_symbols(self):
        self.assertEqual(clean_name("Café de la Gare & Fils"), "Cafe_de_la_Gare_Fils")

    def test_clean_name_fallback_and_length(self):
        self.assertEqual(clean_name("   "), "Divers")
        self.assertEqual(clean_name(None), "Divers")
        self.assertLessEqual(len(clean_name("A" * 100)), 30)

    def test_build_doc_name(self):
        name = build_doc_name("2026-003", "Café de la Gare", "/tmp/Facture.PDF")
        self.assertEqual(name, "2026-003_Cafe_de_la_Gare.pdf")

    def test_build_doc_name_without_number(self):
        self.assertEqual(build_doc_name("", "Proximus", "scan.jpg"), "Proximus.jpg")

    def test_build_doc_name_avoids_collisions(self):
        existing = ["2026-003_Proximus.pdf", "2026-003_Proximus-2.pdf"]
        self.assertEqual(build_doc_name("2026-003", "Proximus", "a.pdf", existing), "2026-003_Proximus-3.pdf")


if __name__ == "__main__":
    unittest.main()
