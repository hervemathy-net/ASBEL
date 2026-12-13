import unittest

from ui.managers.translator import TranslatorManager
from ui.qt_compat import QApplication, QLocale


class TestTranslatorManager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.previous_locale = QLocale()

    def tearDown(self):
        # Removes the installed translator, then restores the locale for the other tests
        TranslatorManager.apply_language(self.app, "en")
        QLocale.setDefault(self.previous_locale)

    def test_french_translations_are_loaded(self):
        self.assertTrue(TranslatorManager.apply_language(self.app, "fr"))
        self.assertEqual(self.app.translate("QFileDialog", "&Open"), "&Ouvrir")

    def test_english_removes_the_translator(self):
        TranslatorManager.apply_language(self.app, "fr")
        self.assertFalse(TranslatorManager.apply_language(self.app, "en"))
        self.assertEqual(self.app.translate("QFileDialog", "&Open"), "&Open")


if __name__ == "__main__":
    unittest.main()
