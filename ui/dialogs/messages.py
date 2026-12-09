import os

from core.managers.i18n import I18nManager
from ui.managers import create_button

"""
Messages et Boîtes de Dialogue Interactives — ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.managers import ThemeManager
from ui.qt_compat import (
    QT_AVAILABLE,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSize,
    QSizeGrip,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
)
from ui.utils.assets import (
    appliquer_icone,
    get_asbel_file_icon_provider,
    get_asset_path,
)


def _get_valid_qwidget_parent(parent):
    if not QT_AVAILABLE or parent is None:
        return None
    try:
        from ui.qt_compat import QWidget
        if isinstance(parent, QWidget):
            return parent
        if hasattr(parent, "window") and callable(parent.window):
            win = parent.window()
            if isinstance(win, QWidget):
                return win
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans messages.py: {err}")

        except Exception:

            pass
    return None

def afficher_message_asbel(parent, titre: str, message: str, type_msg: str = "info"):
    """
    Affiche une boîte de message personnalisée et stylisée.
    """
    if not QT_AVAILABLE:
        print(f"[{titre}] {message}")
        return

    parent_widget = _get_valid_qwidget_parent(parent)
    from ui.managers import DialogManager
    dlg = DialogManager.create_dialog(parent_widget, titre, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    icons = {
        "info": ("ℹ️", "#0284c7"),
        "success": ("", "#059669"),
        "warning": ("️", "#d97706"),
        "error": ("", "#dc2626")
    }
    icon_str, color_str = icons.get(type_msg, ("ℹ️", "#0284c7"))

    hdr_lay = QHBoxLayout()
    hdr_lbl = QLabel(f"<b>{icon_str} {titre}</b>")
    hdr_lbl.setObjectName("viewTitle")
    hdr_lay.addWidget(hdr_lbl)
    lay.addLayout(hdr_lay)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    msg_lbl.setStyleSheet("font-size: 12.5px; line-height: 1.4;")
    lay.addWidget(msg_lbl)

    btn_ok = create_button(I18nManager.tr("ok"), role="primary", icon="check", on_click=dlg.accept)
    lay.addWidget(btn_ok)

    dlg.exec()


def demander_confirmation_asbel(parent, titre: str, message: str) ->bool:
    """
    Affiche une boîte de dialogue de confirmation (Oui / Non).
    """
    if not QT_AVAILABLE:
        return True

    parent_widget = _get_valid_qwidget_parent(parent)
    from ui.managers import DialogManager
    dlg = DialogManager.create_dialog(parent_widget, titre, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lbl = QLabel(f"<b>{titre}</b>")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    msg_lbl.setStyleSheet("font-size: 12.5px; line-height: 1.4;")
    lay.addWidget(msg_lbl)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("yes"), role="primary", icon="check", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("no"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_ok)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    return (dlg.exec() == QDialog.Accepted)


def demander_texte_asbel(parent, titre: str, message: str, valeur_defaut: str = "", default_text: str = "") ->tuple[str, bool]:
    """
    Affiche une boîte de saisie de texte.
    Accueille 'valeur_defaut'et 'default_text'pour compatibilité d'arguments només.
    """
    initial_text = default_text if default_text else valeur_defaut

    if not QT_AVAILABLE:
        return initial_text, True

    parent_widget = _get_valid_qwidget_parent(parent)
    from ui.managers import DialogManager
    dlg = DialogManager.create_dialog(parent_widget, titre, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lbl = QLabel(f"<b>️ {titre}</b>")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    lay.addWidget(msg_lbl)

    txt_input = QLineEdit(initial_text)
    lay.addWidget(txt_input)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("confirm"), role="primary", icon="check", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_ok)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    ok = (dlg.exec() == QDialog.Accepted)
    return txt_input.text().strip(), ok


def demander_nombre_asbel(parent, titre: str, message: str, min_val: int = 2000, max_val: int = 2100, val_defaut: int = 2026) ->tuple[int, bool]:
    """
    Affiche une boîte de saisie numérique (QSpinBox).
    """
    if not QT_AVAILABLE:
        return val_defaut, True

    parent_widget = _get_valid_qwidget_parent(parent)
    from ui.managers import DialogManager
    dlg = DialogManager.create_dialog(parent_widget, titre, min_width=380)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr_lbl = QLabel(f"<b>{titre}</b>")
    hdr_lbl.setObjectName("viewTitle")
    lay.addWidget(hdr_lbl)

    msg_lbl = QLabel(message)
    msg_lbl.setWordWrap(True)
    lay.addWidget(msg_lbl)

    spin = QSpinBox()
    spin.setRange(min_val, max_val)
    spin.setValue(val_defaut)
    lay.addWidget(spin)

    btn_lay = QHBoxLayout()
    btn_ok = create_button(I18nManager.tr("confirm"), role="primary", icon="check", on_click=dlg.accept)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay.addWidget(btn_ok)
    btn_lay.addWidget(btn_cancel)
    lay.addLayout(btn_lay)

    ok = (dlg.exec() == QDialog.Accepted)
    return spin.value(), ok

# Aliases de rétrocompatibilité
saisir_texte_asbel = demander_texte_asbel
saisir_entier_asbel = demander_nombre_asbel
saisir_nombre_asbel = demander_nombre_asbel


def traduire_et_styler_dialogue_fichier(dlg: QFileDialog):
    """
    Parcourt l'arbre de widgets de QFileDialog pour :
    1. Traduire en français tous les tooltips et libellés.
    2. Affecter le provider d'icônes haute définition et contrastées (fichiers/dossiers).
    3. Supprimer tout carré blanc ou chevauchement de QSizeGrip.
    4. Appliquer les icônes PNG HD et les styles réactifs du thème actif sur les QToolButton.
    """
    if not QT_AVAILABLE:
        return

    # Traduction explicite des libellés de dialogue
    if hasattr(QFileDialog, "DialogLabel"):
        try:
            if hasattr(QFileDialog.DialogLabel, "Accept"):
                dlg.setLabelText(QFileDialog.DialogLabel.Accept, "Valider")
            if hasattr(QFileDialog.DialogLabel, "Reject"):
                dlg.setLabelText(QFileDialog.DialogLabel.Reject, "Annuler")
            if hasattr(QFileDialog.DialogLabel, "LookIn"):
                dlg.setLabelText(QFileDialog.DialogLabel.LookIn, "Dossier :")
            if hasattr(QFileDialog.DialogLabel, "FileName"):
                dlg.setLabelText(QFileDialog.DialogLabel.FileName, "Nom du fichier :")
            if hasattr(QFileDialog.DialogLabel, "FileType"):
                dlg.setLabelText(QFileDialog.DialogLabel.FileType, "Type de fichier :")
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans messages.py: {err}")

            except Exception:

                pass

    # Provider d'icônes haute résolution et contrastées pour les dossiers/fichiers/drives
    try:
        provider = get_asbel_file_icon_provider()
        if provider:
            dlg.setIconProvider(provider)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans messages.py: {err}")

        except Exception:

            pass

    # Neutraliser l'indicateur de redimensionnement QSizeGrip pour éviter tout carré blanc
    try:
        for grip in dlg.findChildren(QSizeGrip):
            grip.setStyleSheet("background: transparent; image: none; max-width: 0px; max-height: 0px;")
            try:
                grip.setVisible(False)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans messages.py: {err}")

                except Exception:

                    pass
        for box in dlg.findChildren(QDialogButtonBox):
            box.setStyleSheet("QDialogButtonBox { margin-right: 14px; margin-bottom: 4px; }")
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans messages.py: {err}")

        except Exception:

            pass

    # Charger les icônes vectorielles Lucide SVG adaptées au thème pour les QToolButton
    from ui.managers import get_icon
    cur_theme = getattr(ThemeManager, "current_theme", "light")
    is_dark = cur_theme in ["dark", "contrast"]
    nav_icon_color = "#f8fafc" if is_dark else "#334155"

    tool_buttons = dlg.findChildren(QToolButton)
    for btn in tool_buttons:
        obj_name = str(btn.objectName() or "").lower()
        tooltip_cur = str(btn.toolTip() or "").lower()
        text_cur = str(btn.text() or "").lower()

        btn.setAutoRaise(False)
        btn.setCheckable(False)
        btn.setIconSize(QSize(20, 20))
        btn.setStyleSheet("")

        if "back" in obj_name or "back" in tooltip_cur or "back" in text_cur:
            btn.setToolTip("Dossier précédent")
            ic = get_icon("nav_back", color_hex=nav_icon_color, size=20)
            if ic: btn.setIcon(ic)
            btn.setText("")
        elif "forward" in obj_name or "forward" in tooltip_cur or "forward" in text_cur:
            btn.setToolTip("Dossier suivant")
            ic = get_icon("nav_forward", color_hex=nav_icon_color, size=20)
            if ic: btn.setIcon(ic)
            btn.setText("")
        elif "parent" in obj_name or "up" in obj_name or "toparent" in obj_name or "parent" in tooltip_cur or "up" in tooltip_cur:
            btn.setToolTip("Dossier parent (remonter)")
            ic = get_icon("nav_up", color_hex=nav_icon_color, size=20)
            if ic: btn.setIcon(ic)
            btn.setText("")
        elif "new" in obj_name or "create" in obj_name or "folder" in obj_name or "new" in tooltip_cur or "folder" in tooltip_cur:
            btn.setToolTip("Créer un nouveau dossier")
            ic = get_icon("nav_new_folder", color_hex=nav_icon_color, size=20)
            if ic: btn.setIcon(ic)
            btn.setText("")
        elif "list" in obj_name or "list" in tooltip_cur:
            btn.setToolTip("Affichage en liste")
            ic = get_icon("nav_list", color_hex=nav_icon_color, size=20)
            if ic: btn.setIcon(ic)
            btn.setText("")
        elif "detail" in obj_name or "detail" in tooltip_cur:
            btn.setToolTip("Affichage détaillé")
            ic = get_icon("nav_details", color_hex=nav_icon_color, size=20)
            if ic: btn.setIcon(ic)
            btn.setText("")

    # Styliser explicitement les boutons de validation / annulation de QFileDialog via la QSS globale
    for btn in dlg.findChildren(QPushButton):
        txt = str(btn.text() or "").lower()
        if "annuler"in txt or "cancel"in txt:
            btn.setObjectName("cancelBtn")
        else:
            btn.setObjectName("primaryBtn")
        btn.setStyleSheet("")


def demander_fichier_asbel(
    parent_widget,
    titre: str,
    filtre: str = "Conteneurs d'exercice ASB€L (*.asbel *.zip)",
    mode: str = "open",
    default_name: str = ""
) ->str:
    """
    Ouvre un sélecteur de fichier non-natif Qt entièrement stylisé par la feuille QSS du thème
    et traduit en français (remplace QFileDialog.getOpenFileName et QFileDialog.getSaveFileName).
    """
    if not QT_AVAILABLE:
        return default_name

    parent_widget = _get_valid_qwidget_parent(parent_widget)
    dlg = QFileDialog(parent_widget, f"ASB€L — {titre}", "", filtre)

    if hasattr(QFileDialog, "Option") and hasattr(QFileDialog.Option, "DontUseNativeDialog"):
        dlg.setOption(QFileDialog.Option.DontUseNativeDialog, True)
    elif hasattr(QFileDialog, "DontUseNativeDialog"):
        dlg.setOption(QFileDialog.DontUseNativeDialog, True)

    if mode == "save":
        if hasattr(QFileDialog, "AcceptMode") and hasattr(QFileDialog.AcceptMode, "AcceptSave"):
            dlg.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        elif hasattr(QFileDialog, "AcceptSave"):
            dlg.setAcceptMode(QFileDialog.AcceptSave)
        if default_name:
            dlg.selectFile(default_name)
    else:
        if hasattr(QFileDialog, "AcceptMode") and hasattr(QFileDialog.AcceptMode, "AcceptOpen"):
            dlg.setAcceptMode(QFileDialog.AcceptMode.AcceptOpen)
        elif hasattr(QFileDialog, "AcceptOpen"):
            dlg.setAcceptMode(QFileDialog.AcceptOpen)

    from ui.managers import DialogManager
    DialogManager.configure_file_dialog(dlg)

    if dlg.exec():
        files = dlg.selectedFiles()
        if files:
            return files[0]
    return ""


def traiter_importation_avec_doublons(parent, anciennes_ecritures: list[dict], nouvelles_ecritures: list[dict]) ->list[dict]:
    """
    Identifie et filtre les doublons entre 'nouvelles_ecritures'et 'anciennes_ecritures'.
    Demande confirmation si des doublons sont détectés.
    Retourne la liste des opérations validées à ajouter.
    """
    from core.utils.formatters import filtrer_doublons_importation

    if not nouvelles_ecritures:
        return []

    if not anciennes_ecritures:
        return list(nouvelles_ecritures)

    non_doublons, doublons = filtrer_doublons_importation(anciennes_ecritures, nouvelles_ecritures)

    if not doublons:
        return list(nouvelles_ecritures)

    nb_nouv = len(non_doublons)
    nb_doublons = len(doublons)

    if nb_nouv == 0:
        rep = demander_confirmation_asbel(
            parent,
            "Doublons d'Importation Détectés",
            f"️ <b>Doublons d'importation identifiés :</b><br><br>"
            f"Les <b>{nb_doublons} opération(s)</b>de ce fichier existent DÉJÀ à l'identique dans votre Livre-Journal.<br><br>"
            f"Voulez-vous forcer quand même leur ré-importation en double ?"
        )
        if rep:
            return list(nouvelles_ecritures)
        else:
            afficher_message_asbel(
                parent,
                "Importation Ignorée",
                "ℹ️ Aucun doublon n'a été ré-importé. Votre Livre-Journal conserve ses données intactes.",
                "info"
            )
            return []
    else:
        if QT_AVAILABLE:
            from ui.qt_compat import QMessageBox
            parent_widget = _get_valid_qwidget_parent(parent)
            msg_box = QMessageBox(parent_widget) if parent_widget else QMessageBox()
            msg_box.setWindowTitle("ASB€L — Doublons Partiels Détectés")
            msg_box.setText(
                f"️ <b>Des doublons ont été identifiés dans le fichier :</b><br><br>"
                f"• <b>{nb_nouv} nouvelle(s) opération(s)</b>inédite(s)<br>"
                f"• <b>{nb_doublons} doublon(s)</b>déjà présent(s) dans le journal<br><br>"
                f"Voulez-vous <b>ignorer les {nb_doublons} doublon(s)</b>et n'importer que les <b>{nb_nouv} nouvelle(s) écriture(s)</b>?"
            )
            btn_ignorer = msg_box.addButton("Ignorer les doublons (Recommandé)", QMessageBox.YesRole)
            btn_tout = msg_box.addButton("Tout importer quand même", QMessageBox.NoRole)
            btn_cancel = msg_box.addButton("Annuler", QMessageBox.RejectRole)
            msg_box.setDefaultButton(btn_ignorer)
            msg_box.exec()

            clicked = msg_box.clickedButton()
            if clicked == btn_ignorer:
                return non_doublons
            elif clicked == btn_tout:
                return list(nouvelles_ecritures)
            else:
                return []
        else:
            return non_doublons


def choisir_doublons_a_conserver_dialog(parent_widget, doublons: list[dict]) ->list[dict]:
    """
    Boîte de dialogue permettant de sélectionner individuellement (ligne par ligne)
    les doublons d'importation à conserver et importer.
    """
    if not doublons:
        return []

    try:
        from ui.qt_compat import (
            QCheckBox,
            QDialog,
            QFormLayout,
            QHBoxLayout,
            QLabel,
            QPushButton,
            QScrollArea,
            Qt,
            QVBoxLayout,
            QWidget,
        )
    except ImportError:
        return []

    dlg = QDialog(parent_widget)
    dlg.setWindowTitle("ASB€L — Sélection Ligne par Ligne des Doublons")
    dlg.resize(600, 420)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 16, 18, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Sélection Individuelle des Doublons à Importer</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    sub = QLabel("<i>Cochez uniquement les opérations spécifiques que vous souhaitez ré-importer dans le Livre-Journal.</i>")
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    lay.addWidget(sub)

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    scroll.setStyleSheet("QScrollArea { border: 1.5px solid #cbd5e1; border-radius: 6px; background: transparent; }")

    scroll_content = QWidget()
    s_lay = QVBoxLayout(scroll_content)
    s_lay.setContentsMargins(12, 12, 12, 12)
    s_lay.setSpacing(10)

    checkboxes = []
    for idx, op in enumerate(doublons, 1):
        d_str = str(op.get("date", "—"))
        t_str = str(op.get("tiers", "—"))
        m_str_mot = str(op.get("motif", "—"))
        rec = float(op.get("recette", 0) or 0)
        dep = float(op.get("depense", 0) or 0)
        m_val = f"+{rec:.2f} €"if rec >0 else f"-{dep:.2f} €"

        chk = QCheckBox(f"<b>{d_str}</b>| {t_str} | {m_str_mot} | <b>{m_val}</b>")
        chk.setChecked(False) # Décoché par défaut pour sécurité
        s_lay.addWidget(chk)
        checkboxes.append(chk)

    s_lay.addStretch()
    scroll.setWidget(scroll_content)
    lay.addWidget(scroll, 1)

    btn_sel_lay = QHBoxLayout()
    btn_all = create_button("Tout cocher", role="secondary", icon="check", on_click=check_all)
    btn_none = create_button("Tout décocher", role="secondary", icon="close", on_click=check_none)

    def check_all():
        for c in checkboxes: c.setChecked(True)

    def check_none():
        for c in checkboxes: c.setChecked(False)

    btn_all.clicked.connect(check_all)
    btn_none.clicked.connect(check_none)

    btn_sel_lay.addWidget(btn_all)
    btn_sel_lay.addWidget(btn_none)
    btn_sel_lay.addStretch()
    lay.addLayout(btn_sel_lay)

    b_lay = QHBoxLayout()
    btn_val = create_button("Valider la Sélection", role="primary", icon="save", on_click=on_validate)
    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    b_lay.addWidget(btn_val, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    def on_validate():
        dlg.accept()

    btn_val.clicked.connect(on_validate)

    if dlg.exec() == QDialog.Accepted:
        selected_ops = []
        for row, chk in enumerate(checkboxes):
            if chk.isChecked():
                selected_ops.append(doublons[row])
        return selected_ops
    return []


def afficher_visuel_modele_dialog(mode_num: int, parent_dialog=None):
    """
    Affiche une fenêtre modale montrant le schéma explicatif de disposition
    officiel (modele_1.png ou modele_2.png).
    """
    try:
        from ui.qt_compat import QDialog, QLabel, QPixmap, QPushButton, Qt, QVBoxLayout
    except ImportError:
        return

    fname = f"modele_{mode_num}.png"
    img_path = get_asset_path(fname)

    dlg = QDialog(parent_dialog)
    titre_m = "Modèle 1 (2 coupons par page A4 Paysage)"if mode_num == 1 else "Modèle 2 (1 coupon par page A4 Paysage)"
    dlg.setWindowTitle(f"ASB€L — Schéma Explicatif : {titre_m}")
    dlg.resize(720, 540)
    appliquer_icone(dlg)

    v_lay = QVBoxLayout(dlg)
    v_lay.setContentsMargins(18, 16, 18, 16)
    v_lay.setSpacing(12)

    lbl_t = QLabel(f"<b>Schéma Explicatif de Disposition — {titre_m}</b>")
    lbl_t.setObjectName("viewTitle")
    lbl_t.setAlignment(Qt.AlignCenter)
    v_lay.addWidget(lbl_t)

    lbl_desc = QLabel(
        "Ce schéma illustre l'organisation des zones "
        "(Descriptif et Bon de commande à découper) "
        "à prévoir lors de la création de votre fichier modèle PDF de fond."
    )
    lbl_desc.setObjectName("subText")
    lbl_desc.setAlignment(Qt.AlignCenter)
    v_lay.addWidget(lbl_desc)

    lbl_img = QLabel()
    lbl_img.setAlignment(Qt.AlignCenter)
    lbl_img.setStyleSheet("background: #ffffff; border: 1.5px solid #cbd5e1; border-radius: 8px; padding: 8px;")

    if img_path and os.path.exists(img_path):
        pix = QPixmap(img_path)
        if not pix.isNull():
            lbl_img.setPixmap(pix.scaled(660, 400, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            lbl_img.setText("Impossible de charger le visuel du schéma.")
    else:
        lbl_img.setText(f"L'image du schéma explicatif '{fname}'est introuvable.")

    v_lay.addWidget(lbl_img, 1)

    btn_c = create_button("Fermer la visualisation", role="secondary", icon="close", on_click=dlg.accept)
    v_lay.addWidget(btn_c, 0, Qt.AlignCenter)

    dlg.exec()
