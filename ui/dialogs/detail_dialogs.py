from core.managers.i18n import I18nManager
from ui.managers import DialogManager, create_button

"""
Detail Dialogs — Visuel des pièces justificatives et fiches détaillées d'écritures
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from pathlib import Path

from core.storage.session import SessionManager
from ui.dialogs.messages import afficher_message_asbel
from ui.qt_compat import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPixmap,
    QPushButton,
    QScrollArea,
    Qt,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import appliquer_icone, get_hd_action_icon


def afficher_piece_justificative(parent_widget, pj_filename_or_path: str):
    """
    Recherche et affiche la pièce justificative rattachée à une écriture.
    Supporte les fichiers texte (.txt, .json, .csv, .md), images (.png, .jpg), et documents PDF.
    """
    if not pj_filename_or_path or str(pj_filename_or_path).strip() in ["—", "-", "None", "null"]:
        afficher_message_asbel(
            parent_widget,
            "Pièce Justificative",
            "️ Aucune pièce justificative physique n'est rattachée à cette écriture.",
            "info"
        )
        return

    clean_name = str(pj_filename_or_path).replace("", "").strip()
    s_dir = SessionManager.get_session_dir()
    
    candidates = [
        Path(clean_name),
        s_dir / clean_name,
        s_dir / "documents"/ clean_name,
        s_dir / "documents"/ Path(clean_name).name,
        Path("documents") / clean_name,
        Path("documents") / Path(clean_name).name,
        Path.cwd() / clean_name,
        Path.cwd() / "documents"/ clean_name,
    ]
    
    found_path = None
    for c in candidates:
        if c.exists() and c.is_file():
            found_path = c.resolve()
            break

    dlg = DialogManager.create_dialog(parent_widget, "Document : {clean_name}")

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(14, 14, 14, 14)
    lay.setSpacing(10)

    hdr_lbl = QLabel(f"<b>Document archivé :</b>{clean_name}")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    if found_path:
        size_kb = found_path.stat().st_size / 1024.0
        meta_lbl = QLabel(f"<b>Taille :</b>{size_kb:.1f} Ko &nbsp;|&nbsp; <b>Fichier :</b>{found_path.name}")
        meta_lbl.setObjectName("subText")
        lay.addWidget(meta_lbl)

        ext = found_path.suffix.lower()
        if ext in ['.png', '.jpg', '.jpeg', '.bmp']:
            pix = QPixmap(str(found_path))
            if not pix.isNull():
                img_lbl = QLabel()
                img_lbl.setAlignment(Qt.AlignCenter)
                img_lbl.setPixmap(pix.scaled(600, 380, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                lay.addWidget(img_lbl)
        elif ext in ['.txt', '.json', '.csv', '.md', '.log']:
            try:
                with open(found_path, 'r', encoding='utf-8', errors='replace') as fp:
                    content = fp.read()
                txt_edit = QTextEdit()
                txt_edit.setReadOnly(True)
                txt_edit.setText(content)
                
                lay.addWidget(txt_edit)
            except Exception as e:
                err_lbl = QLabel(f"Impossible de lire le contenu texte : {e}")
                lay.addWidget(err_lbl)
        else:
            info_txt = QLabel(
                f"<br><div style='padding:20px; '>"
                f"<b>Document PDF / Archive Binaire :</b>{clean_name}<br><br>"
                f"Ce document est archivé en toute sécurité dans l'exercice comptable .asbel.<br>"
                f"Format : {ext.upper()} ({size_kb:.1f} Ko)</div>"
            )
            info_txt.setWordWrap(True)
            lay.addWidget(info_txt)

        btn_open_sys = create_button("Ouvrir / Visualiser dans l'Application Système", role="primary", icon="view")

        def do_open_sys():
            from core.utils.helpers import ouvrir_fichier_systeme
            ouvrir_fichier_systeme(found_path)

        btn_open_sys.clicked.connect(do_open_sys)
        lay.addWidget(btn_open_sys)
    else:
        warn_lbl = QLabel(
            f"<br><div style='padding:20px;  color:var(--danger, #dc2626);'>"
            f"️ <b>Pièce justificative non trouvée :</b>'{clean_name}'<br><br>"
            f"L'écriture est bien enregistrée en comptabilité, mais le fichier joint "
            f"n'a pas pu être localisé dans le conteneur d'exercice .asbel.</div>"
        )
        warn_lbl.setWordWrap(True)
        lay.addWidget(warn_lbl)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_close = get_hd_action_icon("close")
    if icon_close:
        btn_close.setIcon(icon_close)
    btn_close.clicked.connect(dlg.accept)
    lay.addWidget(btn_close)
    dlg.exec()

def afficher_fiche_detaillee_operation(parent_widget, item_data: dict, type_fiche: str = "operation", on_delete=None):
    """
    Affiche une pop-up synthétique et élégante contenant tous les détails d'une écriture ou d'un élément,
    avec option de suppression sécurisée.
    """
    if not item_data:
        return

    dlg = QDialog(parent_widget)
    titles = {
        "operation": "Détails de l'Écriture Comptable",
        "membre": "Fiche Membre et Cotisation",
        "vente": "Fiche Bon de Commande / Vente",
        "gouvernance": "Fiche Procès-Verbal et Publication",
        "satellites": "Fiche Simulation Réglementaire"
    }
    dlg.setWindowTitle(f"ASB€L — {titles.get(type_fiche, 'Fiche Détaillée')}")
    dlg.resize(550, 460)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>{titles.get(type_fiche, 'Fiche Détaillée')}</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    scroll.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")

    scroll_content = QWidget()
    f_lay = QFormLayout(scroll_content)
    f_lay.setContentsMargins(0, 0, 0, 0)
    f_lay.setVerticalSpacing(10)
    f_lay.setHorizontalSpacing(14)

    for k, v in item_data.items():
        label_key = str(k).replace("_", "").title()
        val_str = str(v)
        lbl_v = QLabel(f"<b>{val_str}</b>"if "statut"in k or "recette"in k or "depense"in k or "montant"in k else val_str)
        lbl_v.setWordWrap(True)
        f_lay.addRow(f"{label_key} :", lbl_v)

    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    pj_name = item_data.get("pj")
    if pj_name and str(pj_name) not in ["—", "-", "None", "null"]:
        btn_pj = QPushButton("Visualiser la pièce justificative")
        btn_pj.setObjectName("primaryBtn")
        icon_view = get_hd_action_icon("view")
        if icon_view:
            btn_pj.setIcon(icon_view)
        btn_pj.clicked.connect(lambda: afficher_piece_justificative(dlg, str(pj_name)))
        lay.addWidget(btn_pj)

    btn_lay = QHBoxLayout()
    
    if callable(on_delete):
        btn_del = QPushButton("Supprimer cet élément")
        btn_del.setObjectName("dangerBtn")
        icon_del = get_hd_action_icon("delete")
        if icon_del:
            btn_del.setIcon(icon_del)
        def do_delete():
            rep = QMessageBox.question(
                dlg,
                "ASB€L — Confirmation de Suppression",
                "️ <b>Êtes-vous sûr de vouloir supprimer définitivement cet élément ?</b><br><br>"
                "Cette action ne peut pas être annulée.",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if rep == QMessageBox.Yes:
                on_delete(item_data)
                dlg.accept()
        btn_del.clicked.connect(do_delete)
        btn_lay.addWidget(btn_del)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_close = get_hd_action_icon("close")
    if icon_close:
        btn_close.setIcon(icon_close)
    btn_close.clicked.connect(dlg.accept)
    btn_lay.addWidget(btn_close)

    lay.addLayout(btn_lay)
    dlg.exec()