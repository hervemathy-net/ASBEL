"""
Tests unitaires pour le gestionnaire de configuration globale ConfigManager.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import shutil
import tempfile
import unittest
from pathlib import Path

from core.storage.config import ConfigManager


class TestConfigManager(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_cfg_")
        self.cfg_file = Path(self.tmp_dir) / "config.json"
        ConfigManager.set_config_path(str(self.cfg_file))

    def tearDown(self):
        if os.path.exists(self.tmp_dir):
            try:
                shutil.rmtree(self.tmp_dir, ignore_errors=True)
            except Exception:
                pass

    def test_default_config_loading(self):
        cfg = ConfigManager.load()
        self.assertEqual(cfg["theme"], "light")
        self.assertEqual(cfg["font_scale"], "normal")
        self.assertEqual(cfg["density"], "comfortable")
        self.assertTrue(cfg["show_legal_reminders"])

    def test_saving_and_getting_config(self):
        ConfigManager.set("theme", "dark")
        ConfigManager.set("font_scale", "large")
        ConfigManager.set("density", "compact")

        self.assertEqual(ConfigManager.get("theme"), "dark")
        self.assertEqual(ConfigManager.get("font_scale"), "large")
        self.assertEqual(ConfigManager.get("density"), "compact")

        self.assertTrue(self.cfg_file.exists())
        cfg = ConfigManager.load()
        self.assertEqual(cfg["theme"], "dark")
        self.assertEqual(cfg["font_scale"], "large")

    def test_reset_config(self):
        ConfigManager.set("theme", "contrast")
        self.assertEqual(ConfigManager.get("theme"), "contrast")
        ConfigManager.reset()
        self.assertEqual(ConfigManager.get("theme"), "light")

if __name__ == '__main__':
    unittest.main()
