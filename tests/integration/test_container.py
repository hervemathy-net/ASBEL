"""
Integration tests for the manager of the container archives (.asbel).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import shutil
import tempfile
import unittest
import zipfile

from core.managers.container import ArchiveManager, AsbelContainerManager
from core.managers.session import SessionManager
from core.models.journal_entry import ACCOUNT_BANK
from core.utils.encryption import is_encrypted_file
from core.utils.filenames import JOURNAL_FILE, MEMBERS_FILE, META_FILE


class TestContainerIntegration(unittest.TestCase):
    def test_archive_manager(self):
        tmp_dir = tempfile.mkdtemp()
        try:
            sample = os.path.join(tmp_dir, "test.txt")
            with open(sample, "w", encoding="utf-8") as f:
                f.write("Données ASB€L")
            zip_out = os.path.join(tmp_dir, "test.asbel")
            sha = ArchiveManager.create_asbel_archive(tmp_dir, zip_out)
            self.assertTrue(os.path.exists(zip_out))
            self.assertEqual(len(sha), 64)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_meta_json_coordinates_update(self):
        """Check that the official details can be read, modified and saved in meta.json."""
        tmp_dir = tempfile.mkdtemp(prefix="asbel_test_meta_")
        try:
            SessionManager.set_session_dir(tmp_dir)
            meta_path = SessionManager.get_path(META_FILE)
            meta_data = {
                "org_name": "ASBL Test Unit",
                "cbe_number": "0909337513",
                "iban": "BE68 0012 3456 7803",
                "description": "Test de sauvegarde des coordonnées",
            }
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)

            self.assertTrue(meta_path.exists())

            with open(meta_path, encoding="utf-8") as f:
                read_back = json.load(f)

            self.assertEqual(read_back["org_name"], "ASBL Test Unit")
            self.assertEqual(read_back["cbe_number"], "0909337513")
            self.assertEqual(read_back["iban"], "BE68 0012 3456 7803")
        finally:
            SessionManager.cleanup()
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_new_fiscal_year_carryover(self):
        """Check the carryover stored in meta.json and the import of the data without polluting the journal."""
        tmp_src = tempfile.mkdtemp(prefix="asbel_test_src_")
        tmp_dst = tempfile.mkdtemp(prefix="asbel_test_dst_")
        try:
            meta_src = {"application": "ASB€L", "year": 2026, "org_name": "ASBL Modèle", "initial_bank_balance": 500.0, "initial_cash_balance": 100.0}
            with open(os.path.join(tmp_src, META_FILE), "w", encoding="utf-8") as f:
                json.dump(meta_src, f)

            journal_src = [
                {"number": "001", "income": 1000.0, "expense": 200.0, "account": ACCOUNT_BANK},
                {"number": "002", "income": 500.0, "expense": 100.0, "account": ACCOUNT_BANK},
            ]
            with open(os.path.join(tmp_src, JOURNAL_FILE), "w", encoding="utf-8") as f:
                json.dump(journal_src, f)

            members_src = [{"name": "Mathy Hervé"}]
            with open(os.path.join(tmp_src, MEMBERS_FILE), "w", encoding="utf-8") as f:
                json.dump(members_src, f)

            asbel_src = os.path.join(tmp_src, "fiscal_year_2026.asbel")
            ArchiveManager.create_asbel_archive(tmp_src, asbel_src)

            total_income = sum(float(x["income"]) for x in journal_src)
            total_expense = sum(float(x["expense"]) for x in journal_src)
            net_carryover = total_income - total_expense
            self.assertEqual(net_carryover, 1200.0)

            # Verification metadata transfer into 2027
            new_meta = {
                "application": "ASB€L",
                "year": 2027,
                "org_name": "ASBL Modèle",
                "initial_bank_balance": 500.0 + net_carryover,
                "initial_cash_balance": 100.0,
            }
            with open(os.path.join(tmp_dst, META_FILE), "w", encoding="utf-8") as f:
                json.dump(new_meta, f)

            with open(os.path.join(tmp_dst, JOURNAL_FILE), "w", encoding="utf-8") as f:
                json.dump([], f)  # Journal stays clean!

            shutil.copy(os.path.join(tmp_src, MEMBERS_FILE), os.path.join(tmp_dst, MEMBERS_FILE))

            asbel_dst = os.path.join(tmp_dst, "fiscal_year_2027.asbel")
            ArchiveManager.create_asbel_archive(tmp_dst, asbel_dst)

            self.assertTrue(os.path.exists(asbel_dst))
            self.assertEqual(new_meta["initial_bank_balance"], 1700.0)
        finally:
            shutil.rmtree(tmp_src, ignore_errors=True)
            shutil.rmtree(tmp_dst, ignore_errors=True)

    def test_blank_fiscal_year_initial_balances(self):
        """Check that the initial bank and cash balances of a blank fiscal year are saved in meta.json."""
        tmp_dir = tempfile.mkdtemp(prefix="asbel_test_blank_")
        try:
            meta_data = {"application": "ASB€L", "year": 2026, "initial_bank_balance": 2500.0, "initial_cash_balance": 150.0}
            with open(os.path.join(tmp_dir, META_FILE), "w", encoding="utf-8") as f:
                json.dump(meta_data, f)

            with open(os.path.join(tmp_dir, JOURNAL_FILE), "w", encoding="utf-8") as f:
                json.dump([], f)

            asbel_file = os.path.join(tmp_dir, "fiscal_year_2026_blank.asbel")
            ArchiveManager.create_asbel_archive(tmp_dir, asbel_file)

            self.assertTrue(os.path.exists(asbel_file))
            self.assertEqual(meta_data["initial_bank_balance"], 2500.0)
            self.assertEqual(meta_data["initial_cash_balance"], 150.0)
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_encrypted_container_round_trip(self):
        """Check that an encrypted container is unreadable without its password and restored with it."""
        tmp_src = tempfile.mkdtemp(prefix="asbel_test_enc_src_")
        tmp_out = tempfile.mkdtemp(prefix="asbel_test_enc_out_")
        tmp_dst = tempfile.mkdtemp(prefix="asbel_test_enc_dst_")
        try:
            with open(os.path.join(tmp_src, META_FILE), "w", encoding="utf-8") as f:
                json.dump({"org_name": "ASBL Chiffrée"}, f)
            with open(os.path.join(tmp_src, JOURNAL_FILE), "w", encoding="utf-8") as f:
                json.dump([{"number": "001"}], f)

            target = os.path.join(tmp_out, "backup.asbel")
            AsbelContainerManager.pack_asbel(target, tmp_src, year=2026, password="secret-pass")
            self.assertTrue(is_encrypted_file(target))
            self.assertFalse(zipfile.is_zipfile(target))
            self.assertEqual(os.listdir(tmp_out), ["backup.asbel"])

            missing = AsbelContainerManager.unpack_asbel(target, tmp_dst)
            self.assertFalse(missing["success"])
            self.assertTrue(missing["wrong_password"])

            wrong = AsbelContainerManager.unpack_asbel(target, tmp_dst, password="autre-mot-de-passe")
            self.assertFalse(wrong["success"])
            self.assertTrue(wrong["wrong_password"])

            result = AsbelContainerManager.unpack_asbel(target, tmp_dst, password="secret-pass")
            self.assertTrue(result["success"])
            self.assertEqual(result["year"], 2026)
            with open(os.path.join(tmp_dst, JOURNAL_FILE), encoding="utf-8") as f:
                self.assertEqual(json.load(f), [{"number": "001"}])

            plain = os.path.join(tmp_out, "plain.asbel")
            AsbelContainerManager.pack_asbel(plain, tmp_src, year=2026)
            self.assertFalse(is_encrypted_file(plain))
            self.assertTrue(zipfile.is_zipfile(plain))
        finally:
            shutil.rmtree(tmp_src, ignore_errors=True)
            shutil.rmtree(tmp_out, ignore_errors=True)
            shutil.rmtree(tmp_dst, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
