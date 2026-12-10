"""
Unit tests for the configuration, the session and the regulatory calculators.
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import tempfile
import unittest
from pathlib import Path

from core.calculators.regulatory import (
    DepreciationCalculator,
    HeritageTaxCalculator,
    VATCalculator,
    VolunteerExpenseCalculator,
)
from core.managers.config import ConfigManager
from core.managers.session import SessionManager


class TestCoreManagers(unittest.TestCase):
    def test_config_manager(self):
        tmp_cfg = tempfile.mktemp(suffix=".json")
        ConfigManager.set_config_path(tmp_cfg)
        cfg = ConfigManager.load()
        self.assertEqual(cfg["theme"], "light")
        ConfigManager.set("theme", "dark")
        self.assertEqual(ConfigManager.get("theme"), "dark")
        if os.path.exists(tmp_cfg):
            os.remove(tmp_cfg)

    def test_session_manager(self):
        tmp_dir = tempfile.mkdtemp(prefix="test_sess_")
        SessionManager.set_session_dir(tmp_dir)
        s_path = SessionManager.get_path("test.json")
        self.assertEqual(s_path, Path(tmp_dir) / "test.json")
        SessionManager.cleanup()
        self.assertFalse(os.path.exists(tmp_dir))

    def test_regulatory_calculators(self):
        vat_res = VATCalculator.check_threshold(10000.0)
        self.assertFalse(vat_res["exceeded"])

        tax_res = HeritageTaxCalculator.calculate_tax(100000.0)
        self.assertEqual(tax_res["tax_due"], 75.0)

        vol_res = VolunteerExpenseCalculator.validate_allowance(30.0, 500.0)
        self.assertTrue(vol_res["compliant"])

        dep_val = DepreciationCalculator.linear_annual(1000.0, 5)
        self.assertEqual(dep_val, 200.0)


if __name__ == "__main__":
    unittest.main()
