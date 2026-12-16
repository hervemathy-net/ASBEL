import tempfile
import unittest
from pathlib import Path

from core.managers.journal_numbering import renumber_entries


class TestJournalNumbering(unittest.TestCase):
    def test_entries_are_sorted_and_numbered(self):
        entries = [
            {"date": "2026-03-01", "number": ""},
            {"date": "2026-01-15", "number": "009"},
        ]
        renumber_entries(entries)
        self.assertEqual([entry["date"] for entry in entries], ["2026-01-15", "2026-03-01"])
        self.assertEqual([entry["number"] for entry in entries], ["001", "002"])

    def test_documents_follow_the_new_numbers(self):
        entries = [
            {"date": "2026-03-01", "number": "001", "counterparty": "A", "supporting_doc": "001_A.pdf"},
            {"date": "2026-01-15", "number": "002", "counterparty": "B", "supporting_doc": "002_B.pdf"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp)
            (docs / "001_A.pdf").write_text("a")
            (docs / "002_B.pdf").write_text("b")

            renumber_entries(entries, docs)

            self.assertEqual(entries[0]["supporting_doc"], "001_B.pdf")
            self.assertEqual(entries[1]["supporting_doc"], "002_A.pdf")
            self.assertEqual((docs / "001_B.pdf").read_text(), "b")
            self.assertEqual((docs / "002_A.pdf").read_text(), "a")

    def test_empty_list_is_untouched(self):
        entries = []
        renumber_entries(entries)
        self.assertEqual(entries, [])


if __name__ == "__main__":
    unittest.main()
