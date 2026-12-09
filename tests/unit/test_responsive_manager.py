"""
Tests unitaires pour ResponsiveManager (ui/managers/responsive.py).
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from ui.managers.responsive import ResponsiveBreakpoint, ResponsiveManager


class TestResponsiveManager(unittest.TestCase):
    def test_breakpoint_detection(self):
        self.assertEqual(ResponsiveManager.get_breakpoint(800), ResponsiveBreakpoint.NARROW)
        self.assertEqual(ResponsiveManager.get_breakpoint(1000), ResponsiveBreakpoint.MEDIUM)
        self.assertEqual(ResponsiveManager.get_breakpoint(1400), ResponsiveBreakpoint.WIDE)

    def test_is_narrow_and_wide(self):
        self.assertTrue(ResponsiveManager.is_narrow(700))
        self.assertFalse(ResponsiveManager.is_narrow(1100))

        self.assertTrue(ResponsiveManager.is_wide(1350))
        self.assertFalse(ResponsiveManager.is_wide(1000))

    def test_handle_window_resize_safe(self):
        # Ne doit pas lever d'exception sur un objet None ou Dummy
        try:
            ResponsiveManager.handle_window_resize(None)
        except Exception as e:
            self.fail(f"handle_window_resize a levé une exception inattendue: {e}")


if __name__ == "__main__":
    unittest.main()
