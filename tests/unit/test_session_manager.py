"""
Tests unitaires pour SessionManager (Backups automatiques et Logs)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest

from core.managers.session import SessionManager


class TestSessionManager(unittest.TestCase):
    def test_session_dir(self):
        s_dir = SessionManager.get_session_dir()
        self.assertTrue(s_dir.exists())

    def test_automatic_backup(self):
        with tempfile.NamedTemporaryFile(suffix=".asbel", delete=False) as tmp:
            tmp.write(b"dummy container data")
            tmp_path = tmp.name

        try:
            bak = SessionManager.create_automatic_backup(tmp_path)
            self.assertIsNotNone(bak)
            self.assertTrue(bak.exists())
            self.assertTrue(bak.name.endswith(".asbel.bak"))
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
            bak_path = tmp_path + ".bak"
            if os.path.exists(bak_path):
                os.remove(bak_path)


if __name__ == "__main__":
    unittest.main()
