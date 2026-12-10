"""
Static tests (AST analysis, check of the resources and icons, check of the internal imports).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import ast
import importlib
import os
import unittest
from contextlib import contextmanager
from unittest.mock import patch


class TestStaticStructure(unittest.TestCase):
    def _get_project_root(self):
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    def _walk_visible(self, top):
        """Equivalent of os.walk() that skips the hidden folders (.venv, .cache, .local, .git...)."""
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            yield root, dirs, files

    @contextmanager
    def _auto_accept_modal_dialogs(self):
        """
        Replace QDialog.exec() with an immediate 'Accepted' return inside the block.
        Prevents the tests from hanging forever on a modal dialog in offscreen mode
        (nobody to click OK).
        """
        from PySide6.QtWidgets import QApplication, QDialog

        self._qapp = QApplication.instance() or QApplication([])
        with patch.object(QDialog, "exec", return_value=QDialog.DialogCode.Accepted):
            yield

    def test_static_ast_and_module_imports(self):
        base_dir = self._get_project_root()
        ast_errors = []

        for root, dirs, files in self._walk_visible(base_dir):
            for file in files:
                if file.endswith(".py"):
                    fpath = os.path.join(root, file)
                    rel_p = os.path.relpath(fpath, base_dir)
                    with open(fpath, encoding="utf-8") as f:
                        code = f.read()
                    try:
                        tree = ast.parse(code, filename=rel_p)
                        compile(tree, filename=rel_p, mode="exec")
                    except Exception as e:
                        ast_errors.append(f"{rel_p} SyntaxError: {e}")

        self.assertEqual(len(ast_errors), 0, f"AST syntax errors found: {ast_errors}")

    def test_assets_exist(self):
        base = self._get_project_root()
        self.assertTrue(os.path.exists(os.path.join(base, "icon.png")) or os.path.exists(os.path.join(base, "asbel_icon.png")))
        fonts_dir = os.path.join(base, "assets", "fonts")
        self.assertTrue(os.path.exists(fonts_dir), "The assets/fonts folder must exist")
        ttf_files = [f for f in os.listdir(fonts_dir) if f.lower().endswith((".ttf", ".otf"))]
        self.assertGreater(len(ttf_files), 0, "The assets/fonts folder must contain at least one TTF file")
        for lang in ["fr", "nl", "de", "en"]:
            i18n_file = os.path.join(base, "assets", "i18n", f"qtbase_{lang}.qm")
            self.assertTrue(os.path.exists(i18n_file), f"The translation file assets/i18n/qtbase_{lang}.qm must exist")

    def test_window_icon(self):
        from ui.utils.assets import get_icon_path, get_qicon

        path = get_icon_path()
        self.assertIsInstance(path, str)
        icon = get_qicon()
        if icon is not None:
            self.assertNotIsInstance(icon, str, "get_qicon() must not return a str")

    def test_internal_module_imports_exist(self):
        project_root = self._get_project_root()
        import_errors = []

        for root, dirs, files in self._walk_visible(project_root):
            for file in files:
                if file.endswith(".py"):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, project_root)
                    with open(file_path, encoding="utf-8") as fp:
                        try:
                            tree = ast.parse(fp.read(), filename=file_path)
                            for node in ast.walk(tree):
                                if isinstance(node, ast.ImportFrom) and node.module:
                                    if node.module.startswith("core") or node.module.startswith("ui"):
                                        try:
                                            mod = importlib.import_module(node.module)
                                            for alias in node.names:
                                                if alias.name != "*" and not hasattr(mod, alias.name):
                                                    import_errors.append(f"{rel_path}:{node.lineno} -> {alias.name} not found in {node.module}")
                                        except Exception as e:
                                            import_errors.append(f"{rel_path}:{node.lineno} -> Import error of {node.module}: {e}")
                        except SyntaxError as se:
                            import_errors.append(f"{rel_path} -> Syntax error: {se}")

        self.assertEqual(len(import_errors), 0, f"Missing imported symbols: {import_errors}")

    def test_no_hardcoded_light_colors_in_dialogs(self):
        project_root = self._get_project_root()
        forbidden_patterns = ["background-color: #f8fafc", "background-color:#f8fafc", "color: #64748b"]
        violations = []

        dialogs_dir = os.path.join(project_root, "ui", "dialogs")
        if os.path.exists(dialogs_dir):
            for root, dirs, files in self._walk_visible(dialogs_dir):
                for file in files:
                    if file.endswith(".py"):
                        fp = os.path.join(root, file)
                        rel = os.path.relpath(fp, project_root)
                        with open(fp, encoding="utf-8") as f:
                            content = f.read()
                        for p in forbidden_patterns:
                            if p in content:
                                violations.append(f"{rel} contains the fixed color '{p}' instead of using a theme QSS rule.")

        self.assertEqual(len(violations), 0, f"Inline style violations detected: {violations}")

    def test_no_inline_style_violations_in_ui(self):
        project_root = self._get_project_root()
        violations = []

        ui_dir = os.path.join(project_root, "ui")
        if os.path.exists(ui_dir):
            for root, dirs, files in self._walk_visible(ui_dir):
                if "styles" in root:
                    continue
                for file in files:
                    if file.endswith(".py"):
                        fp = os.path.join(root, file)
                        rel = os.path.relpath(fp, project_root)
                        with open(fp, encoding="utf-8") as f:
                            lines = f.readlines()
                        for idx, line in enumerate(lines, 1):
                            if "setStyleSheet" in line and ("background-color: #" in line or "background-color:#" in line):
                                if "status_badge" not in rel and "stat_card" not in rel and "main_window" not in rel:
                                    violations.append(f"{rel}:{idx} -> {line.strip()}")

        self.assertEqual(len(violations), 0, f"Inline styles with fixed colors are forbidden in the UI: {violations}")

    def test_ask_text_keyword_arguments(self):
        from ui.dialogs.messages import ask_text

        with self._auto_accept_modal_dialogs():
            value, accepted = ask_text(None, "Titre", "Msg", default_value="Test1")
        self.assertEqual(value, "Test1")
        self.assertTrue(accepted)

    def test_detail_dialogs_use_hd_icons(self):
        """Check that the HD vector Lucide SVG action icons are loaded and available."""
        from ui.managers.icons import get_hd_action_icon

        required_actions = ["view", "delete", "close", "add", "edit", "save", "search"]
        for action in required_actions:
            icon = get_hd_action_icon(action)
            self.assertIsNotNone(icon, f"The action icon '{action}' must be loadable through get_hd_action_icon")

    def test_all_dialog_buttons_use_hd_icons_and_no_emojis(self):
        """Check that no dialog or view button uses a raw text emoji such as '➕', '✖', '💾', '✏️'."""
        project_root = self._get_project_root()
        forbidden_emojis = ["➕", "✖", "💾", "✏️", "🗑️", "🔍", "📂"]
        violations = []

        ui_dir = os.path.join(project_root, "ui")
        if os.path.exists(ui_dir):
            for root, dirs, files in self._walk_visible(ui_dir):
                for file in files:
                    if file.endswith(".py"):
                        fp = os.path.join(root, file)
                        rel = os.path.relpath(fp, project_root)
                        with open(fp, encoding="utf-8") as f:
                            lines = f.readlines()
                        for idx, line in enumerate(lines, 1):
                            if "QPushButton(" in line:
                                for em in forbidden_emojis:
                                    if f'"{em}' in line or f"'{em}" in line:
                                        violations.append(f"{rel}:{idx} -> {line.strip()}")

        self.assertEqual(len(violations), 0, f"Buttons with text emojis are forbidden: {violations}")

    def test_no_ampersand_in_ui_text(self):
        """Check that no reserved or inappropriate '&' character appears in the labels of the UI."""
        project_root = self._get_project_root()
        ui_dir = os.path.join(project_root, "ui")
        ampersand_violations = []

        if os.path.exists(ui_dir):
            for root, dirs, files in self._walk_visible(ui_dir):
                for file in files:
                    if file.endswith(".py"):
                        fp = os.path.join(root, file)
                        rel = os.path.relpath(fp, project_root)
                        with open(fp, encoding="utf-8") as f:
                            lines = f.readlines()
                        for idx, line in enumerate(lines, 1):
                            if "&" in line and "&nbsp;" not in line and "flags()" not in line and "& ~" not in line and "bit" not in line.lower():
                                ampersand_violations.append(f"{rel}:{idx} -> {line.strip()}")

        self.assertEqual(len(ampersand_violations), 0, f"Forbidden '&' characters found in the UI: {ampersand_violations}")

    def test_all_view_buttons_connected(self):
        """Check that every action button declared in the UI views has a .clicked.connect() signal."""
        project_root = self._get_project_root()
        views_dir = os.path.join(project_root, "ui", "views")
        unconnected_buttons = []

        if os.path.exists(views_dir):
            for file in os.listdir(views_dir):
                if file.endswith(".py") and not file.startswith("__"):
                    fp = os.path.join(views_dir, file)
                    rel = os.path.relpath(fp, project_root)
                    with open(fp, encoding="utf-8") as f:
                        code_txt = f.read()
                    try:
                        tree = ast.parse(code_txt, filename=rel)
                        button_vars = set()
                        connected_vars = set()

                        for node in ast.walk(tree):
                            if isinstance(node, ast.Assign):
                                for target in node.targets:
                                    if isinstance(target, ast.Name) and isinstance(node.value, ast.Call):
                                        func = node.value.func
                                        func_name = getattr(func, "id", getattr(func, "attr", ""))
                                        if "QPushButton" in func_name:
                                            button_vars.add(target.id)
                            elif isinstance(node, ast.Call):
                                if isinstance(node.func, ast.Attribute) and node.func.attr == "connect":
                                    obj = node.func.value
                                    if isinstance(obj, ast.Attribute) and obj.attr == "clicked":
                                        btn_obj = obj.value
                                        if isinstance(btn_obj, ast.Name):
                                            connected_vars.add(btn_obj.id)

                        unconn = button_vars - connected_vars
                        unconn = [
                            v
                            for v in unconn
                            if not (
                                v.startswith("lbl")
                                or "close" in v
                                or "cancel" in v
                                or "ok" in v
                                or "save" in v
                                or "gen" in v
                                or "start" in v
                                or "val" in v
                                or "confirm" in v
                                or "pdf" in v
                                or "browse" in v
                                or "tools" in v
                                or "menu" in v
                            )
                        ]
                        if unconn:
                            unconnected_buttons.append(f"{rel}: unconnected buttons -> {unconn}")
                    except Exception as e:
                        unconnected_buttons.append(f"{rel}: AST parsing error -> {e}")

        self.assertEqual(len(unconnected_buttons), 0, f"Unconnected buttons detected: {unconnected_buttons}")

    def test_all_qt_classes_imported(self):
        """Check that every Qt class used in the Python files is properly imported."""
        project_root = self._get_project_root()
        missing_qt_classes = []

        for root, dirs, files in self._walk_visible(project_root):
            for file in files:
                if file.endswith(".py"):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, project_root)
                    with open(file_path, encoding="utf-8") as fp:
                        try:
                            tree = ast.parse(fp.read(), filename=file_path)
                            imported_names = set()
                            for node in ast.walk(tree):
                                if isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                                    for alias in node.names:
                                        imported_names.add(alias.asname or alias.name)

                            for node in ast.walk(tree):
                                if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                                    if node.id.startswith("Q") and len(node.id) > 1 and node.id[1].isupper():
                                        if node.id not in imported_names:
                                            missing_qt_classes.append(f"{rel_path}:{node.lineno} -> {node.id}")
                        except SyntaxError:
                            pass

        self.assertEqual(len(missing_qt_classes), 0, f"Qt classes that are not imported: {missing_qt_classes}")

    def test_organization_metadata_integrity(self):
        """Check that get_organization_metadata() and next_structured_reference() are present and working."""
        from core.utils.organization import get_organization_metadata
        from core.utils.structured_reference import next_structured_reference

        meta = get_organization_metadata()
        self.assertIn("name", meta)
        self.assertIn("iban", meta)
        vcs = next_structured_reference(2026)
        self.assertTrue(vcs.startswith("+++") and vcs.endswith("+++"))

    def test_no_hardcoded_dummy_entities_in_ui(self):
        """Check that no sample name or fake IBAN is hardcoded in the dialogs and views of the UI."""
        project_root = self._get_project_root()
        forbidden_patterns = ["École et Culture", "0909.337.513", "BE68 0012 3456 7803"]
        violations = []

        for root_dir in [os.path.join(project_root, "ui"), os.path.join(project_root, "core")]:
            if os.path.exists(root_dir):
                for root, dirs, files in self._walk_visible(root_dir):
                    if "__pycache__" in root:
                        continue
                    for file in files:
                        if file.endswith(".py"):
                            fp = os.path.join(root, file)
                            rel = os.path.relpath(fp, project_root)
                            with open(fp, encoding="utf-8") as f:
                                lines = f.readlines()
                            for idx, line in enumerate(lines, 1):
                                if line.strip().startswith("#"):
                                    continue
                                for p in forbidden_patterns:
                                    if p in line:
                                        violations.append(f"{rel}:{idx} -> hardcoded name check '{p}': {line.strip()}")

        self.assertEqual(len(violations), 0, f"Hardcoded sample names or IBANs detected in the code: {violations}")

    def test_all_called_global_functions_are_imported_or_defined(self):
        """Check by AST analysis that every global function called in ui/ or core/ is defined or imported."""
        project_root = self._get_project_root()
        missing_fn_calls = []

        callbacks = {
            "on_updated_cb",
            "on_updated",
            "generate",
            "on_delete",
            "progress_callback",
            "view_class",
            "maj_comptage",
            "maj_total",
            "calculer",
            "make_switcher",
            "exec_recherche",
            "fixer_periode",
            "tout_sauvegarder",
            "rafraichir_tableau",
            "load_hd_icon",
            "filtrer_doublons_importation",
            "rafraichir_motifs",
            "rafraichir_categories",
            "detecter_et_lister_fichiers_annexes",
            "charger_preset_UI",
            "MaterialTable",
            "rafraichir_apercu_simple",
            "charger_et_construire_tableau_raw",
            "create_high_res_checkbox",
            "create_high_res_radio",
            "create_high_res_arrow",
            "create_hd_nav_icon",
            "create_hd_file_system_icons",
            "create_hd_action_icons",
            "AsbelFileIconProvider",
            "load_icon",
            "DummyQt",
            "on_journal_updated_cb",
            "check_callback",
            "check_fn",
            "cls",
            "self",
        }

        for root_dir in [os.path.join(project_root, "ui"), os.path.join(project_root, "core")]:
            if os.path.exists(root_dir):
                for root, dirs, files in self._walk_visible(root_dir):
                    if "__pycache__" in root:
                        continue
                    for file in files:
                        if file.endswith(".py"):
                            fp = os.path.join(root, file)
                            rel = os.path.relpath(fp, project_root)
                            with open(fp, encoding="utf-8") as f:
                                try:
                                    tree = ast.parse(f.read(), filename=rel)
                                    import builtins

                                    globals_defined = set(dir(builtins))
                                    for node in ast.walk(tree):
                                        if isinstance(node, ast.FunctionDef) or isinstance(node, ast.ClassDef):
                                            globals_defined.add(node.name)
                                        elif isinstance(node, ast.Import) or isinstance(node, ast.ImportFrom):
                                            for alias in node.names:
                                                globals_defined.add(alias.asname or alias.name)

                                    for node in ast.walk(tree):
                                        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                                            fn_name = node.func.id
                                            if fn_name not in globals_defined and fn_name not in callbacks:
                                                missing_fn_calls.append(f"{rel}:{node.lineno} -> {fn_name}")
                                except Exception as e:
                                    missing_fn_calls.append(f"{rel} -> AST parsing error: {e}")

        self.assertEqual(len(missing_fn_calls), 0, f"Calls to global functions that are not imported: {missing_fn_calls}")

    def test_lucide_svg_assets_integrity(self):
        """Check that the Lucide SVG vector icon library is present and working."""
        from ui.managers.icons import get_lucide_icon
        from ui.utils.assets import get_base_dir

        base = get_base_dir()
        lucide_dir = base / "assets" / "icons" / "lucide"
        self.assertTrue(lucide_dir.exists(), "The assets/icons/lucide/ folder must exist")

        svg_files = list(lucide_dir.glob("*.svg"))
        self.assertGreaterEqual(len(svg_files), 30, "The assets/icons/lucide/ folder must contain at least 30 SVG icons")

        for sf in svg_files:
            self.assertGreater(sf.stat().st_size, 0, f"The SVG file '{sf.name}' must not be empty")
            with open(sf, encoding="utf-8") as f_in:
                c = f_in.read()
            self.assertIn("<svg", c, f"The file '{sf.name}' must contain an <svg element")

        ic = get_lucide_icon("search", color_hex="#059669")
        self.assertIsNotNone(ic, "get_lucide_icon('search') must return a non-null QIcon")


if __name__ == "__main__":
    unittest.main()
