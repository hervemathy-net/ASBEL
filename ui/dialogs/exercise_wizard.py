from core.managers.i18n import I18nManager
from ui.managers import DialogManager, create_button

"""
Exercise Wizard — Assistant pas-à-pas de création/reprise d'exercice comptable .asbel
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import shutil
import tempfile
from pathlib import Path

from core.storage.container import AsbelContainerManager
from core.storage.session import SessionManager
from ui.dialogs.messages import afficher_message_asbel, demander_fichier_asbel
from ui.qt_compat import (
    QCheckBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import get_hd_action_icon


def check_exercise_or_prompt(widget, action_title: str = "cette action", allow_frozen: bool = False) ->bool:
    """
    Vérifie si un exercice comptable est ouvert (.asbel) et s'il est dégelé pour les opérations de modification.
    """
    main_win = widget.window()
    has_ex = getattr(main_win, 'active_asbel_file', None) is not None
    if not has_ex:
        dlg = DialogManager.create_dialog(widget, "Exercice Comptable Requis")

        lay = QVBoxLayout(dlg)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(12)

        hdr = QLabel("<b>️ Aucun exercice comptable ouvert</b>")
        hdr.setObjectName("viewTitle")
        lay.addWidget(hdr)

        msg = QLabel(
            f"L'action <b>'{action_title}'</b>nécessite un exercice comptable actif (.asbel).<br><br>"
            f"Voulez-vous ouvrir un exercice existant ou en créer un nouveau ?"
        )
        msg.setWordWrap(True)
        lay.addWidget(msg)

        btn_lay = QHBoxLayout()
        btn_open = create_button(f"{I18nManager.tr('open')} (.asbel)", role="primary", icon="open", on_click=on_open)
        btn_new = create_button(f"{I18nManager.tr('new')} (.asbel)", role="primary", icon="new", on_click=on_new)
        btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

        choice = [None]

        def on_open():
            choice[0] = 'open'
            dlg.accept()

        def on_new():
            choice[0] = 'new'
            dlg.accept()

        btn_open.clicked.connect(on_open)
        btn_new.clicked.connect(on_new)
        btn_cancel.clicked.connect(dlg.reject)

        btn_lay.addWidget(btn_open)
        btn_lay.addWidget(btn_new)
        btn_lay.addWidget(btn_cancel)
        lay.addLayout(btn_lay)

        dlg.exec()

        if choice[0] == 'open':
            if hasattr(main_win, 'ouvrir_exercice'):
                main_win.ouvrir_exercice()
        elif choice[0] == 'new':
            assistant_nouveau_conteneur_qt(widget)
        return False

    # Vérification de l'état gelé
    is_frozen = getattr(main_win, 'exercice_gele', False)
    if is_frozen and not allow_frozen:
        afficher_message_asbel(
            widget,
            "Exercice Gelé",
            f"️ <b>L'exercice comptable est actuellement GELÉ (lecture seule).</b><br><br>"
            f"L'action <b>'{action_title}'</b>est bloquée pour préserver l'intégrité de cet exercice clôturé.<br><br>"
            f"Pour effectuer cette modification, veuillez d'abord dégeler l'exercice via le bouton <b>'Gelé /  Dégelé'</b>dans la barre supérieure.",
            "warning"
        )
        return False

    return True

def assistant_nouveau_conteneur_qt(parent_widget):
    """
    Assistant pas-à-pas (Wizard) pour la création d'un nouvel exercice comptable (.asbel).
    Permet de choisir l'année, offre l'option de reporter automatiquement les données
    de l'exercice précédent et permet la sélection individuelle des fichiers annexes à importer.
    """
    main_win = parent_widget.window()
    active_asbel = getattr(main_win, "active_asbel_file", None)
    annee_actuelle = getattr(main_win, "annee_active", 2026)
    nouvelle_annee_default = int(annee_actuelle or 2026) + 1

    dlg = DialogManager.create_dialog(parent_widget, "Assistant de Création d'un Nouvel Exercice")

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(16, 16, 16, 16)
    main_lay.setSpacing(10)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(0, 0, 0, 0)
    s_lay.setSpacing(14)

    hdr = QLabel("<b>Assistant de Création d'un Nouvel Exercice (.asbel)</b>")
    hdr.setObjectName("viewTitle")
    s_lay.addWidget(hdr)

    sub = QLabel("<i>Préparez l'exercice comptable de la nouvelle année. Vous pouvez reporter les données et choisir individuellement les fichiers annexes à importer.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    s_lay.addWidget(sub)

    # 1. Année de l'exercice
    grp_year = QGroupBox("1. Année du nouvel exercice")
    y_lay = QFormLayout(grp_year)
    spin_year = QSpinBox()
    spin_year.setRange(2000, 2099)
    spin_year.setValue(nouvelle_annee_default)
    spin_year.setMinimumHeight(34)
    y_lay.addRow("Année de l'exercice comptable :", spin_year)
    s_lay.addWidget(grp_year)

    # 2. Option de démarrage
    grp_mode = QGroupBox("2. Mode de démarrage de l'exercice")
    m_lay = QVBoxLayout(grp_mode)
    m_lay.setSpacing(8)

    rad_import = QRadioButton("Reporter et reprendre les données d'un exercice précédent (Recommandé)")
    rad_import.setChecked(True)
    rad_blank = QRadioButton("Démarrer un exercice totalement vierge (Nouvelle ASBL)")

    m_lay.addWidget(rad_import)
    m_lay.addWidget(rad_blank)
    s_lay.addWidget(grp_mode)

    # Groupe pour exercice vierge : Déclaration du solde initial au 01/01
    grp_blank_balances = QGroupBox("Déclaration des soldes initiaux au 01/01")
    f_blank = QFormLayout(grp_blank_balances)
    spin_init_bank = QDoubleSpinBox()
    spin_init_bank.setRange(0.0, 9999999.0)
    spin_init_bank.setDecimals(2)
    spin_init_bank.setSuffix("€")
    spin_init_bank.setMinimumHeight(34)

    spin_init_cash = QDoubleSpinBox()
    spin_init_cash.setRange(0.0, 9999999.0)
    spin_init_cash.setDecimals(2)
    spin_init_cash.setSuffix("€")
    spin_init_cash.setMinimumHeight(34)

    f_blank.addRow("Solde initial Banque au 01/01 (€) :", spin_init_bank)
    f_blank.addRow("Solde initial Caisse espèces au 01/01 (€) :", spin_init_cash)
    grp_blank_balances.setVisible(False)
    s_lay.addWidget(grp_blank_balances)

    # 3. Source et Données de reprise
    grp_opts = QGroupBox("3. Éléments et métadonnées à reporter")
    opts_lay = QVBoxLayout(grp_opts)
    opts_lay.setSpacing(10)

    chk_meta = QCheckBox("Coordonnées de l'ASBL et Métadonnées (Nom, BCE, IBAN)")
    chk_meta.setChecked(True)

    chk_solde = QCheckBox("Report à Nouveau du solde de trésorerie (Banque et Caisse) au 01/01")
    chk_solde.setChecked(True)

    chk_membres = QCheckBox("Registre des Membres et Cotisations")
    chk_membres.setChecked(True)

    chk_gov = QCheckBox("Modèles et PV de Gouvernance")
    chk_motifs_cats = QCheckBox("Modèle de Motifs et Sous-catégories d'opérations")
    chk_motifs_cats.setChecked(True)
    chk_gov.setChecked(True)

    chk_models = QCheckBox("Modèles d'importation bancaire personnalisés (CSV)")
    chk_models.setChecked(True)

    for chk in [chk_meta, chk_solde, chk_membres, chk_gov, chk_models]:
        opts_lay.addWidget(chk)

    s_lay.addWidget(grp_opts)

    # 4. Fichiers annexes et Pièces justificatives à importer
    grp_annexes = QGroupBox("4. Sélection des fichiers annexes et pièces à importer")
    annexes_lay = QVBoxLayout(grp_annexes)
    annexes_lay.setSpacing(10)

    # Ligne de désignation du fichier source
    src_lay = QHBoxLayout()
    src_lay.setSpacing(8)
    lbl_src_title = QLabel("Exercice source :")

    txt_src_file = QLineEdit()
    txt_src_file.setReadOnly(True)
    txt_src_file.setMinimumHeight(36)
    if active_asbel and os.path.exists(active_asbel):
        txt_src_file.setText(str(active_asbel))
    else:
        txt_src_file.setText("Aucun exercice actuellement ouvert")

    btn_browse_src = create_button("Parcourir...", role="primary", icon="open", tooltip="Sélectionner un autre conteneur .asbel comme source")
    btn_browse_src.setMinimumWidth(135)
    btn_browse_src.setMinimumHeight(36)
    if hasattr(QSizePolicy, "Fixed"):
        btn_browse_src.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    src_lay.addWidget(lbl_src_title)
    src_lay.addWidget(txt_src_file, 1)
    src_lay.addWidget(btn_browse_src)
    annexes_lay.addLayout(src_lay)

    lbl_annexes_info = QLabel("<b>Fichiers annexes et documents joints détectés (hors pièces justificatives) :</b>")
    annexes_lay.addWidget(lbl_annexes_info)

    # Boutons Tout Sélectionner / Tout Désélectionner
    btn_sel_lay = QHBoxLayout()
    btn_sel_all = QPushButton("Tout sélectionner")
    btn_sel_all.setObjectName("secondaryBtn")
    ic_sa = get_hd_action_icon("check")
    if ic_sa: btn_sel_all.setIcon(ic_sa)
    btn_desel_all = QPushButton("Tout désélectionner")
    btn_desel_all.setObjectName("secondaryBtn")
    ic_dsa = get_hd_action_icon("cancel")
    if ic_dsa: btn_desel_all.setIcon(ic_dsa)

    btn_sel_lay.addWidget(btn_sel_all)
    btn_sel_lay.addWidget(btn_desel_all)
    btn_sel_lay.addStretch()
    annexes_lay.addLayout(btn_sel_lay)

    # Liste des fichiers annexes réactive
    list_annexes = QListWidget()
    list_annexes.setMaximumHeight(170)

    def detecter_et_lister_fichiers_annexes(src_path_str):
        list_annexes.clear()
        if not src_path_str or src_path_str == "Aucun exercice actuellement ouvert"or not os.path.exists(src_path_str):
            item = QListWidgetItem("ℹ️ Aucun exercice source sélectionné")
            if hasattr(Qt, "ItemIsEnabled"):
                item.setFlags(item.flags() & ~Qt.ItemIsEnabled)
            list_annexes.addItem(item)
            return

        try:
            tmp_src = tempfile.mkdtemp(prefix="asbel_detect_")
            import zipfile
            with zipfile.ZipFile(src_path_str, 'r') as zip_ref:
                zip_ref.extractall(tmp_src)

            doc_dir = Path(tmp_src) / "documents"
            found_any = False
            if doc_dir.exists():
                for f in doc_dir.glob("*"):
                    if f.is_file() and not f.name.startswith("pj_"):
                        item = QListWidgetItem(f.name)
                        if hasattr(Qt, "ItemIsUserCheckable"):
                            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                            item.setCheckState(Qt.Checked)
                        list_annexes.addItem(item)
                        found_any = True

            if not found_any:
                item = QListWidgetItem("ℹ️ Aucune pièce ou document annexe trouvé dans l'exercice source")
                if hasattr(Qt, "ItemIsEnabled"):
                    item.setFlags(item.flags() & ~Qt.ItemIsEnabled)
                list_annexes.addItem(item)

            shutil.rmtree(tmp_src, ignore_errors=True)
        except Exception:
            item = QListWidgetItem("️ Impossible de lire les fichiers de cet exercice source")
            if hasattr(Qt, "ItemIsEnabled"):
                item.setFlags(item.flags() & ~Qt.ItemIsEnabled)
            list_annexes.addItem(item)

    detecter_et_lister_fichiers_annexes(txt_src_file.text())

    def parcourir_source():
        sel = demander_fichier_asbel(dlg, "Sélectionner un exercice source (.asbel)", "Conteneurs d'exercice ASB€L (*.asbel *.zip)", mode="open")
        if sel and os.path.exists(sel):
            txt_src_file.setText(sel)
            detecter_et_lister_fichiers_annexes(sel)

    btn_browse_src.clicked.connect(parcourir_source)

    def selectionner_tout_annexes():
        for i in range(list_annexes.count()):
            it = list_annexes.item(i)
            if hasattr(Qt, "ItemIsUserCheckable") and (it.flags() & Qt.ItemIsUserCheckable):
                it.setCheckState(Qt.Checked)

    def deselectionner_tout_annexes():
        for i in range(list_annexes.count()):
            it = list_annexes.item(i)
            if hasattr(Qt, "ItemIsUserCheckable") and (it.flags() & Qt.ItemIsUserCheckable):
                it.setCheckState(Qt.Unchecked)

    btn_sel_all.clicked.connect(selectionner_tout_annexes)
    btn_desel_all.clicked.connect(deselectionner_tout_annexes)

    annexes_lay.addWidget(list_annexes)
    s_lay.addWidget(grp_annexes)

    def toggle_mode():
        is_imp = rad_import.isChecked()
        grp_opts.setVisible(is_imp)
        grp_annexes.setVisible(is_imp)
        grp_blank_balances.setVisible(not is_imp)

    rad_import.toggled.connect(toggle_mode)
    rad_blank.toggled.connect(toggle_mode)

    scroll.setWidget(scroll_content)
    main_lay.addWidget(scroll, 1)

    def valider_et_creer():
        new_year = spin_year.value()
        is_import = rad_import.isChecked()
        src_file = txt_src_file.text().strip()

        if is_import and (not src_file or src_file == "Aucun exercice actuellement ouvert"or not os.path.exists(src_file)):
            afficher_message_asbel(dlg, "Fichier Source Requis", "️ Veuillez sélectionner un exercice source (.asbel) pour le report de données.", "warning")
            return

        sel_dest = demander_fichier_asbel(
            dlg,
            f"Enregistrer le nouvel exercice {new_year}",
            "Conteneurs d'exercice ASB€L (*.asbel)",
            mode="save",
            default_name=f"exercice_{new_year}.asbel"
        )
        if not sel_dest:
            return

        if not sel_dest.lower().endswith(".asbel") and not sel_dest.lower().endswith(".zip"):
            sel_dest += ".asbel"

        tmp_dir = tempfile.mkdtemp(prefix=f"asbel_new_{new_year}_")

        fichiers_annexes_coches = []
        for i in range(list_annexes.count()):
            it = list_annexes.item(i)
            if hasattr(Qt, "ItemIsUserCheckable") and (it.flags() & Qt.ItemIsUserCheckable):
                if it.checkState() == Qt.Checked:
                    fichiers_annexes_coches.append(it.text())

        meta_data = {
            "annee": new_year,
            "asbl_name": "Votre Nano-ASBL",
            "bce": "0000.000.000",
            "iban": "BE00 0000 0000 0000",
            "description": f"Exercice comptable {new_year}",
            "solde_initial_banque": 0.0,
            "solde_initial_caisse": 0.0
        }

        if not is_import:
            meta_data["solde_initial_banque"] = spin_init_bank.value()
            meta_data["solde_initial_caisse"] = spin_init_cash.value()
            if chk_models.isChecked() and SessionManager.get_path("import_models.json").exists():
                try:
                    shutil.copy(SessionManager.get_path("import_models.json"), Path(tmp_dir) / "import_models.json")
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                    except Exception:

                        pass

            if chk_motifs_cats.isChecked() and SessionManager.get_path("motifs_categories.json").exists():
                try:
                    shutil.copy(SessionManager.get_path("motifs_categories.json"), Path(tmp_dir) / "motifs_categories.json")
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                    except Exception:

                        pass
        else:
            if src_file and os.path.exists(src_file):
                src_tmp = tempfile.mkdtemp(prefix="asbel_src_import_")
                try:
                    import zipfile
                    with zipfile.ZipFile(src_file, 'r') as z_src:
                        z_src.extractall(src_tmp)

                    src_p = Path(src_tmp)

                    if chk_meta.isChecked() and (src_p / "meta.json").exists():
                        try:
                            with open(src_p / "meta.json", "r", encoding="utf-8") as f:
                                m_src = json.load(f)
                            meta_data["asbl_name"] = m_src.get("asbl_name", meta_data["asbl_name"])
                            meta_data["bce"] = m_src.get("bce", meta_data["bce"])
                            meta_data["iban"] = m_src.get("iban", meta_data["iban"])
                            meta_data["description"] = m_src.get("description", meta_data["description"])
                        except Exception as err:

                            try:

                                
                                SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                            except Exception:

                                pass

                    if chk_membres.isChecked() and (src_p / "membres.json").exists():
                        try:
                            shutil.copy(src_p / "membres.json", Path(tmp_dir) / "membres.json")
                        except Exception as err:

                            try:

                                
                                SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                            except Exception:

                                pass

                    if chk_gov.isChecked() and (src_p / "governance.json").exists():
                        try:
                            shutil.copy(src_p / "governance.json", Path(tmp_dir) / "governance.json")
                        except Exception as err:

                            try:

                                
                                SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                            except Exception:

                                pass

                    if chk_models.isChecked():
                        if (src_p / "import_models.json").exists():
                            try:
                                shutil.copy(src_p / "import_models.json", Path(tmp_dir) / "import_models.json")
                            except Exception as err:

                                try:

                                    
                                    SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                                except Exception:

                                    pass
                        elif SessionManager.get_path("import_models.json").exists():
                            try:
                                shutil.copy(SessionManager.get_path("import_models.json"), Path(tmp_dir) / "import_models.json")
                            except Exception as err:

                                try:

                                    
                                    SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                                except Exception:

                                    pass

                    if chk_motifs_cats.isChecked():
                        if (src_p / "motifs_categories.json").exists():
                            try:
                                shutil.copy(src_p / "motifs_categories.json", Path(tmp_dir) / "motifs_categories.json")
                            except Exception as err:

                                try:

                                    
                                    SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                                except Exception:

                                    pass
                        elif SessionManager.get_path("motifs_categories.json").exists():
                            try:
                                shutil.copy(SessionManager.get_path("motifs_categories.json"), Path(tmp_dir) / "motifs_categories.json")
                            except Exception as err:

                                try:

                                    
                                    SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                                except Exception:

                                    pass

                    if (src_p / "satellites.json").exists():
                        try:
                            shutil.copy(src_p / "satellites.json", Path(tmp_dir) / "satellites.json")
                        except Exception as err:

                            try:

                                
                                SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                            except Exception:

                                pass

                    if chk_solde.isChecked() and (src_p / "journal.json").exists():
                        try:
                            with open(src_p / "journal.json", "r", encoding="utf-8") as f:
                                j_data = json.load(f)
                            tot_rec = sum(float(x.get("recette", 0)) for x in j_data)
                            tot_dep = sum(float(x.get("depense", 0)) for x in j_data)
                            solde_report = tot_rec - tot_dep

                            old_init_b = float(meta_data.get("solde_initial_banque", 0.0))
                            old_init_c = float(meta_data.get("solde_initial_caisse", 0.0))

                            meta_data["solde_initial_banque"] = old_init_b + solde_report
                            meta_data["solde_initial_caisse"] = old_init_c
                        except Exception as err:

                            try:

                                
                                SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                            except Exception:

                                pass

                    # Copie sélective des documents annexes cochés
                    doc_src_dir = src_p / "documents"
                    doc_dst_dir = Path(tmp_dir) / "documents"
                    doc_dst_dir.mkdir(parents=True, exist_ok=True)

                    if doc_src_dir.exists():
                        for doc_file in doc_src_dir.glob("*"):
                            if doc_file.is_file():
                                if doc_file.name in fichiers_annexes_coches:
                                    try:
                                        shutil.copy(doc_file, doc_dst_dir / doc_file.name)
                                    except Exception as err:

                                        try:

                                            
                                            SessionManager.get_logger().debug(f"Incident ignoré dans exercise_wizard.py: {err}")

                                        except Exception:

                                            pass
                finally:
                    shutil.rmtree(src_tmp, ignore_errors=True)

        with open(Path(tmp_dir) / "meta.json", "w", encoding="utf-8") as f:
            json.dump(meta_data, f, indent=2, ensure_ascii=False)

        from ui.dialogs.legal_dialogs import (
            DEFAULT_ECHEANCES,
        )
        with open(Path(tmp_dir) / "echeances.json", "w", encoding="utf-8") as f:
            json.dump(DEFAULT_ECHEANCES, f, indent=2, ensure_ascii=False)

        (Path(tmp_dir) / "documents").mkdir(parents=True, exist_ok=True)

        AsbelContainerManager.pack_asbel(sel_dest, tmp_dir, annee=new_year)
        SessionManager.set_session_dir(tmp_dir)

        if hasattr(main_win, "active_asbel_file"):
            main_win.active_asbel_file = sel_dest
        if hasattr(main_win, "annee_active"):
            main_win.annee_active = new_year

        if hasattr(main_win, "update_exercise_display"):
            main_win.update_exercise_display()
        if hasattr(main_win, "refresh_all_views"):
            main_win.refresh_all_views()

        nb_docs_importes = len(fichiers_annexes_coches)
        afficher_message_asbel(
            parent_widget,
            "Nouvel Exercice Créé",
            f"<b>Nouvel exercice {new_year} créé et chargé avec succès !</b><br><br>"
            f"<b>Fichier conteneur :</b>{os.path.basename(sel_dest)}<br>"
            f"{nb_docs_importes} fichier(s) annexe(s) et pièce(s) sélectionné(s) ont été importé(s).",
            "success"
        )
        dlg.accept()

    btn_lay = QHBoxLayout()
    btn_create = QPushButton("CRÉER L'EXERCICE (.asbel)")
    btn_create.setObjectName("primaryBtn")
    icon_btn_create = get_hd_action_icon("save")
    if icon_btn_create: btn_create.setIcon(icon_btn_create)
    btn_create.clicked.connect(valider_et_creer)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel: btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay.addWidget(btn_create, 2)
    btn_lay.addWidget(btn_cancel, 1)

    main_lay.addLayout(btn_lay)
    dlg.exec()