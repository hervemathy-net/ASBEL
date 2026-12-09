"""
Documents Archive View — ASB€L v0.7.64
Gestion et Archivage des Documents avec Système de Catégories, Filtrage et Glisser-Déposer.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import hashlib
import json
import os
import shutil

from core.managers.i18n import I18nManager
from core.utils.helpers import (
    SessionManager,
    afficher_piece_justificative,
    check_exercise_or_prompt,
)
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.document_dialogs import (
    affecter_categorie_dialog,
    gerer_categories_dialog,
)
from ui.dialogs.messages import (
    afficher_message_asbel,
    demander_fichier_asbel,
)
from ui.managers import TableManager, ThemeManager
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)
from ui.utils.assets import appliquer_icone, get_hd_action_icon

DEFAULT_CATEGORIES = ["Pièces Justificatives", "Statuts et Moniteur", "Extraits Bancaires", "Membres et Cotisations", "Rapports et Annexes", "Documents Divers"]


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans documents_archive_view.py: {err}")


class DocumentsArchiveView(BaseResponsiveView):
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

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        lbl_sub = QLabel("<b>Classement des Pièces, Catégories et Conteneurs .asbel :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = QPushButton(I18nManager.tr("attach_doc"))
        b1.setObjectName("secondaryBtn")
        icon_b1 = get_hd_action_icon("add")
        if icon_b1:
            b1.setIcon(icon_b1)
        b2 = QPushButton(I18nManager.tr("manage_categories"))
        b2.setObjectName("secondaryBtn")
        icon_b2 = get_hd_action_icon("edit")
        if icon_b2:
            b2.setIcon(icon_b2)
        b3 = QPushButton(I18nManager.tr("save_exercise"))
        b3.setObjectName("secondaryBtn")
        icon_b3 = get_hd_action_icon("save")
        if icon_b3:
            b3.setIcon(icon_b3)
        b4 = QPushButton(I18nManager.tr("sha256_fingerprint"))
        b4.setObjectName("secondaryBtn")
        icon_b4 = get_hd_action_icon("fingerprint")
        if icon_b4:
            b4.setIcon(icon_b4)
        b5 = QPushButton(I18nManager.tr("cloud_backup"))
        b5.setObjectName("secondaryBtn")
        icon_b5 = get_hd_action_icon("cloud")
        if icon_b5:
            b5.setIcon(icon_b5)
        b6 = QPushButton(I18nManager.tr("delete"))
        b6.setObjectName("secondaryBtn")
        icon_b6 = get_hd_action_icon("delete")
        if icon_b6:
            b6.setIcon(icon_b6)

        b1.clicked.connect(self._joindre_piece_action)
        b2.clicked.connect(self._gerer_categories_action)
        b3.clicked.connect(self._sauvegarder_exercice_action)
        b4.clicked.connect(self._calculer_sha256_action)
        b5.clicked.connect(self._sauvegarder_cloud_action)
        b6.clicked.connect(self._supprimer_document_action)

        grid = ResponsiveGrid([b1, b2, b3, b4, b5, b6], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        # Barre de filtrage par Catégorie
        filter_frame = QFrame()
        filter_lay = QHBoxLayout(filter_frame)
        filter_lay.setContentsMargins(4, 2, 4, 2)
        filter_lay.setSpacing(8)

        lbl_f = QLabel("<b>Filtrer par Catégorie :</b>")
        self.combo_filter = QComboBox()
        self.combo_filter.currentIndexChanged.connect(self._appliquer_filtre_categorie)

        filter_lay.addWidget(lbl_f)
        filter_lay.addWidget(self.combo_filter, 1)
        self.content_layout.addWidget(filter_frame)

        self.mat_tbl = MaterialTable(["Fichier / Pièce", "Date d'ajout", "Catégorie", "Description / Note", "Taille", "Statut Conteneur"])
        self.mat_tbl.set_file_drop_callback(self._on_files_dropped)
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _charger_meta(self):
        meta_p = SessionManager.get_path("documents_meta.json")
        if meta_p.exists():
            try:
                with open(meta_p, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        cats = data.get("categories", [])
                        for dc in DEFAULT_CATEGORIES:
                            if dc not in cats:
                                cats.append(dc)
                        data["categories"] = cats
                        self.meta_data = data
            except Exception as err:
                _log_ignored(err)

    def _sauvegarder_meta(self):
        meta_p = SessionManager.get_path("documents_meta.json")
        try:
            with open(meta_p, "w", encoding="utf-8") as f:
                json.dump(self.meta_data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            _log_ignored(err)

    def _on_cell_double_clicked(self, row, col):
        data_src = self.filtered_files if self.filtered_files else self.files
        if not data_src or row < 0 or row >= len(data_src):
            return
        fpath = data_src[row]

        # Double clic sur la colonne Catégorie (colonne 2) ouvre la modification de catégorie
        if col == 2:
            self._affecter_categorie_dialog(fpath)
            return

        afficher_piece_justificative(self, fpath.name)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _on_files_dropped(self, file_paths):
        if not check_exercise_or_prompt(self, "Ajout de document par glisser-déposer"):
            return

        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        added_count = 0

        for sel in file_paths:
            if os.path.exists(sel) and os.path.isfile(sel):
                target = doc_dir / os.path.basename(sel)
                try:
                    shutil.copy(sel, target)
                    fname = target.name
                    now_str = datetime.date.today().strftime("%Y-%m-%d")
                    files_dict = self.meta_data.get("files", {})
                    files_dict[fname] = {"category": "Documents Divers", "date": now_str, "note": "Ajouté par glisser-déposer"}
                    self.meta_data["files"] = files_dict
                    added_count += 1
                except Exception as err:
                    _log_ignored(err)

        if added_count > 0:
            self._sauvegarder_meta()
            self.refresh_data()
            afficher_message_asbel(self, "Glisser-Déposer", f"<b>{added_count} fichier(s) archivé(s) avec succès !</b>", "success")

    def _joindre_piece_action(self):
        if not check_exercise_or_prompt(self, "Ajout d'un document aux archives"):
            return

        sel = demander_fichier_asbel(self, "Joindre un document", "Tous les fichiers (*.pdf *.png *.jpg *.jpeg *.csv *.json *.asbel)", mode="open")
        if sel and os.path.exists(sel):
            doc_dir = SessionManager.get_path("documents")
            doc_dir.mkdir(parents=True, exist_ok=True)
            target = doc_dir / os.path.basename(sel)
            try:
                shutil.copy(sel, target)
                self._affecter_categorie_dialog(target, is_new=True)
            except Exception as e:
                afficher_message_asbel(self, "Erreur", f"Erreur lors de l'archivage : {e}", "error")

    def _categories(self) -> list:
        """Liste (mutable) des catégories de classement de l'exercice."""
        cats = self.meta_data.get("categories")
        if not isinstance(cats, list) or not cats:
            cats = list(DEFAULT_CATEGORIES)
            self.meta_data["categories"] = cats
        return cats

    def _affecter_categorie_dialog(self, fpath, is_new=False):
        if not check_exercise_or_prompt(self, "Classification du document"):
            return
        affecter_categorie_dialog(self, fpath, self._categories(), is_new=is_new, on_updated_cb=lambda: (self._sauvegarder_meta(), self.refresh_data()))

    def _gerer_categories_action(self):
        if not check_exercise_or_prompt(self, "Gestion des catégories"):
            return
        gerer_categories_dialog(self, self._categories(), on_updated_cb=lambda: (self._sauvegarder_meta(), self.refresh_data()))

    def _sauvegarder_exercice_action(self):
        main_win = self.window()
        if main_win and hasattr(main_win, "enregistrer_exercice"):
            main_win.enregistrer_exercice()

    def _calculer_sha256_action(self):
        if not self.files:
            afficher_message_asbel(self, "Empreinte SHA-256", "Aucun document archivé pour calculer l'empreinte.", "info")
            return

        # Les empreintes s'affichent dans la police à chasse fixe embarquée (Hack).
        mono_style = f"font-family:'{ThemeManager.get_mono_font_family()}'; font-size:11px;"

        hashes_txt = "<b>Empreintes Cryptographiques SHA-256 des Documents :</b><br><br>"
        for fpath in self.files[:8]:
            try:
                with open(fpath, "rb") as f:
                    h = hashlib.sha256(f.read()).hexdigest()
                hashes_txt += f'• <b>{fpath.name} :</b><br><span style="{mono_style}">{h}</span><br><br>'
            except Exception as err:
                _log_ignored(err)

        dlg = QDialog(self)
        dlg.setWindowTitle("ASB€L — Empreinte Cryptographique SHA-256")
        dlg.resize(620, 420)
        appliquer_icone(dlg)

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)

        hdr = QLabel("<b>Empreinte SHA-256 Certifiée</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        lbl_body = QLabel(hashes_txt)
        lbl_body.setWordWrap(True)
        lay.addWidget(lbl_body)

        btn_close = QPushButton(I18nManager.tr("close"))
        btn_close.setObjectName("cancelBtn")
        icon_btn_close = get_hd_action_icon("close")
        if icon_btn_close:
            btn_close.setIcon(icon_btn_close)
        btn_close.clicked.connect(dlg.accept)
        lay.addWidget(btn_close)

        dlg.exec()

    def _sauvegarder_cloud_action(self):
        target_path = demander_fichier_asbel(
            self,
            "Sélectionner l'emplacement de la sauvegarde externe (.asbel)",
            "Conteneurs d'exercice ASB€L (*.asbel *.zip)",
            mode="save",
            default_name="sauvegarde_exercice_2026.asbel",
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".asbel") and not target_path.lower().endswith(".zip"):
            target_path += ".asbel"

        from core.storage.container import AsbelContainerManager

        s_dir = SessionManager.get_session_dir()
        AsbelContainerManager.pack_asbel(target_path, str(s_dir), annee=2026)
        afficher_message_asbel(
            self,
            "Sauvegarde Externe",
            f"<b>Sauvegarde externe du conteneur d'exercice créée avec succès !</b><br><br><b>Emplacement :</b><br>{target_path}",
            "success",
        )

    def _supprimer_document_action(self):
        if not self.files:
            afficher_message_asbel(self, "Suppression", "Aucun document archivé à supprimer.", "info")
            return

        tbl_w = self.mat_tbl.get_widget(self.container)
        cur_row = tbl_w.currentRow() if tbl_w else -1

        data_src = self.filtered_files if self.filtered_files else self.files

        if cur_row >= 0 and cur_row < len(data_src):
            fpath = data_src[cur_row]
            rep = QMessageBox.question(
                self,
                "ASB€L — Confirmation de Suppression",
                f"<b>Voulez-vous supprimer définitivement le document archivé :</b><br><br>• {fpath.name} ?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if rep == QMessageBox.Yes:
                try:
                    if fpath.exists():
                        fpath.unlink()
                    files_dict = self.meta_data.get("files", {})
                    if fpath.name in files_dict:
                        del files_dict[fpath.name]
                        self.meta_data["files"] = files_dict
                        self._sauvegarder_meta()
                    self.refresh_data()
                    afficher_message_asbel(self, "Suppression", "Le document a été supprimé de l'archive.", "success")
                except Exception as e:
                    afficher_message_asbel(self, "Erreur", f"Impossible de supprimer le fichier : {e}", "error")
        else:
            afficher_message_asbel(
                self, "Sélection Requise", "Veuillez cliquer sur un document dans le tableau pour le sélectionner avant de supprimer.", "info"
            )

    def _appliquer_filtre_categorie(self):
        sel_cat = self.combo_filter.currentText()
        if not sel_cat or sel_cat == "Toutes les catégories":
            self.filtered_files = []
            self.refresh_data_with_list(self.files)
            return

        files_dict = self.meta_data.get("files", {})
        filtered = []
        for fpath in self.files:
            c_info = files_dict.get(fpath.name, {})
            c_name = c_info.get("category", "Documents Divers")
            if c_name == sel_cat:
                filtered.append(fpath)

        self.filtered_files = filtered
        self.refresh_data_with_list(filtered)

    def refresh_data_with_list(self, files_list):
        files_dict = self.meta_data.get("files", {})
        if files_list:
            rows = []
            for fpath in files_list:
                size_kb = fpath.stat().st_size / 1024.0
                f_meta = files_dict.get(fpath.name, {})
                cat_str = f_meta.get("category", "Documents Divers")
                date_str = f_meta.get("date", "2026-01-01")
                note_str = f_meta.get("note", "Pièce justificative / Document archivé")

                name_item = TableManager.format_cell_item(fpath.name)
                date_item = TableManager.format_cell_item(date_str, align="center")
                cat_item = TableManager.format_cell_item(cat_str)
                note_item = TableManager.format_cell_item(note_str)
                size_item = TableManager.format_cell_item(f"{size_kb:.1f} Ko", align="right")
                st_item = TableManager.format_status_item("Archivé .asbel", align="center")
                rows.append([name_item, date_item, cat_item, note_item, size_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun document dans cette catégorie.")

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("documents"))
        self._charger_meta()

        cats = self.meta_data.get("categories", DEFAULT_CATEGORIES)
        cur_filter = self.combo_filter.currentText()
        self.combo_filter.blockSignals(True)
        self.combo_filter.clear()
        self.combo_filter.addItem("Toutes les catégories")
        self.combo_filter.addItems(cats)
        if cur_filter in cats or cur_filter == "Toutes les catégories":
            self.combo_filter.setCurrentText(cur_filter)
        self.combo_filter.blockSignals(False)

        doc_dir = SessionManager.get_path("documents")
        files = list(doc_dir.glob("*")) if doc_dir.exists() else []
        self.files = files

        if cur_filter and cur_filter != "Toutes les catégories":
            self._appliquer_filtre_categorie()
        else:
            self.filtered_files = []
            self.refresh_data_with_list(files)
