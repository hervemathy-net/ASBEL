"""
Unit tests for the campaigns, the unique VCS structured references and the PNG order form templates.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import tempfile
import unittest

from core.managers.session import SessionManager
from core.utils.organization import get_organization_metadata
from core.utils.structured_reference import next_structured_reference
from core.utils.validators import validate_structured_communication
from ui.utils.assets import get_asset_path


class TestCampaignsAndVCS(unittest.TestCase):
    def test_organization_metadata_reading(self):
        tmp_dir = tempfile.mkdtemp(prefix="asbel_test_meta_")
        old_dir = SessionManager._session_dir
        SessionManager._session_dir = tmp_dir

        try:
            meta_p = SessionManager.get_path("meta.json")
            with open(meta_p, "w", encoding="utf-8") as f:
                json.dump({"org_name": "ASBL École et Culture", "iban": "BE12 3456 7890 9999"}, f)

            meta = get_organization_metadata()
            self.assertEqual(meta["name"], "ASBL École et Culture")
            self.assertEqual(meta["iban"], "BE12 3456 7890 9999")
        finally:
            SessionManager._session_dir = old_dir
            import shutil

            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_global_vcs_sequencer_uniqueness_and_validity(self):
        tmp_dir = tempfile.mkdtemp(prefix="asbel_test_vcs_")
        old_dir = SessionManager._session_dir
        SessionManager._session_dir = tmp_dir

        try:
            generated_vcs = []
            for i in range(20):
                vcs = next_structured_reference(2026)
                self.assertTrue(validate_structured_communication(vcs), f"La VCS '{vcs}' doit être valide Modulo 97")
                self.assertNotIn(vcs, generated_vcs, f"La VCS '{vcs}' doit être 100% unique")
                generated_vcs.append(vcs)

            self.assertEqual(len(generated_vcs), 20)
            self.assertEqual(len(set(generated_vcs)), 20)
        finally:
            SessionManager._session_dir = old_dir
            import shutil

            shutil.rmtree(tmp_dir, ignore_errors=True)

    def test_assets_layout_png_exist(self):
        layout_1 = get_asset_path("layout_1.png")
        layout_2 = get_asset_path("layout_2.png")
        self.assertTrue(bool(layout_1 and os.path.exists(layout_1)), "layout_1.png doit exister dans les ressources")
        self.assertTrue(bool(layout_2 and os.path.exists(layout_2)), "layout_2.png doit exister dans les ressources")

    def test_campaign_csv_header_skipping_and_multi_col(self):
        csv_data = "Nom;Prénom;Classe;Email\nDupont;Jean;3A;jean.dupont@test.com\nMartin;Sophie;4B;sophie.martin@test.com\n"
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(csv_data)
            f_path = f.name

        try:

            def _is_csv_header(row_cells):
                if not row_cells:
                    return False
                combined = " ".join(str(c).lower() for c in row_cells)
                keywords = [
                    "nom",
                    "prénom",
                    "prenom",
                    "client",
                    "contact",
                    "email",
                    "adresse",
                    "rue",
                    "code",
                    "ville",
                    "societe",
                    "société",
                    "famille",
                    "id",
                    "name",
                ]
                return any(kw in combined for kw in keywords)

            recipients = []
            import csv

            with open(f_path, encoding="utf-8", errors="replace") as f:
                reader = csv.reader(f, delimiter=";")
                for idx, row in enumerate(reader):
                    if not row:
                        continue
                    cleaned_cells = [str(c).strip() for c in row if str(c).strip()]
                    if not cleaned_cells:
                        continue
                    if idx == 0 and _is_csv_header(cleaned_cells):
                        continue
                    recipient = " ".join(cleaned_cells)
                    recipients.append(recipient)

            self.assertEqual(len(recipients), 2, "La ligne d'en-tête doit être ignorée")
            self.assertEqual(recipients[0], "Dupont Jean 3A jean.dupont@test.com")
            self.assertEqual(recipients[1], "Martin Sophie 4B sophie.martin@test.com")
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

    def test_qss_input_and_button_height_alignment(self):
        from ui.managers.theme import ThemeManager

        qss = ThemeManager.get_theme_qss("light")
        self.assertIn("QLineEdit, QTextEdit {", qss)
        self.assertIn("min-height: {btn_min_h};".replace("{btn_min_h}", "34px"), qss)
        self.assertIn("QComboBox {", qss)
        self.assertIn("QSpinBox, QDoubleSpinBox {", qss)


if __name__ == "__main__":
    unittest.main()
