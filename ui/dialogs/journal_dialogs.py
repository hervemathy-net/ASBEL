from core.managers.i18n import I18nManager
"""
Journal Dialogs — Dialogues pour l'Encodage du Livre-Journal
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, datetime, shutil
from pathlib import Path
from decimal import Decimal
from ui.qt_compat import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QComboBox, QDoubleSpinBox, QPushButton, QLabel, Qt
)
from ui.managers import DialogManager, FormManager, create_button
from core.storage.session import SessionManager
from core.managers.pcmn import PCMNManager
from core.models.ecriture import EcritureComptable
from core.utils.helpers import check_exercise_or_prompt
from ui.dialogs.messages import afficher_message_asbel, demander_fichier_asbel
from ui.dialogs.motifs_dialog import charger_motifs_categories, ajouter_ou_mettre_a_jour_motif_categorie
from ui.utils.assets import appliquer_icone, get_hd_action_icon

def saisie_ecriture_dialog(parent_widget, journal_data: list, item_to_edit: dict = None, on_updated_cb=None):
    is_edit = item_to_edit is not None
    if not check_exercise_or_prompt(parent_widget, "Encodage du Livre-Journal"):
        return

    dlg = DialogManager.create_dialog(parent_widget, "Saisie d'Écriture Comptable")
    dlg.setWindowTitle("ASB€L — ️ Modifier une Écriture"if is_edit else "ASB€L —  Encodage d'une Nouvelle Écriture")
    dlg.resize(540, 500)
    appliquer_icone(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>️ Modification d'une Écriture Comptable</b>"if is_edit else "<b>Saisie d'une Nouvelle Écriture au Livre-Journal</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    default_date = str(item_to_edit.get("date", datetime.date.today().strftime("%Y-%m-%d"))) if is_edit else datetime.date.today().strftime("%Y-%m-%d")
    txt_date = QLineEdit(default_date)

    txt_tiers = QLineEdit(str(item_to_edit.get("tiers", "")) if is_edit else "")
    txt_tiers.setPlaceholderText("ex. Proximus / SPF Finances / Famille Martin")

    motifs_dict = charger_motifs_categories()
    all_motifs = sorted(list(motifs_dict.keys()))

    combo_motif = QComboBox()
    combo_motif.setEditable(True)
    combo_motif.addItems(all_motifs)

    combo_cat = QComboBox()
    combo_cat.setEditable(True)

    def maj_sous_categories():
        m_text = combo_motif.currentText().strip()
        known_cats = motifs_dict.get(m_text, [])
        cur_cat_txt = combo_cat.currentText().strip()

        combo_cat.blockSignals(True)
        combo_cat.clear()
        if known_cats:
            combo_cat.addItems(sorted(list(known_cats)))
        if cur_cat_txt:
            combo_cat.setEditText(cur_cat_txt)
        combo_cat.blockSignals(False)

    combo_motif.currentTextChanged.connect(lambda _: maj_sous_categories())
    combo_motif.editTextChanged.connect(lambda _: maj_sous_categories())

    if is_edit:
        m_init = str(item_to_edit.get("motif", ""))
        c_init = str(item_to_edit.get("categorie", item_to_edit.get("sous_categorie", "")))
        combo_motif.setEditText(m_init)
        maj_sous_categories()
        if c_init:
            combo_cat.setEditText(c_init)
    elif all_motifs:
        combo_motif.setCurrentIndex(0)
        maj_sous_categories()

    combo_type = QComboBox()
    combo_type.addItems(["Recette", "Dépense"])
    if is_edit and float(item_to_edit.get("depense", 0)) >0:
        combo_type.setCurrentIndex(1)

    from core.managers.pcmn import PCMNManager
    from core.models.ecriture import EcritureComptable
    from decimal import Decimal

    combo_pcmn = QComboBox()
    pcmn_accs = PCMNManager.load_accounts()
    for c_code, c_info in sorted(pcmn_accs.items()):
        combo_pcmn.addItem(f"{c_code} — {c_info['label']}", c_code)

    def maj_pcmn_auto():
        m_txt = combo_motif.currentText().strip()
        c_txt = combo_cat.currentText().strip()
        is_rec = combo_type.currentIndex() == 0
        code_det = PCMNManager.detect_pcmn_code(m_txt, c_txt, is_recipe=is_rec)
        for i in range(combo_pcmn.count()):
            if combo_pcmn.itemData(i) == code_det:
                combo_pcmn.setCurrentIndex(i)
                break

    combo_motif.currentTextChanged.connect(lambda _: maj_pcmn_auto())
    combo_type.currentIndexChanged.connect(lambda _: maj_pcmn_auto())

    if is_edit:
        pcmn_init = str(item_to_edit.get("pcmn_code", ""))
        if pcmn_init:
            for i in range(combo_pcmn.count()):
                if combo_pcmn.itemData(i) == pcmn_init:
                    combo_pcmn.setCurrentIndex(i)
                    break
        else:
            maj_pcmn_auto()
    else:
        maj_pcmn_auto()

    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.01, 1000000.0)
    val_m = float(item_to_edit.get("recette", 0)) or float(item_to_edit.get("depense", 0)) if is_edit else 50.0
    spn_amount.setValue(val_m)
    spn_amount.setSuffix("€")

    combo_compte = QComboBox()
    combo_compte.addItems(["Banque", "Caisse"])
    if is_edit and "Caisse"in str(item_to_edit.get("compte", item_to_edit.get("mode", ""))):
        combo_compte.setCurrentIndex(1)

    txt_note = QLineEdit(str(item_to_edit.get("note", "")) if is_edit else "")
    txt_pj = QLineEdit(str(item_to_edit.get("pj", "")) if is_edit else "")
    txt_pj.setReadOnly(True)

    btn_browse_pj = QPushButton("Joindre une Pièce...")
    btn_browse_pj.setObjectName("secondaryBtn")
    icon_btn_browse_pj = get_hd_action_icon("open")
    if icon_btn_browse_pj: btn_browse_pj.setIcon(icon_btn_browse_pj)

    def browse_pj():
        sel = demander_fichier_asbel(dlg, "Sélectionner la pièce justificative", "Documents (*.pdf *.png *.jpg *.jpeg *.csv *.txt)", mode="open")
        if sel and os.path.exists(sel):
            doc_dir = SessionManager.get_path("documents")
            doc_dir.mkdir(parents=True, exist_ok=True)
            target = doc_dir / os.path.basename(sel)
            try:
                shutil.copy(sel, target)
                txt_pj.setText(target.name)
            except Exception:
                txt_pj.setText(os.path.basename(sel))

    btn_browse_pj.clicked.connect(browse_pj)

    lbl_date_fb = QLabel()
    lbl_date_fb.setObjectName("subText")
    lbl_amount_fb = QLabel()
    lbl_amount_fb.setObjectName("subText")

    FormManager.validate_date_field(txt_date, lbl_date_fb, required=True)
    FormManager.validate_amount_field(spn_amount, lbl_amount_fb, min_amount=0.01, required=True)

    f_lay.addRow("Date (AAAA-MM-JJ) :", txt_date)
    f_lay.addRow("", lbl_date_fb)
    f_lay.addRow("Tiers / Contact :", txt_tiers)
    f_lay.addRow("Motif / Libellé :", combo_motif)
    f_lay.addRow("Sous-catégorie :", combo_cat)
    f_lay.addRow("Type d'opération :", combo_type)
    f_lay.addRow("Montant (€) :", spn_amount)
    f_lay.addRow("", lbl_amount_fb)
    f_lay.addRow("Compte PCMN (AR/CSA) :", combo_pcmn)
    f_lay.addRow("Compte :", combo_compte)
    f_lay.addRow("Note / Remarque :", txt_note)
    f_lay.addRow("Pièce Justificative :", txt_pj)
    f_lay.addRow("", btn_browse_pj)

    lay.addLayout(f_lay)

    def valider_saisie():
        dt_str = txt_date.text().strip()
        tiers_str = txt_tiers.text().strip() or "Divers"
        motif_str = combo_motif.currentText().strip() or "Opération comptable"
        cat_str = combo_cat.currentText().strip() or "Général"
        m_val = spn_amount.value()
        is_rec = combo_type.currentIndex() == 0
        code_pcmn_val = combo_pcmn.currentData() or "610000"

        ajouter_ou_mettre_a_jour_motif_categorie(motif_str, cat_str)

        m_dec = Decimal(str(m_val)).quantize(Decimal("0.01"))
        ecr_obj = EcritureComptable(
            id_op=item_to_edit.get("id_op") if is_edit else None,
            date=dt_str,
            tiers=tiers_str,
            motif=motif_str,
            categorie=cat_str,
            pcmn_code=code_pcmn_val,
            recette=m_dec if is_rec else Decimal("0.00"),
            depense=Decimal("0.00") if is_rec else m_dec,
            compte=combo_compte.currentText(),
            note=txt_note.text().strip(),
            pj=txt_pj.text().strip() or "—"
        )
        entry = ecr_obj.to_dict()

        if is_edit and item_to_edit in journal_data:
            idx = journal_data.index(item_to_edit)
            entry["numero"] = item_to_edit.get("numero", "")
            journal_data[idx] = entry
        else:
            journal_data.append(entry)

        pass
        if on_updated_cb: on_updated_cb()
        afficher_message_asbel(dlg, "Écriture Enregistrée", f"<b>Écriture de {m_val:,.2f} € enregistrée avec succès !</b>".replace(",", "").replace(".", ","), "success")
        dlg.accept()

    btn_save = QPushButton(I18nManager.tr("save"))
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save: btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(valider_saisie)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel: btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    b_lay = QHBoxLayout()
    b_lay.addWidget(btn_save, 2)
    b_lay.addWidget(btn_cancel, 1)
    lay.addLayout(b_lay)

    dlg.exec()
