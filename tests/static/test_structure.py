"""
Tests statiques (Analyse AST, vérification des ressources et icônes, vérification des imports internes).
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
        """Équivalent de os.walk() qui ignore les répertoires cachés (.venv, .cache, .local, .git...)."""
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            yield root, dirs, files

    @contextmanager
    def _auto_accept_modal_dialogs(self):
        """
        Remplace QDialog.exec() par un retour immédiat 'Accepted' pendant le bloc.
        Évite que les tests restent bloqués indéfiniment sur une boîte de dialogue modale
        en mode offscreen (aucun utilisateur pour cliquer sur OK).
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

        self.assertEqual(len(ast_errors), 0, f"Erreurs de syntaxe AST trouvées : {ast_errors}")

    def test_assets_exist(self):
        base = self._get_project_root()
        self.assertTrue(os.path.exists(os.path.join(base, "icon.png")) or os.path.exists(os.path.join(base, "asbel_icon.png")))
        fonts_dir = os.path.join(base, "assets", "fonts")
        self.assertTrue(os.path.exists(fonts_dir), "Le dossier assets/fonts doit exister")
        ttf_files = [f for f in os.listdir(fonts_dir) if f.lower().endswith((".ttf", ".otf"))]
        self.assertGreater(len(ttf_files), 0, "Le dossier assets/fonts doit contenir au moins un fichier TTF")
        for lang in ["fr", "nl", "de", "en"]:
            i18n_file = os.path.join(base, "assets", "i18n", f"qtbase_{lang}.qm")
            self.assertTrue(os.path.exists(i18n_file), f"Le fichier de traduction assets/i18n/qtbase_{lang}.qm doit exister")

    def test_window_icon(self):
        from ui.utils.assets import get_icon_path, get_qicon

        path = get_icon_path()
        self.assertIsInstance(path, str)
        icon = get_qicon()
        if icon is not None:
            self.assertNotIsInstance(icon, str, "get_qicon() ne doit pas renvoyer une chaîne str")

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
                                                    import_errors.append(f"{rel_path}:{node.lineno} -> {alias.name} introuvable dans {node.module}")
                                        except Exception as e:
                                            import_errors.append(f"{rel_path}:{node.lineno} -> Erreur d'import de {node.module}: {e}")
                        except SyntaxError as se:
                            import_errors.append(f"{rel_path} -> Erreur de syntaxe: {se}")

        self.assertEqual(len(import_errors), 0, f"Symboles importés manquants : {import_errors}")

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
                                violations.append(f"{rel} contient la couleur fixe '{p}' au lieu d'utiliser une règle QSS de thème.")

        self.assertEqual(len(violations), 0, f"Violations de styles en ligne détectées: {violations}")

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

        self.assertEqual(len(violations), 0, f"Styles en ligne interdits avec couleurs fixes dans UI: {violations}")

    def test_saisir_texte_asbel_keyword_arguments(self):
        from ui.dialogs.messages import demander_texte_asbel, saisir_texte_asbel

        with self._auto_accept_modal_dialogs():
            val1, ok1 = saisir_texte_asbel(None, "Titre", "Msg", default_text="Test1")
            val2, ok2 = demander_texte_asbel(None, "Titre", "Msg", valeur_defaut="Test2")
        self.assertEqual(val1, "Test1")
        self.assertTrue(ok1)
        self.assertEqual(val2, "Test2")
        self.assertTrue(ok2)

    def test_detail_dialogs_use_hd_icons(self):
        """Vérifie que les icônes d'action HD vectorielles Lucide SVG sont bien chargées et disponibles."""
        from ui.utils.assets import get_base_dir, get_hd_action_icon

        base_dir = get_base_dir()
        lucide_dir = base_dir / "assets" / "icons" / "lucide"

        required_actions = ["view", "delete", "close", "add", "edit", "save", "search"]
        for action in required_actions:
            icon = get_hd_action_icon(action)
            self.assertIsNotNone(icon, f"L'icône d'action '{action}' doit pouvoir être chargée via get_hd_action_icon")

    def test_all_dialog_buttons_use_hd_icons_and_no_emojis(self):
        """Vérifie qu'aucun bouton de dialogue/vue n'utilise d'émoji texte brut comme '➕', '✖', '💾', '✏️'."""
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

        self.assertEqual(len(violations), 0, f"Boutons avec émojis texte interdits détectés : {violations}")

    def test_no_ampersand_in_ui_text(self):
        """Vérifie qu'aucun caractère '&' réservé ou inapproprié ne figure dans les libellés de l'interface UI."""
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

        self.assertEqual(len(ampersand_violations), 0, f"Caractères '&' interdits trouvés dans l'UI : {ampersand_violations}")

    def test_all_view_buttons_connected(self):
        """Vérifie que tous les boutons d'action déclarés dans les vues UI possèdent un signal .clicked.connect()"""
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
                            unconnected_buttons.append(f"{rel}: boutons non connectés -> {unconn}")
                    except Exception as e:
                        unconnected_buttons.append(f"{rel}: erreur de parsing AST -> {e}")

        self.assertEqual(len(unconnected_buttons), 0, f"Boutons non connectés détectés : {unconnected_buttons}")

    def test_all_qt_classes_imported(self):
        """Vérifie que toutes les classes Qt utilisées dans les fichiers Python sont dûment importées."""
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

        self.assertEqual(len(missing_qt_classes), 0, f"Classes Qt non importées détectées : {missing_qt_classes}")

    def test_asbl_metadata_helper_integrity(self):
        """Vérifie que get_asbl_metadata() et generer_prochaine_vcs_asbel() sont présents et opérationnels."""
        from core.utils.helpers import generer_prochaine_vcs_asbel, get_asbl_metadata

        meta = get_asbl_metadata()
        self.assertIn("nom", meta)
        self.assertIn("iban", meta)
        vcs = generer_prochaine_vcs_asbel(2026)
        self.assertTrue(vcs.startswith("+++") and vcs.endswith("+++"))

    def test_no_hardcoded_dummy_entities_in_ui(self):
        """Vérifie qu'aucune dénomination ou IBAN fictif d'exemple n'est codé en dur dans les dialogues et vues UI."""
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
                                        violations.append(f"{rel}:{idx} -> contôle de dénomination en dur '{p}' : {line.strip()}")

        self.assertEqual(len(violations), 0, f"Dénominations/IBAN fictifs en dur détectés dans le code : {violations}")

    def test_all_called_global_functions_are_imported_or_defined(self):
        """Vérifie par analyse AST que toute fonction globale appelée dans ui/ ou core/ est déclarée ou importée."""
        project_root = self._get_project_root()
        missing_fn_calls = []

        callbacks = {
            "on_updated_cb",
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
                                    missing_fn_calls.append(f"{rel} -> Erreur de parsing AST: {e}")

        self.assertEqual(len(missing_fn_calls), 0, f"Appels de fonctions globales non importées détectés : {missing_fn_calls}")

    def test_lucide_svg_assets_integrity(self):
        """Vérifie que la bibliothèque d'icônes vectorielles Lucide SVG est présente et fonctionnelle."""
        from ui.utils.assets import get_base_dir, get_lucide_icon

        base = get_base_dir()
        lucide_dir = base / "assets" / "icons" / "lucide"
        self.assertTrue(lucide_dir.exists(), "Le dossier assets/icons/lucide/ doit exister")

        svg_files = list(lucide_dir.glob("*.svg"))
        self.assertGreaterEqual(len(svg_files), 30, "Le dossier assets/icons/lucide/ doit contenir au moins 30 icônes SVG")

        for sf in svg_files:
            self.assertGreater(sf.stat().st_size, 0, f"Le fichier SVG '{sf.name}' ne doit pas être vide")
            with open(sf, encoding="utf-8") as f_in:
                c = f_in.read()
            self.assertIn("<svg", c, f"Le fichier '{sf.name}' doit contenir un élément <svg")

        ic = get_lucide_icon("search", color_hex="#059669")
        self.assertIsNotNone(ic, "get_lucide_icon('search') doit retourner un QIcon non nul")


if __name__ == "__main__":
    unittest.main()
