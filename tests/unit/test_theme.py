"""
Tests unitaires poussés pour le gestionnaire de thèmes visuels (Thèmes Clair, Sombre, Haute Lisibilité et Icônes HD).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
import unittest

from ui.managers.theme import ThemeManager


class TestThemeManager(unittest.TestCase):
    def test_theme_qss_generation(self):
        for t_name in ["light", "dark", "contrast"]:
            qss = ThemeManager.get_theme_qss(t_name)
            self.assertTrue(len(qss) > 1000, f"QSS vide pour le thème {t_name}")
            self.assertIn("QComboBox QAbstractItemView", qss, f"QComboBox manque dans {t_name}")
            self.assertIn("QCheckBox::indicator", qss, f"QCheckBox manque dans {t_name}")
            self.assertIn("QRadioButton::indicator", qss, f"QRadioButton manque dans {t_name}")
            self.assertIn("QSpinBox::down-button", qss, f"QSpinBox manque dans {t_name}")
            self.assertIn("QFrame#statCard", qss, f"StatCard manque dans {t_name}")
            self.assertIn("QPushButton#secondaryBtn", qss, f"secondaryBtn manque dans {t_name}")
            self.assertIn("QPushButton#sidebarToggleBtn", qss, f"sidebarToggleBtn manque dans {t_name}")
            self.assertIn("QPushButton#primaryBtn", qss, f"primaryBtn manque dans {t_name}")
            self.assertIn("QPushButton#cancelBtn", qss, f"cancelBtn manque dans {t_name}")

    def test_button_selector_order_in_qss(self):
        qss = ThemeManager.get_theme_qss("light")
        generic_pos = qss.find("QPushButton {")
        primary_pos = qss.find("QPushButton#primaryBtn {")
        self.assertGreater(generic_pos, 0, "QPushButton générique doit être présent")
        self.assertGreater(primary_pos, 0, "QPushButton#primaryBtn doit être présent")
        self.assertLess(generic_pos, primary_pos, "QPushButton générique doit précéder QPushButton#primaryBtn dans le QSS pour éviter l'écrasement de couleur")

    def test_icon_assets_generation(self):
        icons_dir = ThemeManager.ensure_icon_assets()
        self.assertTrue(os.path.exists(icons_dir), "Le dossier assets/icons doit exister")

        expected_icons = [
            "chk_off_light.svg",
            "chk_hover_light.svg",
            "chk_on_light.svg",
            "chk_off_dark.svg",
            "chk_hover_dark.svg",
            "chk_on_dark.svg",
            "rad_off_light.svg",
            "rad_hover_light.svg",
            "rad_on_light.svg",
            "rad_off_dark.svg",
            "rad_hover_dark.svg",
            "rad_on_dark.svg",
            "arrow_down_light.svg",
            "arrow_up_light.svg",
            "arrow_left_light.svg",
            "arrow_right_light.svg",
            "arrow_down_dark.svg",
            "arrow_up_dark.svg",
            "arrow_left_dark.svg",
            "arrow_right_dark.svg",
        ]

        for icon in expected_icons:
            fpath = os.path.join(icons_dir, icon)
            self.assertTrue(os.path.exists(fpath), f"L'icône {icon} doit exister sur le disque")
            self.assertGreater(os.path.getsize(fpath), 10, f"L'icône {icon} ne doit pas être vide")

    def test_apply_theme_palette(self):
        try:
            from ui.qt_compat import QT_AVAILABLE, QApplication

            if QT_AVAILABLE and hasattr(QApplication, "instance"):
                app = QApplication.instance()
                for t_name in ["light", "dark", "contrast"]:
                    ThemeManager.apply_theme_palette(app, t_name)
        except Exception as e:
            self.fail(f"apply_theme_palette a levé une exception unexpected: {e}")


if __name__ == "__main__":
    unittest.main()
