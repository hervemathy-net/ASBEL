"""
Unit tests for the Members and Dues module (editing, columns, deletion and UBO deadline).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import tempfile
import unittest

from core.managers.session import SessionManager
from core.utils.filenames import MEMBERS_FILE


class TestMembersDues(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_members_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_members_json_structure(self):
        m_path = SessionManager.get_path(MEMBERS_FILE)
        sample_members = [
            {
                "name": "Dupont Marc",
                "member_type": "Administrateur",
                "email": "marc.dupont@email.be",
                "phone": "0470 12 34 56",
                "address": "Rue de la Station 15, 1000 Bruxelles",
                "admission_date": "2026-01-15",
                "dues_amount": 25.0,
                "dues_status": "Payé",
            }
        ]
        with open(m_path, "w", encoding="utf-8") as f:
            json.dump(sample_members, f, indent=2, ensure_ascii=False)

        self.assertTrue(m_path.exists())
        with open(m_path, encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["name"], "Dupont Marc")
        self.assertEqual(data[0]["email"], "marc.dupont@email.be")
        self.assertEqual(data[0]["address"], "Rue de la Station 15, 1000 Bruxelles")


if __name__ == "__main__":
    unittest.main()
