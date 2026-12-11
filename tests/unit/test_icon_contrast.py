import unittest

from ui.managers.theme import ThemeManager


class TestIconContrast(unittest.TestCase):
    def test_light_color_on_light_background_is_darkened(self):
        self.assertEqual(ThemeManager.ensure_contrast("#ffffff", "#ffffff"), "#0f172a")
        self.assertEqual(ThemeManager.ensure_contrast("#ffffff", "#f1f5f9"), "#0f172a")

    def test_dark_color_on_dark_background_is_lightened(self):
        self.assertEqual(ThemeManager.ensure_contrast("#0f172a", "#0f172a"), "#ffffff")
        self.assertEqual(ThemeManager.ensure_contrast("#059669", "#334155"), "#ffffff")

    def test_sufficient_contrast_is_kept(self):
        self.assertEqual(ThemeManager.ensure_contrast("#059669", "#ffffff"), "#059669")

    def test_invalid_color_is_returned_unchanged(self):
        self.assertEqual(ThemeManager.ensure_contrast("not-a-color", "#ffffff"), "not-a-color")

    def test_button_background_follows_role(self):
        colors = ThemeManager.get_theme_colors("light")
        self.assertEqual(ThemeManager.get_button_background("cancel", "light"), colors["cancel_bg"])
        self.assertEqual(ThemeManager.get_button_background("unknown", "light"), colors["secondary_bg"])
