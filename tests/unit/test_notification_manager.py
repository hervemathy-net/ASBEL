"""
Tests unitaires pour le NotificationManager (ui/managers/notification.py).
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from ui.qt_compat import QT_AVAILABLE, QApplication
from ui.managers.notification import NotificationManager, ToastNotification

class TestNotificationManager(unittest.TestCase):

    def setUp(self):
        if QT_AVAILABLE and hasattr(QApplication, 'instance'):
            try:
                self.app = QApplication.instance() or QApplication([])
            except Exception:
                self.app = None

    def test_toast_notification_creation(self):
        if not QT_AVAILABLE:
            self.skipTest("PySide/PyQt non disponible dans cet environnement")
        toast = ToastNotification(None, "Notification de test", type_msg="success", duration_ms=1000)
        self.assertIsNotNone(toast)

if __name__ == '__main__':
    unittest.main()
