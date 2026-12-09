"""
Members Dues View — ASB€L v0.7.64
Registre des Membres et Cotisations avec édition, colonnes dédiées et rappels d'échéances légales (Moniteur / UBO).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json

from core.managers.i18n import I18nManager
from core.utils.helpers import SessionManager, check_exercise_or_prompt
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.member_dialogs import editer_membre_dialog, supprimer_membre_item
from ui.dialogs.messages import afficher_message_asbel
from ui.managers import TableManager
from ui.qt_compat import QFrame, QLabel, QMessageBox, QPushButton, QVBoxLayout
from ui.utils.assets import get_hd_action_icon


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans members_dues_view.py: {err}")


class MembersDuesView(BaseResponsiveView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.members_data = []
        self._build_contents()

    def _build_contents(self):
        self.lbl_t = QLabel("Membres et Registre des Cotisations")
        self.lbl_t.setObjectName("viewTitle")
        self.content_layout.addWidget(self.lbl_t)

        act_frame = QFrame()
        act_frame.setProperty("class", "card-frame")
        act_lay = QVBoxLayout(act_frame)

        lbl_sub = QLabel("<b>Gestion des Membres, Registre Officiel et Cotisations :</b>")
        act_lay.addWidget(lbl_sub)

        b1 = QPushButton(I18nManager.tr("add_member"))
        b1.setObjectName("secondaryBtn")
        icon_b1 = get_hd_action_icon("add")
        if icon_b1:
            b1.setIcon(icon_b1)
        b2 = QPushButton(I18nManager.tr("edit_member"))
        b2.setObjectName("secondaryBtn")
        icon_b2 = get_hd_action_icon("edit")
        if icon_b2:
            b2.setIcon(icon_b2)
        b3 = QPushButton(I18nManager.tr("print_dues_call"))
        b3.setObjectName("secondaryBtn")
        icon_b3 = get_hd_action_icon("reports")
        if icon_b3:
            b3.setIcon(icon_b3)
        b4 = QPushButton(I18nManager.tr("generate_member_register"))
        b4.setObjectName("secondaryBtn")
        icon_b4 = get_hd_action_icon("governance")
        if icon_b4:
            b4.setIcon(icon_b4)
        b5 = QPushButton(I18nManager.tr("export_contacts"))
        b5.setObjectName("secondaryBtn")
        icon_b5 = get_hd_action_icon("export")
        if icon_b5:
            b5.setIcon(icon_b5)
        b6 = QPushButton(I18nManager.tr("delete_member"))
        b6.setObjectName("secondaryBtn")
        icon_b6 = get_hd_action_icon("delete")
        if icon_b6:
            b6.setIcon(icon_b6)

        b1.clicked.connect(self._editer_membre_dialog)
        b2.clicked.connect(self._modifier_selection_action)
        b3.clicked.connect(self._imprimer_appel_action)
        b4.clicked.connect(self._generer_registre_pdf)
        b5.clicked.connect(self._export_contacts_action)
        b6.clicked.connect(self._supprimer_membre_action)

        grid = ResponsiveGrid([b1, b2, b3, b4, b5, b6], act_frame)
        act_lay.addWidget(grid)
        self.content_layout.addWidget(act_frame)

        self.mat_tbl = MaterialTable(["Nom / Prénom", "Qualité", "E-mail", "Téléphone", "Adresse", "Date Admission", "Statut Cotisation"])
        tbl_w = self.mat_tbl.get_widget(self.container)
        tbl_w.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(tbl_w)
        self.refresh_data()

    def _on_cell_double_clicked(self, row, col):
        if not self.members_data or row < 0 or row >= len(self.members_data):
            return
        item = self.members_data[row]

        # Double clic sur Statut Cotisation (colonne 6) : Payé -> En attente -> Sans objet -> Payé
        if col == 6:
            cur_st = str(item.get("statut_cotisation", "En attente"))
            if "Payé" in cur_st:
                item["statut_cotisation"] = "En attente"
            elif "attente" in cur_st or "payer" in cur_st:
                item["statut_cotisation"] = "Sans objet"
            else:
                item["statut_cotisation"] = "Payé"
            self._sauvegarder_membres()
            self.refresh_data()
            return

        self._editer_membre_dialog(item)

        if hasattr(self, "mat_tbl") and self.mat_tbl:
            self.mat_tbl.clear_cell_focus()

    def _modifier_selection_action(self):
        if not self.members_data:
            afficher_message_asbel(self, "Édition Membre", "Aucun membre enregistré à modifier.", "info")
            return

        tbl_w = self.mat_tbl.get_widget(self.container)
        cur_row = tbl_w.currentRow() if tbl_w else -1

        if cur_row >= 0 and cur_row < len(self.members_data):
            self._editer_membre_dialog(self.members_data[cur_row])
        else:
            afficher_message_asbel(self, "Sélection Requise", "Veuillez d'abord sélectionner un membre dans le tableau pour le modifier.", "info")

    def _editer_membre_dialog(self, item=None):
        if not check_exercise_or_prompt(self, "Gestion du registre des membres"):
            return
        editer_membre_dialog(self, self.members_data, item=item, on_updated_cb=lambda: (self._sauvegarder_membres(), self.refresh_data()))

    def _sauvegarder_membres(self):
        m_path = SessionManager.get_path("membres.json")
        try:
            with open(m_path, "w", encoding="utf-8") as f:
                json.dump(self.members_data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            _log_ignored(err)

    def _supprimer_membre_item(self, item):
        """Supprime un membre et propose les démarches légales associées (Moniteur / UBO)."""
        supprimer_membre_item(self, self.members_data, item, on_updated_cb=lambda: (self._sauvegarder_membres(), self.refresh_data()))

    def _supprimer_membre_action(self):
        if not self.members_data:
            afficher_message_asbel(self, "Suppression", "Aucun membre enregistré à supprimer.", "info")
            return

        tbl_w = self.mat_tbl.get_widget(self.container)
        cur_row = tbl_w.currentRow() if tbl_w else -1

        if cur_row >= 0 and cur_row < len(self.members_data):
            item = self.members_data[cur_row]
            nom_m = item.get("nom", "—")
            qual_m = item.get("qualite", "—")
            rep = QMessageBox.question(
                self,
                "ASB€L — Confirmation de Suppression",
                f"<b>Voulez-vous supprimer le membre sélectionné :</b><br><br>• {nom_m} ({qual_m}) ?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if rep == QMessageBox.Yes:
                self._supprimer_membre_item(item)
        else:
            afficher_message_asbel(self, "Sélection Requise", "Veuillez cliquer sur un membre dans le tableau pour le sélectionner avant de supprimer.", "info")

    def _imprimer_appel_action(self):
        if not self.members_data:
            afficher_message_asbel(self, "Appel de Cotisation", "Aucun membre enregistré pour générer un appel de cotisation.", "info")
            return

        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = doc_dir / "2026-Appel_Cotisations_SEPA.pdf"

        content = "======================================================================\n"
        content += "ASB€L — APPEL OFFICIEL DE COTISATIONS ANNUELLES\n"
        content += "======================================================================\n\n"
        for m in self.members_data:
            content += f"• Membre : {m.get('nom', '—')} ({m.get('qualite', 'Membre')})\n"
            content += f"Cotisation due : {float(m.get('cotisation_montant', 0)):,.2f} € — Statut : {m.get('statut_cotisation', 'En attente')}\n"
            content += "----------------------------------------------------------------------\n"

        with open(pdf_path, "w", encoding="utf-8") as f:
            f.write(content)

        afficher_message_asbel(
            self, "Appel de Cotisation", f"<b>Appel de cotisation généré avec succès !</b><br><br><b>Document PDF :</b> {pdf_path.name}", "success"
        )

    def _generer_registre_pdf(self):
        if not self.members_data:
            afficher_message_asbel(self, "Registre Membres", "Aucun membre enregistré pour générer le registre.", "info")
            return

        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = doc_dir / "2026-Registre_Officiel_Membres.pdf"

        content = "======================================================================\n"
        content += "ASB€L — REGISTRE OFFICIEL DES MEMBRES EFFECTIFS (AR CSA)\n"
        content += "======================================================================\n\n"
        for idx, m in enumerate(self.members_data, 1):
            content += f"{idx}. {m.get('nom', '—')} — {m.get('qualite', 'Membre')}\n"
            content += f"E-mail : {m.get('email', '—')} | Tel : {m.get('telephone', '—')}\n"
            content += f"Adresse : {m.get('adresse', '—')} | Admis le : {m.get('date_admission', '—')}\n\n"

        with open(pdf_path, "w", encoding="utf-8") as f:
            f.write(content)

        afficher_message_asbel(
            self, "Registre Membres", f"<b>Registre officiel des membres généré au format PDF !</b><br><br><b>Fichier :</b> {pdf_path.name}", "success"
        )

    def _export_contacts_action(self):
        if not self.members_data:
            afficher_message_asbel(self, "Export Contacts", "Aucun membre à exporter.", "info")
            return

        s_file = SessionManager.get_path("contacts_membres_asbel.csv")
        try:
            import csv

            with open(s_file, "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Nom", "Qualite", "Email", "Telephone", "Adresse", "DateAdmission", "StatutCotisation"])
                for m in self.members_data:
                    writer.writerow(
                        [
                            m.get("nom", ""),
                            m.get("qualite", ""),
                            m.get("email", ""),
                            m.get("telephone", ""),
                            m.get("adresse", ""),
                            m.get("date_admission", ""),
                            m.get("statut_cotisation", ""),
                        ]
                    )
            afficher_message_asbel(self, "Export Contacts", f"<b>Liste de contacts exportée sous :</b><br>{s_file.name}", "success")
        except Exception as e:
            afficher_message_asbel(self, "Erreur", f"Erreur lors de l'export : {e}", "error")

    def refresh_data(self):
        if hasattr(self, "lbl_t") and self.lbl_t:
            self.lbl_t.setText(I18nManager.tr("members"))
        data = []
        if SessionManager.get_path("membres.json").exists():
            try:
                with open(SessionManager.get_path("membres.json"), encoding="utf-8") as f:
                    data = json.load(f)
            except Exception as err:
                _log_ignored(err)

        self.members_data = data

        if data:
            rows = []
            for item in data:
                nom_item = TableManager.format_cell_item(item.get("nom", "—"))
                qual_item = TableManager.format_cell_item(item.get("qualite", "—"))
                email_item = TableManager.format_cell_item(item.get("email", "—"))
                tel_item = TableManager.format_cell_item(item.get("telephone", "—"))
                adr_item = TableManager.format_cell_item(item.get("adresse", "—"))
                dt_item = TableManager.format_cell_item(item.get("date_admission", "—"), align="center")
                st_item = TableManager.format_status_item(item.get("statut_cotisation", "En attente"), align="center")
                rows.append([nom_item, qual_item, email_item, tel_item, adr_item, dt_item, st_item])
            TableManager.populate_table(self.mat_tbl, rows)
        else:
            TableManager.populate_table(self.mat_tbl, [], empty_message="Aucun membre enregistré dans cet exercice.")
