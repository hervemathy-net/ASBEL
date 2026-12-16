"""
Unit tests for BankParserManager (core/managers/bank_parser.py)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from decimal import Decimal

from core.managers.bank_parser import DATE_FORMAT_DMY_DASH, DATE_FORMAT_DMY_SLASH, DATE_FORMAT_YMD_DASH, BankParserManager
from core.managers.i18n import I18nManager
from core.models.journal_entry import JournalEntry


class TestBankParserManager(unittest.TestCase):
    def test_default_presets(self):
        presets = BankParserManager.load_import_presets()
        self.assertIn("beobank", presets)
        self.assertIn("belfius", presets)
        self.assertIn("ing_belgium", presets)
        self.assertIn("bnp_paribas_fortis", presets)
        self.assertIn("kbc_cbc", presets)

    def test_presets_use_language_independent_codes(self):
        date_formats = {DATE_FORMAT_DMY_SLASH, DATE_FORMAT_YMD_DASH, DATE_FORMAT_DMY_DASH}
        for code, preset in BankParserManager.DEFAULT_IMPORT_PRESETS.items():
            self.assertIn(preset["date_format"], date_formats)
            key = f"ip_preset_{code}"
            self.assertNotEqual(I18nManager.tr(key), key, f"Missing label for the preset {code}")

    def test_preset_label(self):
        self.assertEqual(BankParserManager.get_preset_label("beobank"), "Beobank CSV")
        self.assertEqual(BankParserManager.get_preset_label("unknown_code"), "unknown_code")

    def test_date_normalization(self):
        d1 = BankParserManager.normalize_date("15/04/2026")
        self.assertEqual(d1, "2026-04-15")

        d2 = BankParserManager.normalize_date("2026-04-15")
        self.assertEqual(d2, "2026-04-15")

        d3 = BankParserManager.normalize_date("15-04-2026", DATE_FORMAT_DMY_DASH)
        self.assertEqual(d3, "2026-04-15")

    def test_auto_detect_config(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="iso-8859-1") as f:
            f.write("Date;Date de valeur;Débit;Crédit;Libellé;Solde;Motif\n")
            f.write("05/02/2026;05/02/2026;12,50;;Supermarché Delhaize;1245,80;Achat fournitures\n")
            f_path = f.name

        try:
            cfg = BankParserManager.auto_detect_config(f_path)
            self.assertIsNotNone(cfg)
            self.assertEqual(cfg["col_date"], 1)
            self.assertEqual(cfg["col_debit"], 3)
            self.assertEqual(cfg["col_credit"], 4)
            self.assertEqual(cfg["col_counterparty"], 5)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_parse_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("Date;Montant;Tiers;Motif\n")
            f.write("10/03/2026;150,00;Famille Martin;Cotisation membre 2026\n")
            f.write("12/03/2026;-45,50;Proximus;Abonnement internet\n")
            f_path = f.name

        try:
            ops = BankParserManager.parse_file(f_path)
            self.assertEqual(len(ops), 2)

            op1 = ops[0]
            self.assertIsInstance(op1, JournalEntry)
            self.assertEqual(op1.date, "2026-03-10")
            self.assertEqual(op1.counterparty, "Famille Martin")
            self.assertTrue(op1.is_income)
            self.assertEqual(op1.income, Decimal("150.00"))
            self.assertEqual(op1.pcmn_code, "700000")

            op2 = ops[1]
            self.assertIsInstance(op2, JournalEntry)
            self.assertEqual(op2.date, "2026-03-12")
            self.assertEqual(op2.counterparty, "Proximus")
            self.assertFalse(op2.is_income)
            self.assertEqual(op2.expense, Decimal("45.50"))
            self.assertEqual(op2.pcmn_code, "614000")
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def _parse_statement(self, rows, col_balance=5):
        """Parse a statement made of the given rows (Date;Montant;Tiers;Motif;Solde) with an explicit preset."""
        preset = {
            "delimiter": ";",
            "start_line": 2,
            "date_format": DATE_FORMAT_DMY_SLASH,
            "encoding": "utf-8",
            "amount_mode": "single",
            "col_date": 1,
            "col_amount": 2,
            "col_counterparty": 3,
            "col_reason": 4,
            "col_balance": col_balance,
            "col_debit": 0,
            "col_credit": 0,
        }
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write("Date;Montant;Tiers;Motif;Solde\n")
            f.write("\n".join(rows) + "\n")
            path = f.name
        self.addCleanup(os.unlink, path)
        return BankParserManager.parse_file(path, preset)

    CONSISTENT_ROWS = (
        "10/03/2026;100,00;A;x;1100,00",
        "11/03/2026;-20,00;B;x;1080,00",
        "12/03/2026;-30,00;C;x;1050,00",
    )

    # The operation of -50.00 between B and C is missing from the file
    BROKEN_ROWS = (
        "10/03/2026;100,00;A;x;1100,00",
        "11/03/2026;-20,00;B;x;1080,00",
        "12/03/2026;-30,00;C;x;1000,00",
        "13/03/2026;10,00;D;x;1010,00",
    )

    def test_consistent_balances_have_no_gap(self):
        for rows in (self.CONSISTENT_ROWS, self.CONSISTENT_ROWS[::-1]):
            entries = self._parse_statement(rows)
            self.assertTrue(all(entry.balance_gap == Decimal("0.00") for entry in entries))
            self.assertEqual(BankParserManager.get_closing_balance(entries), ("2026-03-12", Decimal("1050.00")))

    def test_broken_chain_flags_a_single_line(self):
        for rows in (self.BROKEN_ROWS, self.BROKEN_ROWS[::-1]):
            entries = self._parse_statement(rows)
            gaps = {entry.counterparty: entry.balance_gap for entry in entries}
            self.assertEqual(
                gaps,
                {"A": Decimal("0.00"), "B": Decimal("0.00"), "C": Decimal("-50.00"), "D": Decimal("0.00")},
            )

    def test_missing_balance_is_none(self):
        entries = self._parse_statement(self.CONSISTENT_ROWS, col_balance=0)
        self.assertTrue(all(entry.balance is None for entry in entries))
        self.assertTrue(all(entry.balance_gap == Decimal("0.00") for entry in entries))
        self.assertIsNone(BankParserManager.get_closing_balance(entries))

    def test_several_operations_of_a_day_follow_the_balances(self):
        # Newest day first, but the operations of the 11th are listed oldest first
        newest_first = (
            "12/03/2026;-25,00;C;x;1050,00",
            "11/03/2026;-20,00;B1;x;1080,00",
            "11/03/2026;-5,00;B2;x;1075,00",
            "10/03/2026;100,00;A;x;1100,00",
        )
        # Oldest day first, but the operations of the 11th are listed newest first
        oldest_first = (
            "10/03/2026;100,00;A;x;1100,00",
            "11/03/2026;-5,00;B2;x;1075,00",
            "11/03/2026;-20,00;B1;x;1080,00",
            "12/03/2026;-25,00;C;x;1050,00",
        )
        for rows in (newest_first, oldest_first):
            entries = self._parse_statement(rows)
            self.assertTrue(all(entry.balance_gap == Decimal("0.00") for entry in entries))
            self.assertEqual(BankParserManager.get_closing_balance(entries), ("2026-03-12", Decimal("1050.00")))

    def test_closing_balance_is_the_last_of_the_last_day(self):
        rows = (
            "10/03/2026;100,00;A;x;1100,00",
            "11/03/2026;-5,00;B2;x;1075,00",
            "11/03/2026;-20,00;B1;x;1080,00",
        )
        entries = self._parse_statement(rows)
        self.assertEqual(BankParserManager.get_closing_balance(entries), ("2026-03-11", Decimal("1075.00")))

    def test_gap_is_still_flagged_inside_a_day(self):
        # The operation of -50.00 is missing between B1 and B2
        rows = (
            "10/03/2026;100,00;A;x;1100,00",
            "11/03/2026;-20,00;B1;x;1080,00",
            "11/03/2026;-5,00;B2;x;1025,00",
        )
        entries = self._parse_statement(rows)
        gaps = {entry.counterparty: entry.balance_gap for entry in entries}
        self.assertEqual(gaps, {"A": Decimal("0.00"), "B1": Decimal("0.00"), "B2": Decimal("-50.00")})

    def test_opening_index_is_the_oldest_line(self):
        for rows in (self.CONSISTENT_ROWS, self.CONSISTENT_ROWS[::-1]):
            entries = self._parse_statement(rows)
            self.assertEqual(entries[BankParserManager.get_opening_index(entries)].counterparty, "A")
        self.assertIsNone(BankParserManager.get_opening_index([]))

    def test_entry_serialization_keeps_missing_balance(self):
        data = JournalEntry(date="2026-03-10", income=Decimal("5.00")).to_dict()
        self.assertIsNone(data["balance"])
        self.assertEqual(data["balance_gap"], 0.0)

        restored = JournalEntry.from_dict({**data, "balance_gap": -50.0})
        self.assertIsNone(restored.balance)
        self.assertEqual(restored.balance_gap, Decimal("-50.00"))


if __name__ == "__main__":
    unittest.main()
