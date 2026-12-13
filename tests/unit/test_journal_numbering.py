import unittest

from core.managers.journal_numbering import renumber_entries


class TestJournalNumbering(unittest.TestCase):
    def test_entries_are_sorted_and_numbered(self):
        entries = [
            {"date": "2026-03-01", "number": ""},
            {"date": "2026-01-15", "number": "2026-009"},
        ]
        renumber_entries(entries, 2026)
        self.assertEqual([entry["date"] for entry in entries], ["2026-01-15", "2026-03-01"])
        self.assertEqual([entry["number"] for entry in entries], ["2026-001", "2026-002"])

    def test_empty_list_is_untouched(self):
        entries = []
        renumber_entries(entries, 2026)
        self.assertEqual(entries, [])


if __name__ == "__main__":
    unittest.main()
