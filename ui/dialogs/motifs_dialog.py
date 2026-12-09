from core.managers.i18n import I18nManager
from ui.managers import DialogManager
from ui.managers import create_button
"""
Éditeur de Motifs et Sous-catégories d'Opérations — ASB€L v0.6.5
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json
from ui.qt_compat import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QPushButton, QGroupBox, QInputDialog, QMessageBox, Qt
)
from core.storage.session import SessionManager
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from ui.dialogs.messages import afficher_message_asbel

DEFAULT_MOTIFS_CATEGORIES = {
    "Cotisations": [
        "Cotisation membre effectif",
        "Adhésion membre adhérent",
        "Cotisation de soutien",
        "Appel annuel"
    ],
    "Événements et Fêtes": [
        "Achat fournitures et denrées",
        "Recette bar et buvette",
        "Entrée et Billetterie",
        "Commande traiteur",
        "Vente boissons et snacks",
        "Location de salle"
    ],
    "Fournitures et Fonctionnement": [
        "Papeterie et Imprimerie",
        "Petit équipement",
        "Achats divers",
        "Abonnement internet et téléphone",
        "Fournitures de bureau"
    ],
    "Assurances et Administration": [
        "Assurance RC et Accident",
        "Frais de publication Moniteur Belge",
        "Frais postaux et timbres",
        "Honoraires et Greffe",
        "Registre UBO"
    ],
    "Frais bancaires": [
        "Carte de débit",
        "Forfait mensuel de compte",
        "Frais d'extrait et tenues de compte"
    ]
}

MODELES_MOTIFS_PREDEFINIS = {
    "Nano-ASBL Générale / École / Parents d'élèves": DEFAULT_MOTIFS_CATEGORIES,
    "ASBL Sportive et Loisirs": {
        "Cotisations et Licences": ["Cotisation membre", "Licence fédération", "Assurance sportive"],
        "Frais bancaires": ["Carte de débit", "Forfait mensuel"],
        "Compétitions et Stages": ["Frais d'inscription", "Arbitrage et Officiels", "Stage vacances", "Vente équipements"],
        "Infrastructures et Matériel": ["Location salle et terrain", "Achat matériel sportif", "Entretien"],
        "Événements et Buvette": ["Vente boissons et snacks", "Tournoi annuel", "Sponsors"]
    },
    "ASBL Culturelle et Artistique": {
        "Cotisations et Stages": ["Cotisation membre", "Frais d'atelier et stage"],
        "Frais bancaires": ["Carte de débit", "Forfait mensuel"],
        "Spectacles et Expositions": ["Billetterie", "Droits d'auteur et SABAM", "Cachets et Remboursements", "Location matériel"],
        "Communication et Admin": ["Impression affiches et flyers", "Site web et domaine", "Subsides et Subventions"]
    }
}

def charger_motifs_categories() ->dict:
    p = SessionManager.get_path("motifs_categories.json")
    if p.exists():
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and data:
                    return data
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans motifs_dialog.py: {err}")

            except Exception:

                pass
    return {k: list(v) for k, v in DEFAULT_MOTIFS_CATEGORIES.items()}

def sauvegarder_motifs_categories(motifs_dict: dict):
    p = SessionManager.get_path("motifs_categories.json")
    try:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(motifs_dict, f, indent=2, ensure_ascii=False)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans motifs_dialog.py: {err}")

        except Exception:

            pass

def ajouter_ou_mettre_a_jour_motif_categorie(motif: str, sous_categorie: str = ""):
    m_clean = str(motif or "").strip()
    s_clean = str(sous_categorie or "").strip()
    if not m_clean:
        return
    data = charger_motifs_categories()
    if m_clean not in data:
        data[m_clean] = []
    if s_clean and s_clean not in data[m_clean]:
        data[m_clean].append(s_clean)
    sauvegarder_motifs_categories(data)

def editer_motifs_categories_dialog(parent_widget) ->bool:
    """
    Ouvre l'éditeur interactif de Motifs et Sous-catégories d'opérations.
    Permet de gérer la liaison dynamique entre Natures et Sous-catégories.
    """
    local_motifs = charger_motifs_categories()

    dlg = DialogManager.create_dialog(parent_widget, "️ Gestionnaire des Motifs et Sous-catégories")

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 18, 18, 18)
    main_lay.setSpacing(12)

    hdr = QLabel("<b>️ Gestionnaire des Motifs et Sous-catégories d'Opérations</b>")
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    sub = QLabel("<i>Définissez les motifs principaux (natures d'opérations) et associez-y leurs sous-catégories. Lors de la saisie d'une écriture, le choix du motif adaptera automatiquement la liste des sous-catégories.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_lay.addWidget(sub)

    grp = QGroupBox("Motifs et Sous-catégories associées")
    grp_lay = QHBoxLayout(grp)
    grp_lay.setSpacing(14)

    # Gauche : Liste des Motifs
    lay_left = QVBoxLayout()
    lay_left.addWidget(QLabel("<b>Motifs d'opérations (Natures) :</b>"))

    list_motifs_w = QListWidget()
    lay_left.addWidget(list_motifs_w, 1)

    lay_btn_m = QHBoxLayout()
    btn_add_m = QPushButton("Ajouter")
    btn_add_m.setObjectName("primaryBtn")
    icon_btn_add_m = get_hd_action_icon("add")
    if icon_btn_add_m: btn_add_m.setIcon(icon_btn_add_m)
    btn_ren_m = QPushButton("Renommer")
    btn_ren_m.setObjectName("secondaryBtn")
    icon_btn_ren_m = get_hd_action_icon("edit")
    if icon_btn_ren_m: btn_ren_m.setIcon(icon_btn_ren_m)
    btn_del_m = QPushButton("Supprimer")
    btn_del_m.setObjectName("secondaryBtn")
    icon_btn_del_m = get_hd_action_icon("delete")
    if icon_btn_del_m: btn_del_m.setIcon(icon_btn_del_m)

    lay_btn_m.addWidget(btn_add_m)
    lay_btn_m.addWidget(btn_ren_m)
    lay_btn_m.addWidget(btn_del_m)
    lay_left.addLayout(lay_btn_m)

    btn_preset = create_button("Charger un modèle prédéfini...", role="secondary", icon="import")
    lay_left.addWidget(btn_preset)

    grp_lay.addLayout(lay_left, 1)

    # Droite : Liste des Sous-catégories
    lay_right = QVBoxLayout()
    lay_right.addWidget(QLabel("<b>Sous-catégories rattachées :</b>"))

    list_cats_w = QListWidget()
    lay_right.addWidget(list_cats_w, 1)

    lay_btn_c = QHBoxLayout()
    btn_add_c = QPushButton("Ajouter")
    btn_add_c.setObjectName("primaryBtn")
    icon_btn_add_c = get_hd_action_icon("add")
    if icon_btn_add_c: btn_add_c.setIcon(icon_btn_add_c)
    btn_ren_c = QPushButton("Renommer")
    btn_ren_c.setObjectName("secondaryBtn")
    icon_btn_ren_c = get_hd_action_icon("edit")
    if icon_btn_ren_c: btn_ren_c.setIcon(icon_btn_ren_c)
    btn_del_c = QPushButton("Supprimer")
    btn_del_c.setObjectName("secondaryBtn")
    icon_btn_del_c = get_hd_action_icon("delete")
    if icon_btn_del_c: btn_del_c.setIcon(icon_btn_del_c)

    lay_btn_c.addWidget(btn_add_c)
    lay_btn_c.addWidget(btn_ren_c)
    lay_btn_c.addWidget(btn_del_c)
    lay_right.addLayout(lay_btn_c)

    grp_lay.addLayout(lay_right, 1)
    main_lay.addWidget(grp)

    def rafraichir_motifs():
        list_motifs_w.clear()
        for m in sorted(local_motifs.keys()):
            list_motifs_w.addItem(m)
        if list_motifs_w.count() >0:
            list_motifs_w.setCurrentRow(0)

    def rafraichir_categories():
        list_cats_w.clear()
        sel = list_motifs_w.selectedItems()
        if not sel:
            return
        m_sel = sel[0].text()
        cats = local_motifs.get(m_sel, [])
        for c in sorted(cats):
            list_cats_w.addItem(c)

    list_motifs_w.itemSelectionChanged.connect(rafraichir_categories)

    def on_add_motif():
        val, ok = QInputDialog.getText(dlg, "Nouveau Motif", "Intitulé du motif principal (ex. Événements et Fêtes) :")
        if ok and val.strip():
            m_clean = val.strip()
            if m_clean not in local_motifs:
                local_motifs[m_clean] = []
                rafraichir_motifs()

    def on_ren_motif():
        sel = list_motifs_w.selectedItems()
        if not sel:
            return
        m_old = sel[0].text()
        val, ok = QInputDialog.getText(dlg, "Renommer Motif", f"Nouveau nom pour '{m_old}':", QLineEdit.Normal, m_old)
        if ok and val.strip() and val.strip() != m_old:
            m_new = val.strip()
            local_motifs[m_new] = local_motifs.pop(m_old)
            rafraichir_motifs()

    def on_del_motif():
        sel = list_motifs_w.selectedItems()
        if not sel:
            return
        m_sel = sel[0].text()
        rep = QMessageBox.question(dlg, "Suppression Motif", f"Supprimer le motif '{m_sel}'et ses sous-catégories ?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if rep == QMessageBox.Yes:
            local_motifs.pop(m_sel, None)
            rafraichir_motifs()

    def on_add_cat():
        sel = list_motifs_w.selectedItems()
        if not sel:
            afficher_message_asbel(dlg, "Sélection requise", "Veuillez d'abord sélectionner un motif dans la liste de gauche.", "info")
            return
        m_sel = sel[0].text()
        val, ok = QInputDialog.getText(dlg, "Nouvelle Sous-catégorie", f"Sous-catégorie à ajouter sous '{m_sel}':")
        if ok and val.strip():
            c_clean = val.strip()
            if c_clean not in local_motifs[m_sel]:
                local_motifs[m_sel].append(c_clean)
                rafraichir_categories()

    def on_ren_cat():
        sel_m = list_motifs_w.selectedItems()
        sel_c = list_cats_w.selectedItems()
        if not sel_m or not sel_c:
            return
        m_sel = sel_m[0].text()
        c_old = sel_c[0].text()
        val, ok = QInputDialog.getText(dlg, "Renommer Sous-catégorie", f"Nouveau nom pour '{c_old}':", QLineEdit.Normal, c_old)
        if ok and val.strip() and val.strip() != c_old:
            c_new = val.strip()
            idx = local_motifs[m_sel].index(c_old)
            local_motifs[m_sel][idx] = c_new
            rafraichir_categories()

    def on_del_cat():
        sel_m = list_motifs_w.selectedItems()
        sel_c = list_cats_w.selectedItems()
        if not sel_m or not sel_c:
            return
        m_sel = sel_m[0].text()
        c_sel = sel_c[0].text()
        if c_sel in local_motifs[m_sel]:
            local_motifs[m_sel].remove(c_sel)
            rafraichir_categories()

    def on_load_preset():
        items_preset = list(MODELES_MOTIFS_PREDEFINIS.keys())
        item, ok = QInputDialog.getItem(dlg, "Modèle de Motifs", "Choisir un modèle d'activité prédéfini :", items_preset, 0, False)
        if ok and item in MODELES_MOTIFS_PREDEFINIS:
            for m, c_list in MODELES_MOTIFS_PREDEFINIS[item].items():
                if m not in local_motifs:
                    local_motifs[m] = list(c_list)
                else:
                    for c in c_list:
                        if c not in local_motifs[m]:
                            local_motifs[m].append(c)
            rafraichir_motifs()
            afficher_message_asbel(dlg, "Modèle Appliqué", f"Le modèle <b>'{item}'</b>a été importé avec succès !", "success")

    btn_add_m.clicked.connect(on_add_motif)
    btn_ren_m.clicked.connect(on_ren_motif)
    btn_del_m.clicked.connect(on_del_motif)

    btn_add_c.clicked.connect(on_add_cat)
    btn_ren_c.clicked.connect(on_ren_cat)
    btn_del_c.clicked.connect(on_del_cat)

    btn_preset.clicked.connect(on_load_preset)

    rafraichir_motifs()

    btn_save = QPushButton("Enregistrer la Structure")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save: btn_save.setIcon(icon_btn_save)

    def valider_sauvegarde():
        sauvegarder_motifs_categories(local_motifs)
        afficher_message_asbel(dlg, "Motifs Enregistrés", "Structure des Motifs et Sous-catégories enregistrée avec succès !", "success")
        dlg.accept()

    btn_save.clicked.connect(valider_sauvegarde)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel: btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_cancel, 1)
    main_lay.addLayout(b_lay)

    return (dlg.exec() == QDialog.Accepted)