"""
Tests unitaires pour le sous-système centralisé d'icônes IconManager (ui/utils/icons.py).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.utils.icons import (
    IconKey,
    IconManager,
    get_hd_action_icon,
    get_lucide_icon,
)


class TestIconManager(unittest.TestCase):

    def setUp(self):
        IconManager.clear_cache()

    def test_icon_keys_defined(self):
        self.assertEqual(IconKey.SAVE, "save")
        self.assertEqual(IconKey.DELETE, "trash-2")
        self.assertEqual(IconKey.ADD, "plus")
        self.assertEqual(IconKey.FOLDER, "folder")

    def test_icon_manager_rendering_and_caching(self):
        ic1 = IconManager.get_icon(IconKey.SAVE, color_hex="#2563eb", size=24)
        self.assertIsNotNone(ic1, "L'icône 'save' doit pouvoir être rendue")
        
        # Test cache hit
        ic2 = IconManager.get_icon(IconKey.SAVE, color_hex="#2563eb", size=24)
        self.assertIs(ic1, ic2, "IconManager doit réutiliser la même instance QIcon depuis le cache mémoire")

    def test_helper_functions(self):
        ic_hd = get_hd_action_icon("add")
        self.assertIsNotNone(ic_hd, "get_hd_action_icon('add') doit renvoyer un QIcon")

        ic_lucide = get_lucide_icon("rocket", color_hex="#059669")
        self.assertIsNotNone(ic_lucide, "get_lucide_icon('rocket') doit renvoyer un QIcon")

if __name__ == '__main__':
    unittest.main()
