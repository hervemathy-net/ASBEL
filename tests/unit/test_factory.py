"""
Tests of the button factory: the labels given to create_button stay short in every language.
"""

import ast
import unittest
from pathlib import Path

from core.managers.i18n import TRANSLATIONS

MAX_BUTTON_LENGTH = 20
UI_DIR = Path(__file__).resolve().parents[2] / "ui"


def find_button_keys() -> dict[str, set[str]]:
    """
    Collect the translation keys passed directly to create_button in ui/.

    Returns:
        A dictionary mapping each key to the names of the files using it.
    """
    keys: dict[str, set[str]] = {}
    for path in sorted(UI_DIR.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            func = node.func
            name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
            if name != "create_button":
                continue
            label = node.args[0]
            is_translation = (
                isinstance(label, ast.Call)
                and isinstance(label.func, ast.Attribute)
                and label.func.attr == "tr"
                and label.args
                and isinstance(label.args[0], ast.Constant)
                and isinstance(label.args[0].value, str)
            )
            if is_translation:
                keys.setdefault(label.args[0].value, set()).add(path.name)
    return keys


class TestButtonLabels(unittest.TestCase):
    def test_button_keys_are_found(self):
        self.assertGreater(len(find_button_keys()), 0)

    def test_button_keys_are_declared(self):
        missing = [key for key in find_button_keys() if key not in TRANSLATIONS]
        self.assertEqual([], missing)

    def test_button_labels_are_short_in_every_language(self):
        too_long = []
        for key in find_button_keys():
            for lang, text in TRANSLATIONS.get(key, {}).items():
                if len(text) > MAX_BUTTON_LENGTH:
                    too_long.append(f"{key} [{lang}] ({len(text)}): {text}")
        self.assertEqual([], too_long)


if __name__ == "__main__":
    unittest.main()
