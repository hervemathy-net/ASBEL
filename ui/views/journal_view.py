from core.managers.i18n import I18nManager
from ui.managers import ThemeManager
from core.managers.i18n import I18nManager
from ui.managers import create_button
"""
Journal View — ASB€L v0.7.64
Livre-Journal réactif avec grille d'actions ResponsiveGrid, filtrage rapide,
recherche avancée, bannière de Solde Initial au 01/01, Bilan Annuel et dédoublonnage automatique.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime, shutil, re
from pathlib import Path
from ui.qt_compat import (
    QLabel, QPushButton, QFrame, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QComboBox, QDoubleSpinBox, QDialog, QTableWidgetItem, QMessageBox, Qt
)
from ui.components.responsive_scroll import BaseResponsiveView
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.material_table import MaterialTable
from core.managers.i18n import I18nManager
from ui.managers import TableManager, FormManager
from core.utils.helpers import SessionManager, check_exercise_or_prompt, afficher_piece_justificative, afficher_fiche_detaillee_operation
from ui.dialogs.messages import afficher_message_asbel, demander_confirmation_asbel, demander_fichier_asbel, saisir_texte_asbel, traiter_importation_avec_doublons
from ui.dialogs.import_model_dialog import editer_modele_importation_dialog
from ui.dialogs.motifs_dialog import editer_motifs_categories_dialog, charger_motifs_categories, ajouter_ou_mettre_a_jour_motif_categorie
from ui.dialogs.search_dialog import recherche_filtres_journal_dialog
from ui.utils.assets import appliquer_icone, get_hd_action_icon

from ui.dialogs.journal_dialogs import saisie_ecriture_dialog

class JournalView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.journal_data = []
        self.filtered_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Livre-Journal des Recettes et Dépenses")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        # 1. Grille d'actions réactive et adaptative (ResponsiveGrid)
        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)
        
        lbl_sub = QLabel("<b>Encodage et Opérations du Journal :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = create_button("Saisie Caisse / Banque", role="secondary", icon="cash", on_click=lambda: self._saisie_manuelle_action())
        b2 = create_button("Importer Extrait (CSV/OFX)", role="secondary", icon="import", on_click=self._importer_extrait_action)
        b3 = create_button("Modèles d'Importation", role="secondary", icon="settings", on_click=self._editer_modeles_action)
        b4 = create_button("Motifs et Catégories", role="secondary", icon="edit", on_click=self._editer_motifs_categories_action)
        b5 = create_button("Recherche et Filtres", role="secondary", icon="search", on_click=self._rechercher_filtres_action)
        b6 = create_button("Suivi Pièces Manquantes", role="secondary", icon="refresh", on_click=self._suivi_pj_manquantes_action)
        b7 = create_button("Renuméroter le Journal", role="secondary", icon="refresh", on_click=lambda: self._renumeroter_journal_logic(interactive=True))
        b8 = create_button("Modifier une écriture", role="secondary", icon="edit", on_click=self._modifier_ecriture_action)
        b9 = create_button("Supprimer une écriture", role="secondary", icon="delete", on_click=self._supprimer_ecriture_action)

        grid = ResponsiveGrid([b1, b2, b3, b4, b5, b6, b7, b8, b9], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        # 2. Barre de filtrage rapide au-dessus du tableau
        search_frame = QFrame()
        search_frame.setProperty("class", "card-frame")
        s_lay = QHBoxLayout(search_frame)
        s_lay.setContentsMargins(10, 6, 10, 6)

        self.txt_quick_search = QLineEdit()
        self.txt_quick_search.setPlaceholderText("Filtrer rapidement le journal par tiers, motif, montant, note...")
        self.txt_quick_search.setMinimumHeight(34)
        self.txt_quick_search.textChanged.connect(self._filtrer_recherche_rapide)
        s_lay.addWidget(self.txt_quick_search)
        self.content_layout.addWidget(search_frame)

        # 3. Bannière d'en-tête : Solde Initial au 01/01
        self.card_solde_init = QFrame()
        self.card_solde_init.setObjectName("cardSoldeInit")
        self.card_solde_init.setMinimumWidth(0)
        init_lay = QHBoxLayout(self.card_solde_init)
        init_lay.setContentsMargins(10, 6, 10, 6)
        self.lbl_solde_init = QLabel()
        self.lbl_solde_init.setWordWrap(True)
        self.lbl_solde_init.setMinimumWidth(0)
        from ui.qt_compat import QSizePolicy
        if hasattr(QSizePolicy, 'Expanding') and hasattr(QSizePolicy, 'Preferred'):
            self.lbl_solde_init.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        init_lay.addWidget(self.lbl_solde_init)
        self.content_layout.addWidget(self.card_solde_init)

        # 4. Tableau principal des opérations du journal
        self.mat_tbl = MaterialTable(["N° Ordre", "Date", "Tiers / Contact", "Motif", "Sous-catégorie", "Recette (€)", "Dépense (€)", "Compte", "Note", "Statut PJ"])
        self.mat_tbl.set_file_drop_callback(self._on_files_dropped)
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)

        # 5. Bannière de pied : Bilan de l'Exercice
        self.card_bilan = QFrame()
        self.card_bilan.setObjectName("cardBilan")
        self.card_bilan.setMinimumWidth(0)
        bilan_lay = QHBoxLayout(self.card_bilan)
        bilan_lay.setContentsMargins(10, 6, 10, 6)
        self.lbl_bilan_summary = QLabel()
        self.lbl_bilan_summary.setWordWrap(True)
        self.lbl_bilan_summary.setMinimumWidth(0)
        if hasattr(QSizePolicy, 'Expanding') and hasattr(QSizePolicy, 'Preferred'):
            self.lbl_bilan_summary.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        bilan_lay.addWidget(self.lbl_bilan_summary)
        self.content_layout.addWidget(self.card_bilan)

        self.refresh_data()

    def _filtrer_recherche_rapide(self, text):
        kw = str(text or "").strip().lower()
        if not kw:
            self.filtered_data = []
            self.refresh_data_with_list(self.journal_data)
            return

        filtered = []
        for op in self.journal_data:
            haystack = f"{op.get('numero','')} {op.get('date','')} {op.get('tiers','')} {op.get('motif','')} {op.get('categorie','')} {op.get('recette','')} {op.get('depense','')} {op.get('note','')} {op.get('pj','')}".lower()
            if kw in haystack:
                filtered.append(op)

        self.filtered_data = filtered
        self.refresh_data_with_list(filtered)

    def _on_cell_double_clicked(self, row, col):
        data_src = self.filtered_data if self.filtered_data else self.journal_data
        if not data_src or row < 0 or row >= len(data_src):
            return
        item = data_src[row]
        pj_name = item.get("pj")
        if col == 9 and pj_name and str(pj_name) not in ["—", "-", "None", "null"]:
            afficher_piece_justificative(self, str(pj_name))
        else:
            self._saisie_manuelle_action(item_to_edit=item)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _modifier_ecriture_action(self):
        data_src = self.filtered_data if self.filtered_data else self.journal_data
        if not data_src:
            afficher_message_asbel(self, "Modification", "ℹ️ Aucune écriture à modifier dans le journal.", "info")
            return
        if hasattr(self, "mat_tbl") and self.mat_tbl:
            w = self.mat_tbl.get_widget(self.container)
            cur_row = w.currentRow() if hasattr(w, 'currentRow') else -1
            if 0 <= cur_row < len(data_src):
                self._saisie_manuelle_action(item_to_edit=data_src[cur_row])
                return
        afficher_message_asbel(self, "Sélection requise", "ℹ️ Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de modifier.", "info")

    def _supprimer_ecriture_action(self):
        data_src = self.filtered_data if self.filtered_data else self.journal_data
        if not data_src:
            afficher_message_asbel(self, "Suppression", "ℹ️ Aucune écriture à supprimer dans le journal.", "info")
            return
        if hasattr(self, "mat_tbl") and self.mat_tbl:
            w = self.mat_tbl.get_widget(self.container)
            cur_row = w.currentRow() if hasattr(w, 'currentRow') else -1
            if 0 <= cur_row < len(data_src):
                item = data_src[cur_row]
                if demander_confirmation_asbel(self, "Supprimer l'écriture", f"Voulez-vous vraiment supprimer l'écriture '{item.get('tiers','—')} - {item.get('motif','—')}'du {item.get('date','—')} ?"):
                    if item in self.journal_data:
                        self.journal_data.remove(item)
                    if item in self.filtered_data:
                        self.filtered_data.remove(item)
                    self._renumeroter_journal_logic(interactive=False)
                    self.refresh_data()
                    afficher_message_asbel(self, "Suppression", "L'écriture a été supprimée du Livre-Journal.", "success")
                return
        afficher_message_asbel(self, "Sélection requise", "ℹ️ Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de supprimer.", "info")

    def _editer_modeles_action(self):
        if not check_exercise_or_prompt(self, "Édition des modèles d'importation"):
            return
        ops, ok = editer_modele_importation_dialog(self)
        if ok and ops:
            valid_ops = traiter_importation_avec_doublons(self, self.journal_data, ops)
            if valid_ops:
                self.journal_data.extend(valid_ops)
                self._renumeroter_journal_logic(interactive=False)
                self.refresh_data()
                afficher_message_asbel(self, "Import Réussi", f"<b>{len(valid_ops)} écriture(s) importée(s)</b>dans le Livre-Journal !", "success")

    def _editer_motifs_categories_action(self):
        if not check_exercise_or_prompt(self, "Gestion des motifs et catégories"):
            return
        if editer_motifs_categories_dialog(self):
            self.refresh_data()

    def _rechercher_filtres_action(self):
        if not check_exercise_or_prompt(self, "Recherche et filtres dans le journal"):
            return
        recherche_filtres_journal_dialog(self, on_journal_updated_cb=self.refresh_data)
        self.refresh_data()

    def _saisie_manuelle_action(self, item_to_edit=None):
        if not check_exercise_or_prompt(self, "Encodage du Livre-Journal"):
            return
        saisie_ecriture_dialog(self, self.journal_data, item_to_edit=item_to_edit, on_updated_cb=lambda: (self._renumeroter_journal_logic(interactive=False), self.refresh_data()))
    def _importer_extrait_action(self):
        if not check_exercise_or_prompt(self, "Import d'extrait de compte"):
            return

        sel = demander_fichier_asbel(self, "Importer Extrait Bancaire (CSV/OFX)", "Fichiers Extrait (*.csv *.ofx *.txt)", mode="open")
        if sel and os.path.exists(sel):
            if sel.lower().endswith(".csv") or sel.lower().endswith(".txt"):
                ops, ok = editer_modele_importation_dialog(self, file_to_import=sel)
                if ok and ops:
                    valid_ops = traiter_importation_avec_doublons(self, self.journal_data, ops)
                    if valid_ops:
                        self.journal_data.extend(valid_ops)
                        self._renumeroter_journal_logic(interactive=False)
                        self.refresh_data()
                        afficher_message_asbel(self, "Import Extrait CSV", f"<b>{len(valid_ops)} opération(s) importée(s)</b>dans le Livre-Journal !", "success")
            else:
                afficher_message_asbel(self, "Import Extrait", f"Extrait <b>{os.path.basename(sel)}</b>traité avec succès.", "success")

    def _suivi_pj_manquantes_action(self):
        manquantes = [x for x in self.journal_data if not x.get("pj") or str(x.get("pj")) in ["—", "-", "None", "null"]]
        if not manquantes:
            afficher_message_asbel(self, "Pièces Justificatives", "<b>Toutes les écritures du journal possèdent une pièce justificative rattachée !</b>", "success")
            return

        msg_txt = f"<b>️ {len(manquantes)} écriture(s) sans pièce justificative rattachée :</b><br><br>"
        for item in manquantes[:8]:
            msg_txt += f"• <b>{item.get('date','—')} :</b>{item.get('tiers','—')} ({item.get('motif','—')}) — {float(item.get('recette',0)) or float(item.get('depense',0)):,.2f} €<br>".replace(",", "").replace(".", ",")
        if len(manquantes) >8:
            msg_txt += f"<br><i>... et {len(manquantes)-8} autre(s) écriture(s).</i>"

        afficher_message_asbel(self, "Suivi Pièces Manquantes", msg_txt, "warning")

    def _renumeroter_journal_logic(self, interactive=True):
        if not self.journal_data:
            if interactive:
                afficher_message_asbel(self, "Renumérotation", "ℹ️ Le Livre-Journal est vide.", "info")
            return

        meta_data = {}
        if SessionManager.get_path("meta.json").exists():
            try:
                with open(SessionManager.get_path("meta.json"), "r", encoding="utf-8") as f:
                    meta_data = json.load(f)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans journal_view.py: {err}")

                except Exception:

                    pass

        annee = meta_data.get("annee", 2026)
        self.journal_data.sort(key=lambda x: (str(x.get("date", "")), str(x.get("numero", ""))))

        for idx, item in enumerate(self.journal_data, 1):
            item["numero"] = f"{annee:04d}-{idx:03d}"

        self._sauvegarder_journal()
        self.refresh_data()

        if interactive:
            afficher_message_asbel(self, "Renumérotation Chronologique", f"<b>{len(self.journal_data)} écriture(s) renumérotée(s)</b>par ordre chronologique pour l'exercice {annee} !", "success")

    def _sauvegarder_journal(self):
        j_path = SessionManager.get_path("journal.json")
        try:
            with open(j_path, "w", encoding="utf-8") as f:
                json.dump(self.journal_data, f, indent=2, ensure_ascii=False)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans journal_view.py: {err}")

            except Exception:

                pass

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("journal"))
        j_path = SessionManager.get_path("journal.json")
        if j_path.exists():
            try:
                with open(j_path, "r", encoding="utf-8") as f:
                    self.journal_data = json.load(f)
            except Exception:
                self.journal_data = []
        else:
            self.journal_data = []

        if self.txt_quick_search and self.txt_quick_search.text().strip():
            self._filtrer_recherche_rapide(self.txt_quick_search.text())
        else:
            self.refresh_data_with_list(self.journal_data)

    def refresh_data_with_list(self, items_list):
        if items_list:
            rows = []
            for item in items_list:
                num_item = TableManager.format_cell_item(item.get("numero", "—"), align="center")
                date_item = TableManager.format_cell_item(item.get("date", "—"), align="center")
                tiers_item = TableManager.format_cell_item(item.get("tiers", "—"))
                motif_item = TableManager.format_cell_item(item.get("motif", "—"))
                cat_item = TableManager.format_cell_item(item.get("categorie", "—"))
                rec = float(item.get("recette", 0) or 0)
                dep = float(item.get("depense", 0) or 0)
                rec_item = TableManager.format_amount_item(rec, show_sign=True) if rec > 0 else TableManager.format_cell_item("—", align="right")
                dep_item = TableManager.format_amount_item(-dep, show_sign=False) if dep > 0 else TableManager.format_cell_item("—", align="right")
                compte_item = TableManager.format_cell_item(item.get("compte", "—"), align="center")
                note_item = TableManager.format_cell_item(item.get("note", "—") if item.get("note") else "—")
                pj_str = f"{item.get('pj')}" if item.get('pj') and str(item.get('pj')) not in ["—", "-", "None", "null"] else "—"
                pj_item = TableManager.format_cell_item(pj_str, align="center")

                rows.append([num_item, date_item, tiers_item, motif_item, cat_item, rec_item, dep_item, compte_item, note_item, pj_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucune écriture enregistrée dans cet exercice.")

        # Solde Initial
        meta_data = {}
        if SessionManager.get_path("meta.json").exists():
            try:
                with open(SessionManager.get_path("meta.json"), "r", encoding="utf-8") as f:
                    meta_data = json.load(f)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans journal_view.py: {err}")

                except Exception:

                    pass

        annee = meta_data.get("annee", 2026)
        solde_init_bq = float(meta_data.get("solde_initial_banque", 0.0))
        solde_init_cs = float(meta_data.get("solde_initial_caisse", 0.0))
        tot_init = solde_init_bq + solde_init_cs

        if hasattr(self, "lbl_solde_init") and self.lbl_solde_init:
            self.lbl_solde_init.setText(
                f"️ <b>Solde de Départ au 01/01/{annee} :</b>"
                f"Compte Banque = <b>{solde_init_bq:,.2f} €</b>&nbsp;|&nbsp; "
                f"Caisse Espèces = <b>{solde_init_cs:,.2f} €</b>&nbsp;|&nbsp; "
                f"<b>Trésorerie Initiale Totale = <font color='{ThemeManager.get_color_hex('success')}'>{tot_init:,.2f} €</font></b>".replace(",", "").replace(".", ",")
            )

        # Bilan
        tot_rec = sum(float(x.get("recette", 0)) for x in items_list)
        tot_dep = sum(float(x.get("depense", 0)) for x in items_list)
        res_net = tot_rec - tot_dep
        tr_fin = tot_init + res_net

        res_color = "#059669"if res_net >= 0 else "#dc2626"
        res_str = f"+{res_net:,.2f} €"if res_net >= 0 else f"{res_net:,.2f} €"
        res_str = res_str.replace(",", "").replace(".", ",")
        fin_str = f"{tr_fin:,.2f} €".replace(",", "").replace(".", ",")

        if hasattr(self, "lbl_bilan_summary") and self.lbl_bilan_summary:
            self.lbl_bilan_summary.setText(
                f"<span style='white-space: nowrap;'><b>Écritures :</b>{len(items_list)}</span>&nbsp; <font color='{ThemeManager.get_color_hex('subtext')}'>|</font>&nbsp; "
                f"<span style='white-space: nowrap;'>Recettes : <b><font color='{ThemeManager.get_color_hex('success')}'>+{tot_rec:,.2f} €</font></b></span>&nbsp; <font color='{ThemeManager.get_color_hex('subtext')}'>|</font>&nbsp; "
                f"<span style='white-space: nowrap;'>Dépenses : <b><font color='{ThemeManager.get_color_hex('danger')}'>-{tot_dep:,.2f} €</font></b></span>&nbsp; <font color='{ThemeManager.get_color_hex('subtext')}'>|</font>&nbsp; "
                f"<span style='white-space: nowrap;'>Résultat Net : <b><font color='{res_color}'>{res_str}</font></b></span>&nbsp; <font color='{ThemeManager.get_color_hex('subtext')}'>|</font>&nbsp; "
                f"<span style='white-space: nowrap;'>Trésorerie Finale au 31/12 : <b>{fin_str}</b></span>".replace(",", "").replace(".", ",")
            )

    def _on_files_dropped(self, file_paths, row=-1, col=-1):
        if not check_exercise_or_prompt(self, "Ajout de pièce par glisser-déposer"):
            return
        data_src = self.filtered_data if self.filtered_data else self.journal_data
        if row >= 0 and row < len(data_src):
            item = data_src[row]
            for sel in file_paths:
                if os.path.exists(sel) and os.path.isfile(sel):
                    doc_dir = SessionManager.get_path("documents")
                    doc_dir.mkdir(parents=True, exist_ok=True)
                    target = doc_dir / os.path.basename(sel)
                    try:
                        shutil.copy(sel, target)
                        item["pj"] = target.name
                    except Exception:
                        item["pj"] = os.path.basename(sel)
                    self._sauvegarder_journal()
                    self.refresh_data()
                    afficher_message_asbel(self, "Pièce Attachée", f"Pièce justificative <b>{item['pj']}</b>rattachée à l'écriture !", "success")
                    break
        else:
            if file_paths:
                sel = file_paths[0]
                if sel.lower().endswith((".csv", ".ofx", ".txt")):
                    self._importer_extrait_action()
                else:
                    self._saisie_manuelle_action()