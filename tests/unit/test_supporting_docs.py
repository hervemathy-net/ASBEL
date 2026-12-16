import tempfile
import unittest
from pathlib import Path

from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_META_FILE
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import (
    build_doc_name,
    clean_name,
    copy_document,
    get_doc_label,
    is_managed_name,
    rename_documents,
    update_documents_meta,
)


class TestSupportingDocs(unittest.TestCase):
    def test_clean_name_removes_accents_and_symbols(self):
        self.assertEqual(clean_name("Café de la Gare & Fils"), "Cafe_de_la_Gare_Fils")

    def test_clean_name_fallback_and_length(self):
        self.assertEqual(clean_name("   "), "Divers")
        self.assertEqual(clean_name(None), "Divers")
        self.assertLessEqual(len(clean_name("A" * 100)), 30)

    def test_build_doc_name(self):
        name = build_doc_name("003", "Café de la Gare", "/tmp/Facture.PDF")
        self.assertEqual(name, "003_Cafe_de_la_Gare.pdf")

    def test_build_doc_name_without_number(self):
        self.assertEqual(build_doc_name("", "Proximus", "scan.jpg"), "Proximus.jpg")

    def test_build_doc_name_avoids_collisions(self):
        existing = ["003_Proximus.pdf", "003_Proximus-2.pdf"]
        self.assertEqual(build_doc_name("003", "Proximus", "a.pdf", existing), "003_Proximus-3.pdf")

    def test_is_managed_name(self):
        self.assertTrue(is_managed_name("003_Proximus.pdf"))
        self.assertFalse(is_managed_name("facture.pdf"))
        self.assertFalse(is_managed_name("2026-003_Proximus.pdf"))

    def test_get_doc_label_shows_the_number_only(self):
        self.assertEqual(get_doc_label("003_Proximus.pdf"), "003")
        self.assertEqual(get_doc_label("003_Proximus-2.pdf"), "003")
        self.assertEqual(get_doc_label("facture.pdf"), "facture.pdf")
        self.assertEqual(get_doc_label("—"), "—")
        self.assertEqual(get_doc_label(None), "")

    def test_copy_document_uses_convention(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "scan.PDF"
            source.write_bytes(b"x")
            docs = Path(tmp) / "documents"

            name = copy_document(source, "001", "Proximus", docs)
            self.assertEqual(name, "001_Proximus.pdf")
            self.assertTrue((docs / name).is_file())
            self.assertEqual(copy_document(source, "001", "Proximus", docs), "001_Proximus-2.pdf")

    def test_rename_documents_handles_shifted_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp)
            (docs / "001_Proximus.pdf").write_text("a")
            (docs / "002_Proximus.pdf").write_text("b")
            (docs / "legacy.pdf").write_text("c")
            entries = [
                {"number": "002", "counterparty": "Proximus", "supporting_doc": "001_Proximus.pdf"},
                {"number": "003", "counterparty": "Proximus", "supporting_doc": "002_Proximus.pdf"},
                {"number": "004", "counterparty": "Divers", "supporting_doc": "legacy.pdf"},
            ]

            renamed = rename_documents(entries, docs)

            self.assertEqual(renamed, {"001_Proximus.pdf": "002_Proximus.pdf", "002_Proximus.pdf": "003_Proximus.pdf"})
            self.assertEqual((docs / "002_Proximus.pdf").read_text(), "a")
            self.assertEqual((docs / "003_Proximus.pdf").read_text(), "b")
            self.assertEqual(entries[2]["supporting_doc"], "legacy.pdf")
            self.assertTrue((docs / "legacy.pdf").is_file())

    def test_shared_document_follows_the_first_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp)
            (docs / "005_Proximus.pdf").write_text("a")
            entries = [
                {"number": "002", "counterparty": "Proximus", "supporting_doc": "005_Proximus.pdf"},
                {"number": "001", "counterparty": "Proximus", "supporting_doc": "005_Proximus.pdf"},
            ]

            renamed = rename_documents(entries, docs)

            self.assertEqual(renamed, {"005_Proximus.pdf": "001_Proximus.pdf"})
            self.assertEqual([entry["supporting_doc"] for entry in entries], ["001_Proximus.pdf"] * 2)
            self.assertTrue((docs / "001_Proximus.pdf").is_file())

    def test_documents_meta_follows_the_renaming(self):
        original_dir = SessionManager.get_session_dir()
        with tempfile.TemporaryDirectory() as tmp:
            SessionManager.set_session_dir(tmp)
            try:
                meta = {"categories": [], "files": {"001_A.pdf": {"note": "a"}, "002_A.pdf": {"note": "b"}}}
                write_session_json(DOCUMENTS_META_FILE, meta)

                update_documents_meta({"001_A.pdf": "002_A.pdf", "002_A.pdf": "003_A.pdf"})

                files = read_session_json(DOCUMENTS_META_FILE, {})["files"]
                self.assertEqual(files, {"002_A.pdf": {"note": "a"}, "003_A.pdf": {"note": "b"}})
            finally:
                SessionManager.set_session_dir(str(original_dir))


if __name__ == "__main__":
    unittest.main()
