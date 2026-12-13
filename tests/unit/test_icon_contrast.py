import unittest

from ui.managers.factory import create_button, set_button_role
from ui.managers.icons import adjust_icon, get_icon, get_icon_color
from ui.managers.theme import ThemeManager
from ui.qt_compat import QPushButton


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

    @staticmethod
    def _button_icon_color(button):
        icon = button.icon()
        return get_icon_color(icon.pixmap(icon.availableSizes()[0]))

    def test_icon_of_primary_button_becomes_white(self):
        button = QPushButton("OK")
        button.setObjectName("primaryBtn")
        button.setIcon(get_icon("add", color_hex="#059669"))
        self.assertTrue(adjust_icon(button))
        self.assertEqual(self._button_icon_color(button), "#ffffff")
        self.assertFalse(adjust_icon(button))

    def test_icon_of_cancel_button_is_made_readable(self):
        button = QPushButton("Annuler")
        button.setObjectName("cancelBtn")
        background = ThemeManager.get_button_background("cancel")
        button.setIcon(get_icon("close", color_hex=background))
        self.assertTrue(adjust_icon(button))
        self.assertGreaterEqual(ThemeManager.get_contrast_ratio(self._button_icon_color(button), background), 3.0)

    def test_button_with_custom_name_is_left_untouched(self):
        button = QPushButton("Menu")
        button.setObjectName("sidebarNavBtn")
        button.setIcon(get_icon("add", color_hex="#ffffff"))
        self.assertFalse(adjust_icon(button))

    def test_button_background_follows_role(self):
        colors = ThemeManager.get_theme_colors("light")
        self.assertEqual(ThemeManager.get_button_background("cancel", "light"), colors["cancel_bg"])
        self.assertEqual(ThemeManager.get_button_background("unknown", "light"), colors["secondary_bg"])

    def test_created_primary_button_has_white_icon(self):
        button = create_button("Valider", role="primary", icon="add")
        self.assertEqual(button.objectName(), "primaryBtn")
        self.assertEqual(self._button_icon_color(button), "#ffffff")

    def test_set_button_role_restyles_and_recolors_icon(self):
        button = QPushButton("Valider")
        button.setIcon(get_icon("add", color_hex="#059669"))
        set_button_role(button, "primary")
        self.assertEqual(button.objectName(), "primaryBtn")
        self.assertEqual(self._button_icon_color(button), "#ffffff")
