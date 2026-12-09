"""
Campaign Dialogs — Dialogues pour la Gestion des Campagnes et Bons de Commande
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import csv
import datetime
import json
import os
import shutil
from pathlib import Path

from core.managers.i18n import I18nManager
from core.modules.bon_commande import BonCommandePdfExporter
from core.utils.helpers import (
    SessionManager,
    generer_prochaine_vcs_asbel,
    get_asbl_metadata,
)
from ui.dialogs.exercise_wizard import check_exercise_or_prompt
from ui.dialogs.messages import (
    afficher_message_asbel,
    afficher_visuel_modele_dialog,
    demander_confirmation_asbel,
    demander_fichier_asbel,
    saisir_texte_asbel,
)
from ui.managers import DialogManager, create_button
from ui.qt_compat import (
    QApplication,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QScrollArea,
    Qt,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import appliquer_icone, get_hd_action_icon

# Même fichier que celui lu par CampaignsView.refresh_data()
_CAMPAIGNS_FILE = "campagnes.json"


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans campaign_dialogs.py: {err}")


# ---------------------------------------------------------------------------
# Accès aux données de campagnes (partagé avec la vue appelante)
# ---------------------------------------------------------------------------
def _charger_campagnes_fichier() -> list:
    p = SessionManager.get_path(_CAMPAIGNS_FILE)
    if p.exists():
        try:
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except Exception as err:
            _log_ignored(err)
    return []


def _get_campaigns_data(parent_widget) -> list:
    """
    Retourne la liste (mutable) des commandes de campagne.
    Utilise la liste de la vue appelante quand elle existe, sinon le fichier de l'exercice.
    """
    data = getattr(parent_widget, "campaigns_data", None)
    if isinstance(data, list):
        return data
    return _charger_campagnes_fichier()


def _sauvegarder_campagnes(campaigns_data: list):
    try:
        with open(SessionManager.get_path(_CAMPAIGNS_FILE), "w", encoding="utf-8") as f:
            json.dump(campaigns_data, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)


def _fmt_eur(value) -> str:
    return f"{float(value or 0):,.2f} €".replace(",", " ").replace(".", ",")


def _motifs_campagnes(campaigns_data: list, actives_seulement: bool = False, defaut: str = "Événement") -> list:
    motifs = {str(x.get("motif", defaut)) for x in campaigns_data if x.get("motif") and not (actives_seulement and x.get("cloturee"))}
    return sorted(motifs)


# ---------------------------------------------------------------------------
# Édition d'une commande
# ---------------------------------------------------------------------------
def editer_commande_rendu_dialog(parent_widget, item: dict, all_campaigns: list | None = None, on_updated_cb=None):
    """Dialogue d'édition détaillée d'une commande."""
    dlg = DialogManager.create_dialog(parent_widget, "Modification de Commande", min_width=500, min_height=450)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Modification des Informations de la Commande</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    txt_ref = QLineEdit(str(item.get("ref", "")))
    txt_nom = QLineEdit(str(item.get("nom", "")))

    combo_camp = QComboBox()
    if all_campaigns:
        for c in all_campaigns:
            combo_camp.addItem(str(c.get("nom", "")))
        cur_c = str(item.get("campagne", ""))
        if cur_c in [combo_camp.itemText(i) for i in range(combo_camp.count())]:
            combo_camp.setCurrentText(cur_c)

    spn_montant = QDoubleSpinBox()
    spn_montant.setRange(0.0, 100000.0)
    spn_montant.setValue(float(item.get("montant", 0.0)))
    spn_montant.setSuffix(" €")

    combo_statut = QComboBox()
    combo_statut.addItems(["En attente", "Livré", "Payé", "Livré et Payé", "Annulé"])
    combo_statut.setCurrentText(str(item.get("statut", "En attente")))

    txt_note = QLineEdit(str(item.get("note", "")))

    f_lay.addRow("Référence VCS :", txt_ref)
    f_lay.addRow("Nom / Client :", txt_nom)
    if all_campaigns:
        f_lay.addRow("Campagne rattachée :", combo_camp)
    f_lay.addRow("Montant Total (€) :", spn_montant)
    f_lay.addRow("Statut Commande :", combo_statut)
    f_lay.addRow("Note / Remarque :", txt_note)

    lay.addLayout(f_lay)

    lbl_res = QLabel()
    lay.addWidget(lbl_res)

    def recalculer_total():
        prods = item.get("produits_detailles", [])
        if prods:
            tot = sum(float(p.get("qte", 0)) * float(p.get("prix", 0)) for p in prods)
            lbl_res.setText(f"<b>Calcul automatique : {_fmt_eur(tot)}</b> ({len(prods)} article(s))")

    recalculer_total()

    def on_save():
        item["ref"] = txt_ref.text().strip()
        item["nom"] = txt_nom.text().strip()
        if all_campaigns:
            item["campagne"] = combo_camp.currentText()
        item["montant"] = float(spn_montant.value())
        item["statut"] = combo_statut.currentText()
        item["note"] = txt_note.text().strip()

        if on_updated_cb:
            on_updated_cb()
        afficher_message_asbel(dlg, "Enregistrement", "Fiche de commande mise à jour avec succès !", "success")
        dlg.accept()

    b_lay = QHBoxLayout()
    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=on_save)
    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.reject)
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_close, 1)
    lay.addLayout(b_lay)

    dlg.exec()


# ---------------------------------------------------------------------------
# Lancement d'une campagne (assistant)
# ---------------------------------------------------------------------------
def lancer_campagne_csv_dialog(parent_widget, on_success_cb=None, on_updated_cb=None):
    if not check_exercise_or_prompt(parent_widget, "Lancement d'une Campagne de Précommandes"):
        return

    # Les deux noms de paramètre de rappel sont acceptés (compatibilité avec la vue).
    on_updated_cb = on_updated_cb or on_success_cb

    dlg = DialogManager.create_dialog(parent_widget, "Assistant de Création de Bons de Commande")
    dlg.setWindowTitle("ASB€L — Assistant de Création de Bons de Commande")
    dlg.resize(720, 580)
    dlg.setMinimumHeight(440)
    appliquer_icone(dlg)

    main_layout = QVBoxLayout(dlg)
    main_layout.setContentsMargins(18, 16, 18, 16)
    main_layout.setSpacing(10)

    hdr = QLabel("<b>Assistant de Création de Bons de Commande</b>")
    hdr.setObjectName("viewTitle")
    main_layout.addWidget(hdr)

    sub = QLabel(
        "<i>Préparez vos précommandes, définissez le catalogue de produits, associez votre modèle PDF et générez les bons avec bulletin et VCS unique.</i>"
    )
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_layout.addWidget(sub)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)

    scroll_content = QWidget()
    form_vbox = QVBoxLayout(scroll_content)
    form_vbox.setContentsMargins(2, 2, 2, 2)
    form_vbox.setSpacing(12)

    form_lay = QFormLayout()
    form_lay.setVerticalSpacing(10)

    # 1. Nom de l'événement et sous-catégorie
    txt_op_name = QLineEdit()
    txt_op_name.setPlaceholderText("ex: SouperPrintemps2026, VenteMacarons, InscriptionsStage...")
    form_lay.addRow("1. Nom de l'Événement / Motif :", txt_op_name)

    txt_cat = QLineEdit()
    txt_cat.setPlaceholderText("ex: Ventes événements, Restauration, Inscriptions...")
    form_lay.addRow("Sous-catégorie comptable :", txt_cat)

    # 2. Fichier CSV Destinataires
    lay_csv = QHBoxLayout()
    txt_csv_path = QLineEdit()
    txt_csv_path.setReadOnly(True)
    txt_csv_path.setPlaceholderText("Sélectionnez le fichier CSV des participants")
    btn_browse_csv = QPushButton("Parcourir CSV...")
    btn_browse_csv.setObjectName("secondaryBtn")
    icon_s = get_hd_action_icon("search")
    if icon_s:
        btn_browse_csv.setIcon(icon_s)

    def on_browse_csv():
        f_path = demander_fichier_asbel(dlg, "Sélectionner le fichier CSV des participants", "Fichiers CSV (*.csv *.txt);;Tous les fichiers (*.*)", mode="open")
        if f_path:
            txt_csv_path.setText(f_path)

    btn_browse_csv.clicked.connect(on_browse_csv)
    lay_csv.addWidget(txt_csv_path, 1)
    lay_csv.addWidget(btn_browse_csv)
    form_lay.addRow("2. Fichier CSV des participants :", lay_csv)

    form_vbox.addLayout(form_lay)

    # 3. Catalogue Structuré de Produits et Prix
    grp_cat = QGroupBox("3. Catalogue Structuré des Produits et Prix (€)")
    lay_grp_cat = QVBoxLayout(grp_cat)
    lay_grp_cat.setSpacing(8)

    add_p_lay = QHBoxLayout()
    txt_prod_name = QLineEdit()
    txt_prod_name.setPlaceholderText("Désignation du produit (ex. Pain saucisse, Dessert...)")

    spin_prod_price = QDoubleSpinBox()
    spin_prod_price.setRange(0.01, 999.00)
    spin_prod_price.setValue(5.00)
    spin_prod_price.setSuffix("€")

    btn_add_prod = QPushButton("Ajouter au catalogue")
    btn_add_prod.setObjectName("secondaryBtn")
    icon_add_p = get_hd_action_icon("add")
    if icon_add_p:
        btn_add_prod.setIcon(icon_add_p)

    add_p_lay.addWidget(txt_prod_name, 2)
    add_p_lay.addWidget(spin_prod_price, 1)
    add_p_lay.addWidget(btn_add_prod, 1)
    lay_grp_cat.addLayout(add_p_lay)

    tbl_catalog = QTableWidget(0, 3)
    tbl_catalog.setHorizontalHeaderLabels(["Produit / Article", "Prix unitaire (€)", "Action"])
    tbl_catalog.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
    tbl_catalog.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
    tbl_catalog.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
    tbl_catalog.verticalHeader().setDefaultSectionSize(34)
    tbl_catalog.setMinimumHeight(140)
    tbl_catalog.setMaximumHeight(200)

    catalog_items = []

    def update_catalog_table():
        tbl_catalog.setRowCount(len(catalog_items))
        for row, p_info in enumerate(catalog_items):
            p_n = p_info["name"]
            p_p = p_info["price"]
            tbl_catalog.setItem(row, 0, QTableWidgetItem(p_n))
            tbl_catalog.setItem(row, 1, QTableWidgetItem(_fmt_eur(p_p)))

            btn_del = QPushButton("Supprimer")
            btn_del.setObjectName("dangerBtn")

            def make_del(r_idx):
                return lambda: remove_catalog_item(r_idx)

            btn_del.clicked.connect(make_del(row))
            tbl_catalog.setCellWidget(row, 2, btn_del)

    def remove_catalog_item(row_idx):
        if 0 <= row_idx < len(catalog_items):
            catalog_items.pop(row_idx)
            update_catalog_table()

    def add_catalog_item():
        p_n = txt_prod_name.text().strip()
        if not p_n:
            afficher_message_asbel(dlg, "Produit Invalide", "Veuillez entrer le nom du produit (ex: Pain saucisse).", "warning")
            return
        p_price = float(spin_prod_price.value())

        # Mise à jour du prix si le produit existe déjà
        for ci in catalog_items:
            if ci["name"].lower() == p_n.lower():
                ci["price"] = p_price
                update_catalog_table()
                txt_prod_name.clear()
                txt_prod_name.setFocus()
                return

        catalog_items.append({"name": p_n, "price": p_price})
        update_catalog_table()
        txt_prod_name.clear()
        txt_prod_name.setFocus()

    btn_add_prod.clicked.connect(add_catalog_item)
    lay_grp_cat.addWidget(tbl_catalog)
    form_vbox.addWidget(grp_cat)

    # 4. Choix du modèle de mise en page
    grp_mode = QGroupBox("4. Choix du Modèle de Mise en Page (PDF Recto-Verso)")
    lay_grp_mode = QVBoxLayout(grp_mode)
    lay_grp_mode.setSpacing(10)

    # Modèle 1
    lay_m1_hdr = QHBoxLayout()
    lay_m1_hdr.setContentsMargins(0, 2, 0, 2)
    radio_m1 = QRadioButton("Modèle 1 : 2 bons par feuille A4 (A4 Paysage — 2 colonnes / découpe)")
    radio_m1.setChecked(True)
    btn_view_m1 = QPushButton("Visualiser le Modèle 1")
    btn_view_m1.setObjectName("secondaryBtn")

    icon_v1 = get_hd_action_icon("view")
    if icon_v1:
        btn_view_m1.setIcon(icon_v1)
    btn_view_m1.clicked.connect(lambda: afficher_visuel_modele_dialog(1, dlg))
    lay_m1_hdr.addWidget(radio_m1, 1)
    lay_m1_hdr.addWidget(btn_view_m1)

    lbl_m1_desc = QLabel(
        "• <b>Face Avant (Recto) :</b> 2 bons/descriptifs placés côte à côte (colonne gauche et colonne droite).<br/>"
        "• <b>Face Arrière (Verso) :</b> 2 colonnes d'instructions SEPA (gauche et droite) imprimées sur la moitié supérieure."
    )
    lbl_m1_desc.setObjectName("subText")
    lbl_m1_desc.setWordWrap(True)

    # Modèle 2
    lay_m2_hdr = QHBoxLayout()
    lay_m2_hdr.setContentsMargins(0, 2, 0, 2)
    radio_m2 = QRadioButton("Modèle 2 : 2 zones Gauche / Droite (A4 Paysage — Découpe verticale)")
    btn_view_m2 = QPushButton("Visualiser le Modèle 2")
    btn_view_m2.setObjectName("secondaryBtn")

    icon_v2 = get_hd_action_icon("view")
    if icon_v2:
        btn_view_m2.setIcon(icon_v2)
    btn_view_m2.clicked.connect(lambda: afficher_visuel_modele_dialog(2, dlg))
    lay_m2_hdr.addWidget(radio_m2, 1)
    lay_m2_hdr.addWidget(btn_view_m2)

    lbl_m2_desc = QLabel(
        "• <b>Face Avant (Recto) :</b> Descriptif sur la partie gauche, Bon à découper sur la partie droite.<br/>"
        "• <b>Face Arrière (Verso) :</b> Code QR SEPA et instructions placés à l'arrière droite."
    )
    lbl_m2_desc.setObjectName("subText")
    lbl_m2_desc.setWordWrap(True)

    lay_grp_mode.addLayout(lay_m1_hdr)
    lay_grp_mode.addWidget(lbl_m1_desc)
    lay_grp_mode.addLayout(lay_m2_hdr)
    lay_grp_mode.addWidget(lbl_m2_desc)
    form_vbox.addWidget(grp_mode)

    # 5. Modèle PDF de fond
    form_pdf = QFormLayout()
    lay_pdf = QHBoxLayout()
    txt_pdf_path = QLineEdit()
    txt_pdf_path.setReadOnly(True)
    txt_pdf_path.setPlaceholderText("Sélectionnez le fichier PDF modèle de fond de l'association")
    btn_browse_pdf = QPushButton("Parcourir PDF...")
    btn_browse_pdf.setObjectName("secondaryBtn")
    icon_pdf_s = get_hd_action_icon("search")
    if icon_pdf_s:
        btn_browse_pdf.setIcon(icon_pdf_s)

    lbl_pdf_warn = QLabel("")
    lbl_pdf_warn.setWordWrap(True)

    def on_browse_pdf():
        f_path = demander_fichier_asbel(
            dlg,
            "Sélectionner le fichier PDF modèle de fond",
            "Fichiers PDF et Images (*.pdf *.png *.jpg *.jpeg);;Fichiers PDF (*.pdf);;Tous les fichiers (*.*)",
            mode="open",
        )
        if f_path:
            txt_pdf_path.setText(f_path)
            try:
                sz_kb = os.path.getsize(f_path) / 1024.0
                if sz_kb > 500:
                    lbl_pdf_warn.setText(f"<b>Fichier PDF modèle volumineux ({sz_kb:.0f} Ko).</b> Recommandation : moins de 500 Ko.")
                else:
                    lbl_pdf_warn.setText(f"<b>Modèle valide ({sz_kb:.0f} Ko)</b>")
            except Exception:
                lbl_pdf_warn.setText("")

    btn_browse_pdf.clicked.connect(on_browse_pdf)
    lay_pdf.addWidget(txt_pdf_path, 1)
    lay_pdf.addWidget(btn_browse_pdf)
    form_pdf.addRow("5. Modèle PDF de fond (Créé par vos soins) :", lay_pdf)
    form_vbox.addLayout(form_pdf)
    form_vbox.addWidget(lbl_pdf_warn)

    scroll.setWidget(scroll_content)
    main_layout.addWidget(scroll, 1)

    # Boutons d'action
    lay_action_btns = QHBoxLayout()
    btn_gen = QPushButton("Générer et Exporter les Bons de Commande (PDF)...")
    btn_gen.setObjectName("primaryBtn")
    icon_sv = get_hd_action_icon("save")
    if icon_sv:
        btn_gen.setIcon(icon_sv)

    btn_close = QPushButton(I18nManager.tr("cancel"))
    btn_close.setObjectName("cancelBtn")
    icon_cl = get_hd_action_icon("close")
    if icon_cl:
        btn_close.setIcon(icon_cl)
    btn_close.clicked.connect(dlg.reject)

    lay_action_btns.addWidget(btn_gen, 2)
    lay_action_btns.addWidget(btn_close, 1)
    main_layout.addLayout(lay_action_btns)

    def _lire_destinataires(csv_file: str) -> list:
        destinataires = []
        try:
            raw_rows = []
            for enc in ["utf-8-sig", "utf-8", "latin1", "cp1252"]:
                try:
                    with open(csv_file, encoding=enc) as f:
                        sample = f.read(4096)
                        f.seek(0)
                        delim = ";" if sample.count(";") > sample.count(",") else ("," if "," in sample else "\t")
                        reader = list(csv.reader(f, delimiter=delim))
                        if reader:
                            raw_rows = reader
                            break
                except Exception:
                    continue

            def _is_csv_header(row_cells):
                combined = "".join(str(c).lower() for c in row_cells)
                return any(kw in combined for kw in ["nom", "prénom", "prenom", "client", "contact", "email", "adresse", "rue", "famille", "id", "name"])

            for idx_r, row_r in enumerate(raw_rows):
                if not row_r:
                    continue
                cleaned_cells = [str(c).strip() for c in row_r if str(c).strip()]
                if not cleaned_cells:
                    continue
                if idx_r == 0 and _is_csv_header(cleaned_cells):
                    continue
                destinataires.append(" ".join(cleaned_cells))
        except Exception as err:
            _log_ignored(err)
        return destinataires

    def on_generate():
        op_name = txt_op_name.text().strip()
        csv_file = txt_csv_path.text().strip()
        pdf_file = txt_pdf_path.text().strip()
        cat_name = txt_cat.text().strip() or "Ventes"

        if not op_name:
            afficher_message_asbel(dlg, "Information Requise", "Veuillez indiquer le nom de l'événement / motif.", "warning")
            return

        if not csv_file or not os.path.exists(csv_file):
            afficher_message_asbel(dlg, "Fichier Requis", "Veuillez sélectionner un fichier CSV valide des participants.", "warning")
            return

        if not pdf_file or not os.path.exists(pdf_file):
            afficher_message_asbel(dlg, "Modèle Requis", "Veuillez sélectionner un fichier PDF modèle de fond.", "warning")
            return

        if not catalog_items:
            # Produit par défaut si l'utilisateur n'a pas construit de catalogue
            catalog_items.append({"name": "Souscription Événement", "price": 5.0})

        catalog_dict = {item["name"]: float(item["price"]) for item in catalog_items}

        ev_slug = "".join(c if c.isalnum() else "_" for c in op_name).strip("_") or "Campagne"
        nom_defaut = f"bons_commande_{ev_slug}.pdf"
        out_save = demander_fichier_asbel(dlg, "Sauvegarder le fichier PDF de Bons de Commande", "Fichiers PDF (*.pdf)", mode="save", default_name=nom_defaut)

        if not (out_save and out_save.strip()):
            return

        if not out_save.lower().endswith(".pdf"):
            out_save += ".pdf"

        destinataires = _lire_destinataires(csv_file) or ["Participant 1"]

        now_str = datetime.date.today().strftime("%Y-%m-%d")
        main_win = parent_widget.window()
        annee = getattr(main_win, "annee_active", 2026) or 2026

        nouvelles_ventes = []
        for idx_v, name in enumerate(destinataires, 1):
            vcs_str = generer_prochaine_vcs_asbel(annee)
            ref_str = f"BC-{annee}-{idx_v:03d}"

            nouvelles_ventes.append(
                {
                    "reference": ref_str,
                    "date": now_str,
                    "client": name,
                    "motif": op_name,
                    "sous_categorie": cat_name,
                    "montant": 0.0,
                    "vcs": vcs_str,
                    "bon_rendu": "En attente",
                    "statut": "En attente",
                    "articles": {},
                    "catalog": catalog_dict,
                }
            )

        campaigns_data = _get_campaigns_data(parent_widget)
        campaigns_data.extend(nouvelles_ventes)
        _sauvegarder_campagnes(campaigns_data)

        prog_dlg = QDialog(dlg)
        prog_dlg.setWindowTitle("ASB€L — Génération en cours...")
        prog_dlg.setFixedSize(460, 160)
        prog_dlg.setWindowModality(Qt.ApplicationModal)
        appliquer_icone(prog_dlg)

        p_lay = QVBoxLayout(prog_dlg)
        p_lay.setContentsMargins(18, 16, 18, 16)
        p_lay.setSpacing(10)

        lbl_p_title = QLabel("<b>Génération des bons de commande en cours...</b>")
        lbl_p_title.setObjectName("viewTitle")
        lbl_p_title.setAlignment(Qt.AlignCenter)
        p_lay.addWidget(lbl_p_title)

        lbl_p_status = QLabel("Préparation des données et création des QR codes SEPA...")
        lbl_p_status.setObjectName("subText")
        lbl_p_status.setAlignment(Qt.AlignCenter)
        p_lay.addWidget(lbl_p_status)

        p_bar = QProgressBar()
        p_bar.setRange(0, 100)
        p_bar.setValue(0)
        p_lay.addWidget(p_bar)
        prog_dlg.show()
        QApplication.processEvents()

        def update_progress(current, total):
            p_bar.setMaximum(total)
            p_bar.setValue(current)
            lbl_p_status.setText(f"Impression du bulletin {current} / {total} participant(s)...")
            QApplication.processEvents()

        meta = get_asbl_metadata()
        nom_asbel = meta["nom"]
        iban_asbel = meta["iban"]

        m_layout = 1 if radio_m1.isChecked() else 2

        ok, msg = BonCommandePdfExporter.exporter_bons_commande(
            csv_path=csv_file,
            template_pdf_path=pdf_file,
            output_pdf_path=out_save,
            nom_operation=op_name,
            nom_asbl=nom_asbel,
            iban_asbl=iban_asbel,
            mode_layout=m_layout,
            progress_callback=update_progress,
        )

        prog_dlg.accept()

        if ok:
            try:
                doc_dir = SessionManager.get_path("documents")
                doc_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy(out_save, doc_dir / Path(out_save).name)
            except Exception as err:
                _log_ignored(err)

            if on_updated_cb:
                on_updated_cb()
            afficher_message_asbel(dlg, "Bons de Commande PDF Générés", f"{msg}<br><br><b>Fichier PDF enregistré :</b> {Path(out_save).name}", "success")
            dlg.accept()
        else:
            afficher_message_asbel(dlg, "Erreur", msg, "error")

    btn_gen.clicked.connect(on_generate)

    dlg.exec()


# ---------------------------------------------------------------------------
# Rapprochement, synthèse, clôture
# ---------------------------------------------------------------------------
def rapprocher_paiements_vcs_dialog(parent_widget, on_updated_cb=None):
    if not check_exercise_or_prompt(parent_widget, "Rapprochement Automatique des Paiements"):
        return

    campaigns_data = _get_campaigns_data(parent_widget)

    journal_path = SessionManager.get_path("journal.json")
    journal_data = []
    if journal_path.exists():
        try:
            with open(journal_path, encoding="utf-8") as f:
                journal_data = json.load(f)
        except Exception as err:
            _log_ignored(err)

    matches = 0
    for sale in campaigns_data:
        if "Payé" in sale.get("statut", ""):
            continue

        vcs = sale.get("vcs", "")
        client = str(sale.get("client", "")).lower()
        montant = float(sale.get("montant", 0.0))

        for tx in journal_data:
            tx_text = f"{tx.get('libelle', '')} {tx.get('note', '')} {tx.get('tiers', '')}".lower()
            tx_rec = float(tx.get("recette", 0.0))

            # Correspondance VCS, ou à défaut Nom + Montant
            vcs_match = bool(vcs) and vcs.replace("+", "").replace("/", "") in tx_text.replace("+", "").replace("/", "")
            name_match = bool(client) and client in tx_text and abs(tx_rec - montant) < 0.01 and montant > 0
            if vcs_match or name_match:
                sale["statut"] = "Payé (Virement)"
                sale["date_paiement"] = tx.get("date", "")
                matches += 1
                break

    if matches > 0:
        _sauvegarder_campagnes(campaigns_data)
        if on_updated_cb:
            on_updated_cb()
        afficher_message_asbel(parent_widget, "Rapprochement VCS", f"<b>{matches} paiement(s) rapproché(s) automatiquement !</b>", "success")
    else:
        afficher_message_asbel(
            parent_widget, "Rapprochement VCS", "Aucun nouveau paiement correspondant n'a été détecté dans les extraits bancaires importés.", "info"
        )


def synthese_fournisseur_dialog(parent_widget):
    campaigns_data = _get_campaigns_data(parent_widget)
    if not campaigns_data:
        afficher_message_asbel(parent_widget, "Synthèse Fournisseur", "Aucune commande enregistrée pour générer la synthèse fournisseur.", "info")
        return

    motifs = _motifs_campagnes(campaigns_data) or ["Campagne"]

    ev_name, ok = saisir_texte_asbel(parent_widget, "Synthèse Fournisseur", f"Entrez la campagne à synthétiser ({', '.join(motifs)}) :", default_text=motifs[0])
    if not ok or not ev_name:
        return

    items_for_ev = [x for x in campaigns_data if str(x.get("motif", "")).lower() == ev_name.lower()]
    tot_commandes = len(items_for_ev)
    tot_montant = sum(float(x.get("montant", 0.0)) for x in items_for_ev)

    summary_txt = f"<b>Synthèse Fournisseur / Bon Global — {ev_name}</b><br><br>"
    summary_txt += f"• <b>Nombre total de commandes reçues :</b> {tot_commandes}<br>"
    summary_txt += f"• <b>Montant total estimé des ventes :</b> {_fmt_eur(tot_montant)}<br><br>"
    summary_txt += "<b>Détail des destinataires et souscriptions :</b><br>"

    for item in items_for_ev[:10]:
        summary_txt += f"- {item.get('client', '—')} : {_fmt_eur(item.get('montant', 0))} ({item.get('bon_rendu', '—')})<br>"
    if len(items_for_ev) > 10:
        summary_txt += f"<i>... et {len(items_for_ev) - 10} autre(s) commande(s).</i>"

    afficher_message_asbel(parent_widget, "Synthèse Fournisseur", summary_txt, "info")


def cloturer_operation_dialog(parent_widget, on_updated_cb=None):
    if not check_exercise_or_prompt(parent_widget, "Clôture de la Campagne"):
        return

    campaigns_data = _get_campaigns_data(parent_widget)

    motifs = _motifs_campagnes(campaigns_data, actives_seulement=True) or _motifs_campagnes(campaigns_data)
    if not motifs:
        afficher_message_asbel(parent_widget, "Clôture de Campagne", "Aucune campagne active enregistrée à clôturer.", "info")
        return

    ev_name, ok = saisir_texte_asbel(
        parent_widget, "Clôture de Campagne", f"Nom de la campagne à clôturer définitivement ({', '.join(motifs)}) :", default_text=motifs[0]
    )
    if not ok or not ev_name:
        return

    items_ev = [x for x in campaigns_data if str(x.get("motif", "")).lower() == ev_name.lower()]
    for item in items_ev:
        item["cloturee"] = True
        item["statut_campagne"] = "Clôturée"
    _sauvegarder_campagnes(campaigns_data)

    now_str = datetime.date.today().strftime("%d/%m/%Y")
    clean_ev_slug = ev_name.replace(" ", "_").replace("'", "_")
    pj_filename = f"2026-PJ_Bilan_{clean_ev_slug}.pdf"

    target_path = demander_fichier_asbel(
        parent_widget, "Sélectionner l'emplacement de sauvegarde du Bilan de Clôture PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=pj_filename
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".pdf"):
        target_path += ".pdf"

    doc_dir = SessionManager.get_path("documents")
    doc_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = Path(target_path)

    tot_encaisse = sum(float(x.get("montant", 0) or 0) for x in items_ev)

    pdf_content = (
        "======================================================================\n"
        "ASB€L — BILAN DE SYNTHÈSE NUMÉRIQUE DE CLÔTURE DE CAMPAGNE\n"
        "======================================================================\n\n"
        f"Campagne / Motif : {ev_name}\n"
        f"Date de Clôture : {now_str}\n"
        "Statut : CLÔTURÉE ET CERTIFIÉE NUMÉRIQUEMENT\n\n"
        "1. RÉSULTATS FINANCIERS :\n"
        "----------------------------------------------------------------------\n"
        f"Nombre de commandes traitées : {len(items_ev)}\n"
        f"Montant total encaissé : {_fmt_eur(tot_encaisse)}\n\n"
        "2. ATTESTATION DE CONFORMITÉ NUMÉRIQUE :\n"
        "----------------------------------------------------------------------\n"
        "Le présent bilan récapitule l'ensemble des souscriptions et encaissements\n"
        f"réalisés pour la campagne '{ev_name}'. Il est archivé en toute sécurité\n"
        "dans le conteneur d'exercice .asbel et fait office de pièce justificative\n"
        "numérique certifiée pour la comptabilité simplifiée (AR CSA).\n\n"
        "[Document généré automatiquement par ASB€L — Sans signature physique]\n"
    )

    with open(pdf_path, "w", encoding="utf-8") as f:
        f.write(pdf_content)

    journal_path = SessionManager.get_path("journal.json")
    if journal_path.exists():
        try:
            with open(journal_path, encoding="utf-8") as f:
                j_data = json.load(f)
            updated = False
            for tx in j_data:
                if str(tx.get("motif", "")).lower() == ev_name.lower():
                    tx["pj"] = pj_filename
                    updated = True
            if updated:
                with open(journal_path, "w", encoding="utf-8") as f:
                    json.dump(j_data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            _log_ignored(err)

    if on_updated_cb:
        on_updated_cb()

    afficher_message_asbel(
        parent_widget,
        "Campagne Clôturée",
        f"<b>La campagne '{ev_name}' a été clôturée avec succès !</b><br><br>"
        f"<b>Bilan de synthèse numérique généré :</b> {pj_filename}<br>"
        f"Ce document a été automatiquement rattaché comme pièce justificative aux écritures comptables liées.",
        "success",
    )


# ---------------------------------------------------------------------------
# Suppression
# ---------------------------------------------------------------------------
def supprimer_campagne_ou_bon_dialog(parent_widget, on_updated_cb=None):
    campaigns_data = _get_campaigns_data(parent_widget)
    if not campaigns_data:
        afficher_message_asbel(parent_widget, "Suppression", "Aucune commande enregistrée à supprimer.", "info")
        return

    # Le tableau de la vue peut être filtré : l'index de ligne se rapporte à la liste affichée.
    affichees = getattr(parent_widget, "filtered_campaigns_data", None)
    if not isinstance(affichees, list):
        affichees = campaigns_data

    selected_item = None
    mat_tbl = getattr(parent_widget, "mat_tbl", None)
    container = getattr(parent_widget, "container", None)
    if mat_tbl is not None:
        tbl_w = mat_tbl.get_widget(container)
        cur_row = tbl_w.currentRow() if tbl_w else -1
        if 0 <= cur_row < len(affichees):
            selected_item = affichees[cur_row]

    dlg = DialogManager.create_dialog(parent_widget, "Supprimer Campagne ou Bon de Commande")
    dlg.setWindowTitle("ASB€L — Supprimer Campagne ou Bon de Commande")
    dlg.resize(500, 260)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 16, 18, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Supprimer Campagne ou Bon de Commande</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel("<b>Que souhaitez-vous supprimer ?</b><br>Choisissez entre la suppression de la ligne sélectionnée dans le tableau ou d'une campagne entière.")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    btn_lay = QVBoxLayout()
    btn_lay.setSpacing(8)

    btn_del_line = QPushButton("Supprimer uniquement la commande sélectionnée")
    if selected_item:
        ref = selected_item.get("reference", "Ligne")
        cli = selected_item.get("client", "Client")
        btn_del_line.setText(f"Supprimer la commande {ref} ({cli})")
        btn_del_line.setObjectName("dangerBtn")
    else:
        btn_del_line.setEnabled(False)
        btn_del_line.setObjectName("secondaryBtn")
    icon_btn_del_line = get_hd_action_icon("delete")
    if icon_btn_del_line:
        btn_del_line.setIcon(icon_btn_del_line)

    btn_del_camp = QPushButton("Supprimer UNE CAMPAGNE ENTIÈRE...")
    btn_del_camp.setObjectName("dangerBtn")
    icon_btn_del_camp = get_hd_action_icon("delete")
    if icon_btn_del_camp:
        btn_del_camp.setIcon(icon_btn_del_camp)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_cl = get_hd_action_icon("close")
    if icon_cl:
        btn_cancel.setIcon(icon_cl)

    btn_lay.addWidget(btn_del_line)
    btn_lay.addWidget(btn_del_camp)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    choice = [None]

    def on_del_line():
        choice[0] = "line"
        dlg.accept()

    def on_del_camp():
        choice[0] = "camp"
        dlg.accept()

    btn_del_line.clicked.connect(on_del_line)
    btn_del_camp.clicked.connect(on_del_camp)
    btn_cancel.clicked.connect(dlg.reject)

    if dlg.exec() != QDialog.Accepted:
        return

    if choice[0] == "line" and selected_item:
        if demander_confirmation_asbel(
            parent_widget,
            "Confirmation de Suppression",
            f"<b>Voulez-vous vraiment supprimer la commande {selected_item.get('reference')} ({selected_item.get('client')}) ?</b>",
        ):
            campaigns_data.remove(selected_item)
            _sauvegarder_campagnes(campaigns_data)
            if on_updated_cb:
                on_updated_cb()
            afficher_message_asbel(parent_widget, "Suppression", "La commande a été supprimée.", "success")

    elif choice[0] == "camp":
        motifs = _motifs_campagnes(campaigns_data, defaut="Campagne") or ["Campagne"]

        ev_name, ok = saisir_texte_asbel(
            parent_widget, "Supprimer une Campagne Entière", f"Nom de la campagne à supprimer intégralement ({', '.join(motifs)}) :", default_text=motifs[0]
        )
        if (
            ok
            and ev_name
            and demander_confirmation_asbel(
                parent_widget,
                "Confirmation de Suppression d'une Campagne",
                f"<b>Voulez-vous vraiment supprimer TOUTES les commandes de la campagne '{ev_name}' ?</b>",
            )
        ):
            # Modification en place : la liste est partagée avec la vue appelante
            campaigns_data[:] = [x for x in campaigns_data if str(x.get("motif", "")).lower() != ev_name.lower()]
            _sauvegarder_campagnes(campaigns_data)
            if on_updated_cb:
                on_updated_cb()
            afficher_message_asbel(parent_widget, "Suppression de Campagne", f"La campagne '{ev_name}' et ses commandes ont été supprimées.", "success")


# ---------------------------------------------------------------------------
# Export / fusion nomade
# ---------------------------------------------------------------------------
def exporter_nomade_dialog(parent_widget):
    campaigns_data = _get_campaigns_data(parent_widget)

    target_path = demander_fichier_asbel(
        parent_widget,
        "Sélectionner l'emplacement d'export de la Campagne Nomade",
        "Fichiers JSON Nomades (*.json)",
        mode="save",
        default_name="campagne_nomade_export.json",
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".json"):
        target_path += ".json"

    try:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(campaigns_data, f, indent=2, ensure_ascii=False)

        s_file = SessionManager.get_path("campagne_nomade_export.json")
        shutil.copy(target_path, s_file)

        afficher_message_asbel(
            parent_widget, "Export Campagne Nomade", f"<b>Campagne nomade exportée avec succès !</b><br><br><b>Emplacement :</b><br>{target_path}", "success"
        )
    except Exception as e:
        afficher_message_asbel(parent_widget, "Erreur", f"Erreur lors de l'export nomade : {e}", "error")


def fusionner_nomade_dialog(parent_widget, on_updated_cb=None):
    sel = demander_fichier_asbel(parent_widget, "Fusionner Campagne Nomade", "Fichiers JSON Nomades (*.json)", mode="open")
    if sel and os.path.exists(sel):
        try:
            with open(sel, encoding="utf-8") as f:
                nomade_data = json.load(f)
            if isinstance(nomade_data, list):
                campaigns_data = _get_campaigns_data(parent_widget)
                campaigns_data.extend(nomade_data)
                _sauvegarder_campagnes(campaigns_data)
                if on_updated_cb:
                    on_updated_cb()
                afficher_message_asbel(
                    parent_widget, "Fusion Campagne Nomade", f"<b>{len(nomade_data)} commande(s) de campagne fusionnée(s) avec succès !</b>", "success"
                )
        except Exception as e:
            afficher_message_asbel(parent_widget, "Erreur", f"Erreur lors de la fusion : {e}", "error")
