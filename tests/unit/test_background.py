import unittest

from ui.qt_compat import QApplication
from ui.utils.background import run_in_background


class TestBackground(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def _run(self, func):
        outcome = {}
        task = run_in_background(func, lambda value: outcome.update(value=value), lambda err: outcome.update(error=err))
        task.wait()
        self.app.processEvents()
        return outcome

    def test_success_is_delivered(self):
        self.assertEqual(self._run(lambda: 42), {"value": 42})

    def test_error_is_delivered(self):
        def fail():
            raise ValueError("boom")

        outcome = self._run(fail)
        self.assertNotIn("value", outcome)
        self.assertEqual(str(outcome["error"]), "boom")


if __name__ == "__main__":
    unittest.main()
