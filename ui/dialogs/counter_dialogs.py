"""
Counter Dialogs — Dialogues pour la Gestion de la Caisse et du Comptoir
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import os
import shutil
from pathlib import Path

from core.managers.i18n import I18nManager
from core.sepa.qr_generator import generer_sepa_qr, matrix_to_qpixmap
from core.storage.session import SessionManager
from core.utils.helpers import check_exercise_or_prompt, get_asbl_metadata
from ui.dialogs.messages import (
    afficher_message_asbel,
    demander_fichier_asbel,
)
from ui.managers import (
    DialogManager,
    ThemeManager,
)
from ui.qt_compat import (
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSpinBox,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import appliquer_icone, get_hd_action_icon


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    try:
        SessionManager.get_logger().debug(f"Incident ignoré dans counter_dialogs.py: {err}")
    except Exception:
        pass


def ouvrir_comptoir_dialog(parent_widget, on_updated_cb=None):
    if not check_exercise_or_prompt(parent_widget, "Ouverture du Comptoir Caisse"):
        return

    is_active = parent_widget.session_config.get("statut") == "active" and bool(parent_widget.session_config.get("evenement"))
    action_mode = ["new"]  # 'new' ou 'update'

    if is_active or parent_widget.counter_data:
        cur_ev = parent_widget.session_config.get("evenement", "Comptoir Active")
        dlg_ask = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
        dlg_ask.setWindowTitle("ASB€L — Session Comptoir en cours")
        dlg_ask.resize(480, 260)
        appliquer_icone(dlg_ask)

        lay_ask = QVBoxLayout(dlg_ask)
        lay_ask.setContentsMargins(16, 16, 16, 16)
        lay_ask.setSpacing(12)

        lbl_ask = QLabel(
            f"<b>Une session de comptoir est actuellement ouverte :</b><br>"
            f"<font color='#059669' size='3'><b>{cur_ev}</b></font><br><br>"
            f"Que souhaitez-vous faire ?"
        )
        lbl_ask.setWordWrap(True)
        lay_ask.addWidget(lbl_ask)

        btn_new = QPushButton("Démarrer une NOUVELLE Session (Réinitialise la session précédente)")
        btn_new.setObjectName("primaryBtn")
        icon_btn_new = get_hd_action_icon("new")
        if icon_btn_new:
            btn_new.setIcon(icon_btn_new)

        btn_update = QPushButton("Modifier la Configuration de la Session Actuelle")
        btn_update.setObjectName("secondaryBtn")
        icon_btn_update = get_hd_action_icon("edit")
        if icon_btn_update:
            btn_update.setIcon(icon_btn_update)

        btn_cancel = QPushButton(I18nManager.tr("cancel"))
        btn_cancel.setObjectName("cancelBtn")
        icon_btn_cancel = get_hd_action_icon("close")
        if icon_btn_cancel:
            btn_cancel.setIcon(icon_btn_cancel)

        def choice_new():
            action_mode[0] = "new"
            dlg_ask.accept()

        def choice_update():
            action_mode[0] = "update"
            dlg_ask.accept()

        btn_new.clicked.connect(choice_new)
        btn_update.clicked.connect(choice_update)
        btn_cancel.clicked.connect(dlg_ask.reject)

        lay_ask.addWidget(btn_new)
        lay_ask.addWidget(btn_update)
        lay_ask.addWidget(btn_cancel)

        if dlg_ask.exec() != QDialog.Accepted:
            return

    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Configuration du Comptoir Caisse")
    dlg.resize(560, 420)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(14)

    hdr = QLabel("<b>Configuration et Choix de la Formule de Caisse</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)

    default_ev = parent_widget.session_config.get("evenement") if action_mode[0] == "update" else "Bar / Buvette"
    default_fond = float(parent_widget.session_config.get("fond_initial", 100.0))

    txt_event = QLineEdit(default_ev or "Bar / Buvette")
    txt_fond = QDoubleSpinBox()
    txt_fond.setRange(0, 5000)
    txt_fond.setValue(default_fond)
    txt_fond.setSuffix("€")

    f_lay.addRow("Nom de l'Événement / Stand :", txt_event)
    f_lay.addRow("Fond de Caisse Initial (€) :", txt_fond)
    lay.addLayout(f_lay)

    # Choix de la Formule
    lbl_f = QLabel("<b>Sélectionnez la Formule de Caisse :</b>")
    lay.addWidget(lbl_f)

    rad_tickets = QRadioButton("Formule A : Caisse Tickets / Buvette (Mode Ultra-Rapide)")
    lbl_t_desc = QLabel("<i>• Espèces physiques : aucun encodage au verre près (décompte au comptage du soir).<br>• QR Code SEPA : pavé numérique rapide pour générer le code QR instantanément.</i>")
    lbl_t_desc.setObjectName("subText")

    rad_produits = QRadioButton("Formule B : Caisse Produits / Marché (Catalogue et Articles)")
    lbl_p_desc = QLabel("<i>• Catalogue d'articles avec prix unitaires, panier et calcul automatique du total.<br>• Règlement immédiat au choix en Cash, QR Code SEPA ou Carte.</i>")
    lbl_p_desc.setObjectName("subText")

    if parent_widget.session_config.get("formule") == "produits":
        rad_produits.setChecked(True)
    else:
        rad_tickets.setChecked(True)

    lay.addWidget(rad_tickets)
    lay.addWidget(lbl_t_desc)
    lay.addWidget(rad_produits)
    lay.addWidget(lbl_p_desc)

    def demarrer():
        ev = txt_event.text().strip() or "Comptoir"
        fond = txt_fond.value()
        formule = "produits" if rad_produits.isChecked() else "tickets"
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        parent_widget.session_config = {
            "evenement": ev,
            "formule": formule,
            "fond_initial": fond,
            "statut": "active"
        }

        if action_mode[0] == "new":
            parent_widget.counter_data = []
            init_entry = {
                "ticket": "FOND-INIT",
                "date": now_str,
                "description": f"Fond de caisse initial — {ev}",
                "mode": "Espèces / Monnaie",
                "montant": fond,
                "statut": "Fond Initial"
            }
            parent_widget.counter_data.append(init_entry)
        else:
            found_init = False
            for item in parent_widget.counter_data:
                if item.get("ticket") == "FOND-INIT":
                    item["description"] = f"Fond de caisse initial — {ev}"
                    item["montant"] = fond
                    found_init = True
                    break
            if not found_init:
                init_entry = {
                    "ticket": "FOND-INIT",
                    "date": now_str,
                    "description": f"Fond de caisse initial — {ev}",
                    "mode": "Espèces / Monnaie",
                    "montant": fond,
                    "statut": "Fond Initial"
                }
                parent_widget.counter_data.insert(0, init_entry)

        parent_widget._sauvegarder_caisse()
        if on_updated_cb:
            on_updated_cb()

        f_label = "Caisse Tickets / Buvette" if formule == "tickets" else "Caisse Produits / Marché"
        afficher_message_asbel(
            dlg,
            "Comptoir Configuré",
            f"<b>Comptoir caisse ouvert avec succès pour '{ev}' !</b><br><br>"
            f"• <b>Formule choisie :</b> {f_label}<br>"
            f"• <b>Fond de caisse initial :</b> {fond:,.2f} €".replace(",", "").replace(".", ","),
            "success"
        )
        dlg.accept()

    btn_start = QPushButton("Valider la Configuration de Caisse")
    btn_start.setObjectName("primaryBtn")
    icon_btn_start = get_hd_action_icon("counter")
    if icon_btn_start:
        btn_start.setIcon(icon_btn_start)
    btn_start.clicked.connect(demarrer)

    lay.addWidget(btn_start)
    dlg.exec()

def encaissement_direct_dialog(parent_widget, on_updated_cb=None):
    if not check_exercise_or_prompt(parent_widget, "Encaissement Direct"):
        return

    formule = parent_widget.session_config.get("formule", "tickets")
    if formule == "tickets":
        _encaissement_formule_tickets(parent_widget, on_updated_cb)
    else:
        _encaissement_formule_produits(parent_widget, on_updated_cb)

def _encaissement_formule_tickets(parent_widget, on_updated_cb=None):
    """Formule A : Caisse Tickets / Buvette — Pavé rapide et QR Code SEPA."""
    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Caisse Tickets / Buvette (Encaissement Rapide)")
    dlg.resize(480, 360)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Encaissement Rapide (Buvette / Tickets)</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.10, 1000.0)
    spn_amount.setValue(5.00)
    spn_amount.setSuffix("€")

    f_lay.addRow("Montant de la commande (€) :", spn_amount)
    lay.addLayout(f_lay)

    # Boutons d'ajout rapide de montant
    lbl_q = QLabel("<b>Ajustement rapide :</b>")
    lay.addWidget(lbl_q)

    q_lay = QHBoxLayout()
    for add_v in [1.0, 2.0, 5.0, 10.0, 20.0]:
        b_add = QPushButton(f"+{add_v:g}€")
        b_add.setObjectName("secondaryBtn")
        b_add.clicked.connect(lambda _, v=add_v: spn_amount.setValue(spn_amount.value() + v))
        q_lay.addWidget(b_add)

    b_reset = QPushButton("RAZ")
    b_reset.setObjectName("secondaryBtn")
    b_reset.clicked.connect(lambda: spn_amount.setValue(0.0))
    q_lay.addWidget(b_reset)
    lay.addLayout(q_lay)

    # Choix d'encaissement
    lbl_m = QLabel("<b>Mode de Règlement :</b>")
    lay.addWidget(lbl_m)

    btn_qr = QPushButton("Générer QR Code SEPA (Client Scanne et Paye)")
    btn_qr.setObjectName("primaryBtn")
    icon_btn_qr = get_hd_action_icon("qr")
    if icon_btn_qr:
        btn_qr.setIcon(icon_btn_qr)

    btn_cash = QPushButton("Cash / Espèces (Compté au soir)")
    btn_cash.setObjectName("secondaryBtn")
    icon_btn_cash = get_hd_action_icon("cash")
    if icon_btn_cash:
        btn_cash.setIcon(icon_btn_cash)

    def encaisser_qr():
        montant = spn_amount.value()
        if montant <= 0:
            afficher_message_asbel(dlg, "Erreur", "Le montant doit être supérieur à 0 €.", "error")
            return
        dlg.accept()
        _afficher_sepa_qr_dialog(parent_widget, montant, "Tickets / Buvette", on_updated_cb)

    def encaisser_cash():
        montant = spn_amount.value()
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        tk_num = f"TK-{len(parent_widget.counter_data) + 1:03d}"
        entry = {
            "ticket": tk_num,
            "date": now_str,
            "description": "Tickets / Buvette",
            "mode": "Cash / Espèces",
            "montant": montant,
            "statut": "Encaissé Cash"
        }
        parent_widget.counter_data.append(entry)
        parent_widget._sauvegarder_caisse()
        if on_updated_cb:
            on_updated_cb()
        afficher_message_asbel(
            dlg,
            "Vente Espèces",
            f"<b>{montant:,.2f} € encaissés en liquide !</b><br><br>".replace(",", "").replace(".", ",") +
            "<i>Les espèces s'accumulent dans le tiroir-caisse et seront certifiées lors du comptage de clôture.</i>",
            "success"
        )
        dlg.accept()

    btn_qr.clicked.connect(encaisser_qr)
    btn_cash.clicked.connect(encaisser_cash)

    lay.addWidget(btn_qr)
    lay.addWidget(btn_cash)
    dlg.exec()

def _encaissement_formule_produits(parent_widget, on_updated_cb=None):
    """Formule B : Caisse Produits / Marché — Catalogue d'articles et panier."""
    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Caisse Produits / Marché (Catalogue et Panier)")
    dlg.resize(540, 460)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Sélection d'Articles et Panier Client</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    catalogue = [
        ("Confiture Artisanale", 4.00),
        ("Jus de Pomme 1L", 3.50),
        ("Livre Souvenir ASBL", 10.00),
        ("T-Shirt / Goodies", 15.00),
        ("Article Divers / Custom", 1.00)
    ]

    panier = {}

    lbl_cat = QLabel("<b>Catalogue d'Articles Prédéfinis :</b>")
    lay.addWidget(lbl_cat)

    grid_lay = QHBoxLayout()

    lbl_total = QLabel("<b>Total Panier : 0,00 €</b>")
    lbl_total.setObjectName("viewTitle")

    def maj_total():
        tot = sum(qty * price for (_p_nom, price), qty in panier.items())
        lbl_total.setText(f"<b>Total Panier : {tot:,.2f} €</b>".replace(",", "").replace(".", ","))

    for item_name, price in catalogue:
        btn_prod = QPushButton(f"{item_name}\n({price:,.2f} €)".replace(",", "").replace(".", ","))
        btn_prod.setObjectName("secondaryBtn")

        def add_item(p_name=item_name, p_price=price):
            panier[(p_name, p_price)] = panier.get((p_name, p_price), 0) + 1
            maj_total()

        btn_prod.clicked.connect(add_item)
        grid_lay.addWidget(btn_prod)

    lay.addLayout(grid_lay)
    lay.addWidget(lbl_total)

    f_lay = QFormLayout()
    combo_mode = QComboBox()
    combo_mode.addItems(["Cash / Espèces", "QR Code SEPA", "Carte / Terminal"])
    f_lay.addRow("Mode de Paiement :", combo_mode)
    lay.addLayout(f_lay)

    def valider_panier():
        tot = sum(qty * price for (_p_nom, price), qty in panier.items())
        if tot <= 0:
            afficher_message_asbel(dlg, "Panier Vide", "Veuillez ajouter au moins un article au panier.", "error")
            return

        desc_items = ", ".join([f"{qty}x {p_nom}" for (p_nom, _price), qty in panier.items()])
        mode_txt = combo_mode.currentText()

        if "QR" in mode_txt:
            dlg.accept()
            _afficher_sepa_qr_dialog(parent_widget, tot, desc_items, on_updated_cb)
        else:
            now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            tk_num = f"TK-{len(parent_widget.counter_data) + 1:03d}"
            entry = {
                "ticket": tk_num,
                "date": now_str,
                "description": desc_items,
                "mode": mode_txt,
                "montant": tot,
                "statut": "Encaissé"
            }
            parent_widget.counter_data.append(entry)
            parent_widget._sauvegarder_caisse()
            if on_updated_cb:
                on_updated_cb()
            afficher_message_asbel(
                dlg,
                "Vente Validée",
                f"<b>Vente de {tot:,.2f} € enregistrée avec succès !</b><br><br>".replace(",", "").replace(".", ",") +
                f"<b>Articles :</b> {desc_items}",
                "success"
            )
            dlg.accept()

    btn_val = QPushButton("Encaisser le Panier")
    btn_val.setObjectName("primaryBtn")
    icon_btn_val = get_hd_action_icon("save")
    if icon_btn_val:
        btn_val.setIcon(icon_btn_val)
    btn_val.clicked.connect(valider_panier)
    lay.addWidget(btn_val)

    dlg.exec()

def _afficher_sepa_qr_dialog(parent_widget, montant: float, description: str, on_updated_cb=None):
    """Affiche la fenêtre de paiement QR Code SEPA avec VCS unique."""
    meta_data = {}
    if SessionManager.get_path("meta.json").exists():
        try:
            with open(SessionManager.get_path("meta.json"), "r", encoding="utf-8") as f:
                meta_data = json.load(f)
        except Exception as err:
            _log_ignored(err)

    asbl_info = get_asbl_metadata()
    iban_asbl = asbl_info["iban"] or "BE00 0000 0000 0000"
    nom_asbl = asbl_info["nom"] or "Votre ASBL"
    annee = meta_data.get("annee", 2026)

    vcs_seq = len(parent_widget.counter_data) + 1
    mod = vcs_seq % 97 or 97
    vcs_str = f"+++{annee:04d}/9000/{vcs_seq:03d}{mod:02d}+++"

    sepa_data = generer_sepa_qr(iban_asbl, nom_asbl, montant, vcs_str)

    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Paiement QR Code EPC-SEPA")
    dlg.resize(460, 520)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>Scanner pour Payer — {montant:,.2f} €</b>".replace(",", "").replace(".", ","))
    hdr.setObjectName("viewTitle")
    hdr.setAlignment(Qt.AlignCenter)
    lay.addWidget(hdr)

    qpix = matrix_to_qpixmap(sepa_data.get("matrix"), target_px=240)
    if qpix:
        lbl_img = QLabel()
        lbl_img.setAlignment(Qt.AlignCenter)
        lbl_img.setPixmap(qpix)
        lay.addWidget(lbl_img)

    card_info = QFrame()
    card_info.setProperty("class", "card-frame")
    f_info = QFormLayout(card_info)
    f_info.addRow("Montant :", QLabel(f"<b>{montant:,.2f} €</b>".replace(",", "").replace(".", ",")))
    f_info.addRow("Communication VCS :", QLabel(f"<b><font color='{ThemeManager.get_color_hex('info')}'>{vcs_str}</font></b>"))
    f_info.addRow("Bénéficiaire :", QLabel(f"{nom_asbl}"))
    f_info.addRow("Compte IBAN :", QLabel(f"<code>{iban_asbl}</code>"))
    lay.addWidget(card_info)

    def valider_encaissement_qr():
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        tk_num = f"TK-{len(parent_widget.counter_data) + 1:03d}"
        entry = {
            "ticket": tk_num,
            "date": now_str,
            "description": description,
            "mode": "QR Code SEPA",
            "montant": montant,
            "vcs": vcs_str,
            "statut": "Payé (QR SEPA)"
        }
        parent_widget.counter_data.append(entry)
        parent_widget._sauvegarder_caisse()
        if on_updated_cb:
            on_updated_cb()
        afficher_message_asbel(
            dlg,
            "Paiement QR Reçu",
            f"<b>Paiement de {montant:,.2f} € validé avec succès !</b><br>Communication VCS : {vcs_str}".replace(",", "").replace(".", ","),
            "success"
        )
        dlg.accept()

    btn_confirm = QPushButton("Paiement Effectué par le Client")
    btn_confirm.setObjectName("primaryBtn")
    icon_btn_confirm = get_hd_action_icon("save")
    if icon_btn_confirm:
        btn_confirm.setIcon(icon_btn_confirm)
    btn_confirm.clicked.connect(valider_encaissement_qr)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_confirm, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()

def arrete_caisse_dialog(parent_widget, on_updated_cb=None):
    if not parent_widget.counter_data:
        afficher_message_asbel(parent_widget, "Clôture et comptage", "Aucune vente enregistrée dans la session de caisse actuelle.", "info")
        return

    fond_init = float(parent_widget.session_config.get("fond_initial", 100.0))
    tot_elec = sum(float(x.get("montant", 0.0)) for x in parent_widget.counter_data if "QR" in x.get("mode", "") or "Carte" in x.get("mode", ""))

    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Clôture et Comptage de Caisse (Feuille d'Arrêté)")
    dlg.resize(580, 520)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Clôture et Décompte Officiel de Caisse (Annexe 8)</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_esp = QLabel("<b>Décompte physique des pièces et billets dans la caisse :</b>")
    lay.addWidget(lbl_esp)

    billets_widgets = {}
    denom = [("Billets 50 €", 50.0), ("Billets 20 €", 20.0), ("Billets 10 €", 10.0), ("Billets 5 €", 5.0),
             ("Pièces 2 €", 2.0), ("Pièces 1 €", 1.0), ("Pièces 0.50 €", 0.50), ("Petite monnaie (rouleaux)", 1.0)]

    scroll_c = QScrollArea(dlg)
    scroll_c.setWidgetResizable(True)
    scroll_c.setMaximumHeight(160)

    c_widget = QWidget()
    f_count = QFormLayout(c_widget)
    f_count.setVerticalSpacing(6)

    for label_d, val_d in denom:
        spn = QSpinBox()
        spn.setRange(0, 1000)
        spn.setValue(0)
        billets_widgets[(label_d, val_d)] = spn
        f_count.addRow(f"{label_d} :", spn)

    scroll_c.setWidget(c_widget)
    lay.addWidget(scroll_c)

    lbl_tot_compte = QLabel("<b>Total Espèces Compté : 0,00 €</b>")
    lbl_tot_compte.setObjectName("subText")
    lay.addWidget(lbl_tot_compte)

    def maj_comptage():
        tot_c = sum(spn.value() * val_d for (_label_d, val_d), spn in billets_widgets.items())
        recette_nette_esp = max(0.0, tot_c - fond_init)
        recette_globale = recette_nette_esp + tot_elec
        lbl_tot_compte.setText(
            f"<b>Espèces Comptées : {tot_c:,.2f} €</b>&nbsp;|&nbsp; "
            f"<b>Recette Nette Cash : <font color='{ThemeManager.get_color_hex('success')}'>{recette_nette_esp:,.2f} €</font></b>&nbsp;|&nbsp; "
            f"<b>TOTAL CERTIFIÉ : <font color='{ThemeManager.get_color_hex('info')}'>{recette_globale:,.2f} €</font></b>".replace(",", "").replace(".", ",")
        )

    for spn in billets_widgets.values():
        spn.valueChanged.connect(maj_comptage)

    maj_comptage()

    def generer_bilan_pdf():
        tot_c = sum(spn.value() * val_d for (_label_d, val_d), spn in billets_widgets.items())
        recette_nette_esp = max(0.0, tot_c - fond_init)
        recette_globale = recette_nette_esp + tot_elec

        ev_name = parent_widget.session_config.get("evenement", "Comptoir Caisse")
        now_str = datetime.date.today().strftime("%d/%m/%Y")
        clean_slug = ev_name.replace(" ", "_").replace("'", "_")
        pj_filename = f"2026-PJ_Feuille_Caisse_{clean_slug}.pdf"

        target_path = demander_fichier_asbel(
            dlg,
            "Sélectionner l'emplacement de sauvegarde de la Feuille de Caisse PDF",
            "Fichiers PDF (*.pdf)",
            mode="save",
            default_name=pj_filename
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = Path(target_path)

        pdf_content = (
            "======================================================================\n"
            "ASB€L — FEUILLE DE CAISSE NUMÉRIQUE ET DÉCOMPTE D'ARRÊTÉ (AR CSA)\n"
            "======================================================================\n\n"
            f"Événement / Comptoir : {ev_name}\n"
            f"Date d'Arrêté : {now_str}\n\n"
            "1. DÉCOMPTE DES ESPÈCES (FOND ET RECETTES) :\n"
            "----------------------------------------------------------------------\n"
            f"Fond de Caisse Initial [A] : {fond_init:,.2f} €\n"
            f"Total Espèces Physiques Comptées [B] : {tot_c:,.2f} €\n"
            f"Recette Nette Espèces [B - A] : {recette_nette_esp:,.2f} €\n\n"
            "2. ENCAISSEMENTS ÉLECTRONIQUES CERTIFIÉS (QR SEPA / CARTE) :\n"
            "----------------------------------------------------------------------\n"
            f"Total Ventes QR Code SEPA / Carte [C] : {tot_elec:,.2f} €\n\n"
            "3. RECETTE GLOBALE CERTIFIÉE D'ÉVÉNEMENT [ (B - A) + C ] :\n"
            "----------------------------------------------------------------------\n"
            f"TOTAL GÉNÉRAL DE SESSION : {recette_globale:,.2f} €\n\n"
            "[Document d'arrêté généré automatiquement par ASB€L — Pièce justificative certifiée]\n"
        ).replace(",", "").replace(".", ",")

        with open(pdf_path, "w", encoding="utf-8") as f:
            f.write(pdf_content)

        afficher_message_asbel(
            dlg,
            "Clôture Validée",
            f"<b>Arrêté de caisse certifié avec succès !</b><br><br>"
            f"• <b>Recette Nette Espèces :</b> {recette_nette_esp:,.2f} €<br>"
            f"• <b>Recette Électronique (QR/Carte) :</b> {tot_elec:,.2f} €<br>"
            f"• <b>RECETTE GLOBALE SESSION :</b> <b>{recette_globale:,.2f} €</b><br><br>"
            f"<b>Pièce justificative légale générée :</b> {pj_filename}".replace(",", "").replace(".", ","),
            "success"
        )
        dlg.accept()

    btn_pdf = QPushButton("Générer la Feuille de Caisse PDF et Clôturer")
    btn_pdf.setObjectName("primaryBtn")
    icon_btn_pdf = get_hd_action_icon("pdf")
    if icon_btn_pdf:
        btn_pdf.setIcon(icon_btn_pdf)
    btn_pdf.clicked.connect(generer_bilan_pdf)

    lay.addWidget(btn_pdf)
    dlg.exec()

def supprimer_comptoir_dialog(parent_widget, on_updated_cb=None):
    tbl_w = parent_widget.mat_tbl.get_widget(parent_widget.container)
    cur_row = tbl_w.currentRow() if tbl_w else -1

    if cur_row >= 0 and cur_row < len(parent_widget.counter_data):
        item = parent_widget.counter_data[cur_row]
        rep = QMessageBox.question(
            parent_widget,
            "ASB€L — Option de Suppression",
            f"<b>Que souhaitez-vous supprimer ?</b><br><br>"
            f"• <b>Oui :</b> Supprimer uniquement la ligne sélectionnée ({item.get('ticket', '—')} : {item.get('description', '—')})<br>"
            f"• <b>Non :</b> Réinitialiser et effacer COMPLÈTEMENT la session du comptoir caisse",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            QMessageBox.Yes
        )
        if rep == QMessageBox.Yes:
            parent_widget.counter_data.pop(cur_row)
            parent_widget._sauvegarder_caisse()
            if on_updated_cb:
                on_updated_cb()
            afficher_message_asbel(parent_widget, "Suppression", "La ligne sélectionnée a été supprimée.", "success")
            return
        elif rep != QMessageBox.No:
            return

    rep = QMessageBox.question(
        parent_widget,
        "ASB€L — Réinitialiser / Effacer le Comptoir",
        "<b>Voulez-vous réinitialiser et EFFACER COMPLÈTEMENT le comptoir caisse ?</b><br><br>"
        "Cette action va :<br>"
        "• Effacer toutes les lignes et tickets enregistrés.<br>"
        "• Fermer la session de caisse active.<br>"
        "• Remettre l'affichage du comptoir à zéro.",
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No
    )
    if rep == QMessageBox.Yes:
        parent_widget.counter_data = []
        parent_widget.session_config = {
            "evenement": "",
            "formule": "tickets",
            "fond_initial": 0.0,
            "statut": "fermee"
        }
        parent_widget._sauvegarder_caisse()
        if on_updated_cb:
            on_updated_cb()
        afficher_message_asbel(parent_widget, "Réinitialisation", "Le comptoir caisse a été complètement réinitialisé et fermé.", "success")

def exporter_caisse_nomade_dialog(parent_widget):
    target_path = demander_fichier_asbel(
        parent_widget,
        "Sélectionner l'emplacement d'export de la Caisse Nomade",
        "Fichiers JSON Nomades (*.json)",
        mode="save",
        default_name="caisse_nomade_export.json"
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".json"):
        target_path += ".json"

    try:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump({
                "config": parent_widget.session_config,
                "items": parent_widget.counter_data
            }, f, indent=2, ensure_ascii=False)

        # Sauvegarder également dans le répertoire de session
        s_file = SessionManager.get_path("caisse_nomade_export.json")
        shutil.copy(target_path, s_file)

        afficher_message_asbel(parent_widget, "Export Caisse Nomade", f"<b>Session nomade de caisse exportée avec succès !</b><br><br><b>Emplacement :</b><br>{target_path}", "success")
    except Exception as e:
        afficher_message_asbel(parent_widget, "Erreur", f"Erreur lors de l'export nomade : {e}", "error")

def fusionner_caisse_nomade_dialog(parent_widget, on_updated_cb=None):
    sel = demander_fichier_asbel(parent_widget, "Fusionner Caisse Nomade", "Fichiers JSON Nomades (*.json)", mode="open")
    if sel and os.path.exists(sel):
        try:
            with open(sel, "r", encoding="utf-8") as f:
                nomade_data = json.load(f)
            items_to_add = []
            if isinstance(nomade_data, dict):
                if nomade_data.get("config"):
                    parent_widget.session_config = nomade_data.get("config")
                items_to_add = nomade_data.get("items", [])
            elif isinstance(nomade_data, list):
                items_to_add = nomade_data

            if items_to_add:
                parent_widget.counter_data.extend(items_to_add)
                parent_widget._sauvegarder_caisse()
                if on_updated_cb:
                    on_updated_cb()
                afficher_message_asbel(parent_widget, "Fusion Caisse Nomade", f"<b>{len(items_to_add)} ligne(s) de caisse comptoir fusionnée(s) avec succès !</b>", "success")
        except Exception as e:
            afficher_message_asbel(parent_widget, "Erreur", f"Erreur lors de la fusion de caisse : {e}", "error")
