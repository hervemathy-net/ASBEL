"""
Documents Archive View — ASB€L v0.7.64
Archiving of the documents of the fiscal year, with categories, filtering and drag and drop.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import hashlib
import os
import shutil

from core.managers.container import AsbelContainerManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR, DOCUMENTS_META_FILE
from core.utils.session_files import read_session_json, write_session_json
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_supporting_document
from ui.dialogs.document_dialogs import assign_category, manage_categories
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.managers.theme import ThemeManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon
from ui.utils.background import run_in_background

DEFAULT_CATEGORIES = ["Pièces Justificatives", "Statuts et Moniteur", "Extraits Bancaires", "Membres et Cotisations", "Rapports et Annexes", "Documents Divers"]


def _log_ignored(err):
    """Log an ignored incident without ever raising an exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans documents_archive_view.py: {err}")


HASHED_FILES_LIMIT = 8
HASH_CHUNK_SIZE = 1024 * 1024  # 1 MiB


def _hash_files(paths: list) -> list[tuple[str, str]]:
    """
    Compute the SHA-256 digest of each file, reading it by chunks.

    Args:
        paths: Files to hash.

    Returns:
        ``(file name, hexadecimal digest)`` pairs; unreadable files are skipped.
    """
    digests = []
    for path in paths:
        try:
            digest = hashlib.sha256()
            with open(path, "rb") as file:
                for chunk in iter(lambda file=file: file.read(HASH_CHUNK_SIZE), b""):
                    digest.update(chunk)
            digests.append((path.name, digest.hexdigest()))
        except Exception as err:
            _log_ignored(err)
    return digests


class DocumentsArchiveView(BaseResponsiveView):
    """Archive of the documents of the fiscal year: filing by category, hashing and external backup."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.files = []
        self.meta_data = {"categories": list(DEFAULT_CATEGORIES), "files": {}}
        self.filtered_files = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Documents et Archives d'Exercice")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        subtitle = QLabel("<b>Classement des Pièces, Catégories et Conteneurs .asbel :</b>")
        actions_layout.addWidget(subtitle)

        btn_attach = create_button(I18nManager.tr("attach_doc"), role="secondary", icon="add")
        btn_categories = create_button(I18nManager.tr("manage_categories"), role="secondary", icon="edit")
        btn_save = create_button(I18nManager.tr("save_exercise"), role="secondary", icon="save")
        btn_fingerprint = create_button(I18nManager.tr("sha256_fingerprint"), role="secondary", icon="fingerprint")
        btn_backup = create_button(I18nManager.tr("cloud_backup"), role="secondary", icon="cloud")
        btn_delete = create_button(I18nManager.tr("delete"), role="secondary", icon="delete")

        btn_attach.clicked.connect(self._attach_document_action)
        btn_categories.clicked.connect(self._manage_categories_action)
        btn_save.clicked.connect(self._save_fiscal_year_action)
        btn_fingerprint.clicked.connect(self._sha256_action)
        btn_backup.clicked.connect(self._external_backup_action)
        btn_delete.clicked.connect(self._delete_selected_action)

        grid = ResponsiveGrid([btn_attach, btn_categories, btn_save, btn_fingerprint, btn_backup, btn_delete], actions_frame)
        actions_layout.addWidget(grid)
        self.content_layout.addWidget(actions_frame)
        self.actions_frame = actions_frame

        # Filter bar on the category
        filter_frame = QFrame()
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(4, 2, 4, 2)
        filter_layout.setSpacing(8)

        filter_label = QLabel("<b>Filtrer par Catégorie :</b>")
        self.combo_filter = QComboBox()
        self.combo_filter.currentIndexChanged.connect(self._apply_category_filter)

        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.combo_filter, 1)
        self.content_layout.addWidget(filter_frame)

        self.mat_tbl = MaterialTable(["Fichier / Pièce", "Date d'ajout", "Catégorie", "Description / Note", "Taille", "Statut Conteneur"])
        self.mat_tbl.set_file_drop_callback(self._on_files_dropped)
        table_widget = self.mat_tbl.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _load_meta(self):
        """Load the filing information (categories and per-file data) of the session, if any."""
        data = read_session_json(DOCUMENTS_META_FILE)
        if isinstance(data, dict):
            categories = data.get("categories", [])
            for default_category in DEFAULT_CATEGORIES:
                if default_category not in categories:
                    categories.append(default_category)
            data["categories"] = categories
            self.meta_data = data

    def _save_meta(self):
        write_session_json(DOCUMENTS_META_FILE, self.meta_data)

    def _on_cell_double_clicked(self, row, col):
        source = self.filtered_files if self.filtered_files else self.files
        if not source or row < 0 or row >= len(source):
            return
        file_path = source[row]

        # Double click on the category column (2) opens the category editor
        if col == 2:
            self._assign_category_dialog(file_path)
            return

        show_supporting_document(self, file_path.name)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _on_files_dropped(self, file_paths):
        if not require_fiscal_year(self, "Ajout de document par glisser-déposer"):
            return

        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        docs_dir.mkdir(parents=True, exist_ok=True)
        added_count = 0

        for source in file_paths:
            if os.path.exists(source) and os.path.isfile(source):
                target = docs_dir / os.path.basename(source)
                try:
                    shutil.copy(source, target)
                    today = datetime.date.today().strftime("%Y-%m-%d")
                    files_dict = self.meta_data.get("files", {})
                    files_dict[target.name] = {"category": "Documents Divers", "date": today, "note": "Ajouté par glisser-déposer"}
                    self.meta_data["files"] = files_dict
                    added_count += 1
                except Exception as err:
                    _log_ignored(err)

        if added_count > 0:
            self._save_meta()
            self.refresh_data()
            show_message(self, "Glisser-Déposer", f"<b>{added_count} fichier(s) archivé(s) avec succès !</b>", "success")

    def _attach_document_action(self):
        if not require_fiscal_year(self, "Ajout d'un document aux archives"):
            return

        source = ask_file_path(self, "Joindre un document", "Tous les fichiers (*.pdf *.png *.jpg *.jpeg *.csv *.json *.asbel)", mode="open")
        if source and os.path.exists(source):
            docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
            docs_dir.mkdir(parents=True, exist_ok=True)
            target = docs_dir / os.path.basename(source)
            try:
                shutil.copy(source, target)
                self._assign_category_dialog(target, is_new=True)
            except Exception as err:
                show_message(self, "Erreur", f"Erreur lors de l'archivage : {err}", "error")

    def _categories(self) -> list:
        """Return the (mutable) list of the filing categories of the fiscal year."""
        categories = self.meta_data.get("categories")
        if not isinstance(categories, list) or not categories:
            categories = list(DEFAULT_CATEGORIES)
            self.meta_data["categories"] = categories
        return categories

    def _assign_category_dialog(self, file_path, is_new=False):
        if not require_fiscal_year(self, "Classification du document"):
            return
        assign_category(self, file_path, self._categories(), is_new=is_new, on_updated=lambda: (self._save_meta(), self.refresh_data()))

    def _manage_categories_action(self):
        if not require_fiscal_year(self, "Gestion des catégories"):
            return
        manage_categories(self, self._categories(), on_updated=lambda: (self._save_meta(), self.refresh_data()))

    def _save_fiscal_year_action(self):
        main_window = self.window()
        if main_window and hasattr(main_window, "save_fiscal_year"):
            main_window.save_fiscal_year()

    def _sha256_action(self):
        if not self.files:
            show_message(self, "Empreinte SHA-256", "Aucun document archivé pour calculer l'empreinte.", "info")
            return

        paths = self.files[:HASHED_FILES_LIMIT]
        total = len(self.files)
        self.actions_frame.setEnabled(False)
        run_in_background(lambda: _hash_files(paths), lambda digests: self._show_digests(digests, total), self._fail_task)

    def _show_digests(self, digests, total):
        """Show the digests computed in the background; ``total`` is the number of archived documents."""
        self.actions_frame.setEnabled(True)

        # The fingerprints are shown in the embedded monospace font (Hack).
        mono_style = f"font-family:'{ThemeManager.get_mono_font_family()}'; font-size:11px;"

        hashes_text = "<b>Empreintes Cryptographiques SHA-256 des Documents :</b><br><br>"
        for name, digest in digests:
            hashes_text += f'• <b>{name} :</b><br><span style="{mono_style}">{digest}</span><br><br>'
        if total > HASHED_FILES_LIMIT:
            hashes_text += f"<i>Seuls les {HASHED_FILES_LIMIT} premiers documents sur {total} sont affichés.</i>"

        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L — Empreinte Cryptographique SHA-256")
        dlg.resize(620, 420)
        apply_window_icon(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Empreinte SHA-256 Certifiée</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        lbl_body = QLabel(hashes_text)
        lbl_body.setWordWrap(True)
        lay.addWidget(lbl_body)

        btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.accept)
        lay.addWidget(btn_close)

        dlg.exec()

    def _external_backup_action(self):
        year = getattr(self.window(), "active_year", 2026)
        target_path = ask_file_path(
            self,
            "Sélectionner l'emplacement de la sauvegarde externe (.asbel)",
            "Conteneurs d'exercice ASB€L (*.asbel *.zip)",
            mode="save",
            default_name=f"sauvegarde_exercice_{year}.asbel",
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".asbel") and not target_path.lower().endswith(".zip"):
            target_path += ".asbel"

        session_dir = SessionManager.get_session_dir()
        self.actions_frame.setEnabled(False)
        run_in_background(
            lambda: AsbelContainerManager.pack_asbel(target_path, str(session_dir), year=year),
            lambda _path: self._finish_backup(target_path),
            self._fail_task,
        )

    def _finish_backup(self, target_path):
        """Re-enable the actions and confirm that the external backup was written."""
        self.actions_frame.setEnabled(True)
        show_message(
            self,
            "Sauvegarde Externe",
            f"<b>Sauvegarde externe du conteneur d'exercice créée avec succès !</b><br><br><b>Emplacement :</b><br>{target_path}",
            "success",
        )

    def _fail_task(self, err):
        """Re-enable the actions and report the failure of a background operation."""
        self.actions_frame.setEnabled(True)
        show_message(self, "Erreur", f"L'opération a échoué : {err}", "error")

    def _delete_selected_action(self):
        if not self.files:
            show_message(self, "Suppression", "Aucun document archivé à supprimer.", "info")
            return

        table_widget = self.mat_tbl.get_widget(self.container)
        current_row = table_widget.currentRow() if table_widget else -1

        source = self.filtered_files if self.filtered_files else self.files

        if 0 <= current_row < len(source):
            file_path = source[current_row]
            answer = QMessageBox.question(
                self,
                "ASB€L — Confirmation de Suppression",
                f"<b>Voulez-vous supprimer définitivement le document archivé :</b><br><br>• {file_path.name} ?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                try:
                    if file_path.exists():
                        file_path.unlink()
                    files_dict = self.meta_data.get("files", {})
                    if file_path.name in files_dict:
                        del files_dict[file_path.name]
                        self.meta_data["files"] = files_dict
                        self._save_meta()
                    self.refresh_data()
                    show_message(self, "Suppression", "Le document a été supprimé de l'archive.", "success")
                except Exception as err:
                    show_message(self, "Erreur", f"Impossible de supprimer le fichier : {err}", "error")
        else:
            show_message(self, "Sélection Requise", "Veuillez cliquer sur un document dans le tableau pour le sélectionner avant de supprimer.", "info")

    def _apply_category_filter(self):
        selected_category = self.combo_filter.currentText()
        if not selected_category or selected_category == "Toutes les catégories":
            self.filtered_files = []
            self._fill_table(self.files)
            return

        files_dict = self.meta_data.get("files", {})
        filtered = []
        for file_path in self.files:
            file_meta = files_dict.get(file_path.name, {})
            if file_meta.get("category", "Documents Divers") == selected_category:
                filtered.append(file_path)

        self.filtered_files = filtered
        self._fill_table(filtered)

    def _fill_table(self, files_list):
        """Fill the table with the given files and their filing information."""
        files_dict = self.meta_data.get("files", {})
        if files_list:
            rows = []
            for file_path in files_list:
                size_kb = file_path.stat().st_size / 1024.0
                file_meta = files_dict.get(file_path.name, {})
                rows.append(
                    [
                        TableManager.format_cell_item(file_path.name),
                        TableManager.format_cell_item(file_meta.get("date", "2026-01-01"), align="center"),
                        TableManager.format_cell_item(file_meta.get("category", "Documents Divers")),
                        TableManager.format_cell_item(file_meta.get("note", "Pièce justificative / Document archivé")),
                        TableManager.format_cell_item(f"{size_kb:.1f} Ko", align="right"),
                        TableManager.format_status_item("Archivé .asbel", align="center"),
                    ]
                )
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun document dans cette catégorie.")

    def refresh_data(self):
        """Reload the metadata and the list of archived documents, then refill the table."""
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("documents"))
        self._load_meta()

        categories = self.meta_data.get("categories", DEFAULT_CATEGORIES)
        current_filter = self.combo_filter.currentText()
        self.combo_filter.blockSignals(True)
        self.combo_filter.clear()
        self.combo_filter.addItem("Toutes les catégories")
        self.combo_filter.addItems(categories)
        if current_filter in categories or current_filter == "Toutes les catégories":
            self.combo_filter.setCurrentText(current_filter)
        self.combo_filter.blockSignals(False)

        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        self.files = list(docs_dir.glob("*")) if docs_dir.exists() else []

        if current_filter and current_filter != "Toutes les catégories":
            self._apply_category_filter()
        else:
            self.filtered_files = []
            self._fill_table(self.files)
