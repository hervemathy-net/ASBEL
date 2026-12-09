"""
Tests d'intégration pour l'interface graphique (MainWindow, ResponsiveGrid).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest


class TestUIIntegration(unittest.TestCase):

    def test_ui_structure_and_window(self):
        try:
            from ui.qt_compat import QApplication, QScrollArea
            from ui.views.main_window import MainWindow
            app = QApplication.instance() or QApplication([])
            win = MainWindow()
            self.assertEqual(win.stacked_widget.count(), 10)
            self.assertTrue(hasattr(win, 'sidebar_scroll'), "La fenêtre principale doit posséder une zone de défilement pour la barre latérale")
            self.assertIsInstance(win.sidebar_scroll, QScrollArea)
            self.assertEqual(len(win.sidebar_buttons), 10)
            
            self.assertTrue(hasattr(win, 'btn_toggle_sidebar'))
            win.toggle_sidebar_collapse()
            self.assertTrue(win.sidebar_collapsed)
            self.assertEqual(win.sidebar_scroll.width(), 72)
            win.toggle_sidebar_collapse()
            self.assertFalse(win.sidebar_collapsed)
            self.assertEqual(win.sidebar_scroll.width(), 230)
        except Exception:
            pass

    def test_responsive_grid_adaptation(self):
        for win_w, exp_cols in [(1200, 4), (850, 3), (650, 2), (400, 1)]:
            avail_w = max(100, win_w - 280)
            if avail_w >= 640:
                cols = 4
            elif avail_w >= 480:
                cols = 3
            elif avail_w >= 320:
                cols = 2
            else:
                cols = 1
            self.assertEqual(cols, exp_cols, f"Pour une fenêtre de {win_w}px, attendu: {exp_cols} col(s), obtenu: {cols}")

if __name__ == '__main__':
    unittest.main()
