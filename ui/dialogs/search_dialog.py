from core.managers.i18n import I18nManager
from ui.managers import ThemeManager
from ui.managers import DialogManager
from ui.managers import create_button
"""
Module de Recherche Globale et Filtres Avancés dans le Livre-Journal.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime, re
from pathlib import Path
from ui.qt_compat import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QComboBox, QPushButton, QTableWidgetItem, QFrame, Qt
)
from core.storage.session import SessionManager
from ui.utils.assets import appliquer_icone, get_hd_action_icon
from ui.dialogs.messages import afficher_message_asbel, demander_confirmation_asbel
from ui.dialogs.motifs_dialog import charger_motifs_categories
from ui.components.material_table import MaterialTable
from ui.managers import TableManager

def recherche_filtres_journal_dialog(parent_widget, on_journal_updated_cb=None):
    """
    Ouvre la boîte de dialogue de consultation et recherche avancée dans le Livre-Journal.
    Offre un filtrage multicritère instantané (Mots-clés, Périodes Q1-Q4, Montants, Motifs/Sous-catégories)
    avec export PDF et édition directe des écritures.
    """
    j_path = SessionManager.get_path("journal.json")
    journal_data = []
    if j_path.exists():
        try:
            with open(j_path, "r", encoding="utf-8") as f:
                journal_data = json.load(f)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans search_dialog.py: {err}")

            except Exception:

                pass

    motifs_dict = charger_motifs_categories()

    dlg = QDialog(parent_widget)
    dlg.setWindowTitle("ASB€L —  Recherche Globale et Filtres Avancés (Livre-Journal)")
    dlg.resize(960, 640)
    dlg.setMinimumHeight(480)
    appliquer_icone(dlg)

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 16, 18, 16)
    main_lay.setSpacing(10)

    hdr = QLabel("<b>Consultation et Recherche Avancée dans le Livre-Journal</b>")
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    # Frame des Filtres
    filter_frame = QFrame()
    filter_frame.setProperty("class", "card-frame")
    f_lay = QVBoxLayout(filter_frame)
    f_lay.setContentsMargins(10, 10, 10, 10)
    f_lay.setSpacing(8)

    # R1: Mots-clés et Type
    r1 = QHBoxLayout()
    r1.setSpacing(8)
    lbl_kw = QLabel("<b>Mot-clé :</b>")
    txt_keyword = QLineEdit()
    txt_keyword.setPlaceholderText("Chercher dans libellé, tiers, motif, catégorie, note, N° pièce...")

    lbl_type = QLabel("<b>Type d'écriture :</b>")
    combo_type = QComboBox()
    combo_type.addItems(["Toutes les écritures", "Recettes uniquement", "Dépenses uniquement"])

    r1.addWidget(lbl_kw)
    r1.addWidget(txt_keyword, 2)
    r1.addWidget(lbl_type)
    r1.addWidget(combo_type, 1)
    f_lay.addLayout(r1)

    # R2: Période (Du/Au) et Raccourcis Trimestres
    r2 = QHBoxLayout()
    r2.setSpacing(8)
    r2.addWidget(QLabel("<b>Période (Du) :</b>"))
    txt_date_deb = QLineEdit()
    txt_date_deb.setPlaceholderText("AAAA-MM-JJ")
    txt_date_deb.setMaximumWidth(110)
    r2.addWidget(txt_date_deb)

    r2.addWidget(QLabel("<b>(Au) :</b>"))
    txt_date_fin = QLineEdit()
    txt_date_fin.setPlaceholderText("AAAA-MM-JJ")
    txt_date_fin.setMaximumWidth(110)
    r2.addWidget(txt_date_fin)

    btn_q1 = QPushButton("Q1 (Jan-Mar)")
    btn_q1.setObjectName("secondaryBtn")
    btn_q2 = QPushButton("Q2 (Avr-Juin)")
    btn_q2.setObjectName("secondaryBtn")
    btn_q3 = QPushButton("Q3 (Juil-Sept)")
    btn_q3.setObjectName("secondaryBtn")
    btn_q4 = QPushButton("Q4 (Oct-Déc)")
    btn_q4.setObjectName("secondaryBtn")
    btn_all_year = QPushButton("Tout l'exercice")
    btn_all_year.setObjectName("secondaryBtn")

    ic_cal = get_hd_action_icon("calendar")
    for b in [btn_q1, btn_q2, btn_q3, btn_q4, btn_all_year]:
        if ic_cal: b.setIcon(ic_cal)
        r2.addWidget(b)
    f_lay.addLayout(r2)

    # R3: Montants et Motifs/Sous-catégories
    r3 = QHBoxLayout()
    r3.setSpacing(8)
    r3.addWidget(QLabel("<b>Montant (€) entre :</b>"))
    txt_m_min = QLineEdit()
    txt_m_min.setPlaceholderText("Min €")
    txt_m_min.setMaximumWidth(80)
    r3.addWidget(txt_m_min)

    r3.addWidget(QLabel("<b>et :</b>"))
    txt_m_max = QLineEdit()
    txt_m_max.setPlaceholderText("Max €")
    txt_m_max.setMaximumWidth(80)
    r3.addWidget(txt_m_max)

    r3.addWidget(QLabel("<b>Motif :</b>"))
    combo_motif = QComboBox()
    combo_motif.addItems(["Tous les motifs"] + sorted(list(motifs_dict.keys())))
    r3.addWidget(combo_motif, 1)

    r3.addWidget(QLabel("<b>Sous-catégorie :</b>"))
    combo_cat = QComboBox()
    combo_cat.addItems(["Toutes les sous-catégories"])
    r3.addWidget(combo_cat, 1)
    f_lay.addLayout(r3)

    # R4: Appliquer / Réinitialiser
    r4 = QHBoxLayout()
    btn_search = QPushButton("Appliquer les Filtres")
    btn_search.setObjectName("primaryBtn")
    icon_btn_search = get_hd_action_icon("search")
    if icon_btn_search: btn_search.setIcon(icon_btn_search)
    btn_reset = QPushButton("Réinitialiser les filtres")
    btn_reset.setObjectName("secondaryBtn")
    icon_btn_reset = get_hd_action_icon("refresh")
    if icon_btn_reset: btn_reset.setIcon(icon_btn_reset)

    r4.addWidget(btn_search)
    r4.addWidget(btn_reset)
    r4.addStretch()
    f_lay.addLayout(r4)

    main_lay.addWidget(filter_frame)

    # Bannière Synthèse des Résultats
    summary_frame = QFrame()
    summary_frame.setObjectName("cardSoldeInit")
    sum_lay = QHBoxLayout(summary_frame)
    sum_lay.setContentsMargins(10, 6, 10, 6)
    lbl_summary = QLabel("<b>Résultats :</b>Initialisation...")
    sum_lay.addWidget(lbl_summary)
    main_lay.addWidget(summary_frame)

    # Tableau des résultats de recherche
    tbl_results = MaterialTable([
        "N° Ordre", "Date", "Tiers / Contact", "Motif", "Sous-catégorie",
        "Recette (€)", "Dépense (€)", "Compte", "Note", "Statut PJ"
    ])
    tbl_w = tbl_results.get_widget(dlg)
    main_lay.addWidget(tbl_w, 1)

    current_filtered = []

    def charger_sous_cats():
        m_sel = combo_motif.currentText()
        combo_cat.blockSignals(True)
        combo_cat.clear()
        combo_cat.addItem("Toutes les sous-catégories")
        if m_sel in motifs_dict:
            combo_cat.addItems(sorted(motifs_dict[m_sel]))
        combo_cat.blockSignals(False)
        exec_recherche()

    combo_motif.currentIndexChanged.connect(charger_sous_cats)

    def exec_recherche():
        current_filtered.clear()
        kw = txt_keyword.text().strip().lower()
        d_deb = txt_date_deb.text().strip()
        d_fin = txt_date_fin.text().strip()
        
        try:
            m_min = float(txt_m_min.text().replace(",", ".").strip()) if txt_m_min.text().strip() else None
        except Exception:
            m_min = None

        try:
            m_max = float(txt_m_max.text().replace(",", ".").strip()) if txt_m_max.text().strip() else None
        except Exception:
            m_max = None

        t_idx = combo_type.currentIndex()
        m_sel = combo_motif.currentText() if combo_motif.currentIndex() >0 else None
        c_sel = combo_cat.currentText() if combo_cat.currentIndex() >0 else None

        tot_rec = 0.0
        tot_dep = 0.0

        for op in journal_data:
            # 1. Type
            rec = float(op.get("recette", 0.0))
            dep = float(op.get("depense", 0.0))
            if t_idx == 1 and rec <= 0:
                continue
            if t_idx == 2 and dep <= 0:
                continue

            # 2. Motif / Categorie
            op_m = str(op.get("motif", "")).strip()
            op_c = str(op.get("categorie", op.get("sous_categorie", ""))).strip()
            if m_sel and op_m != m_sel:
                continue
            if c_sel and op_c != c_sel:
                continue

            # 3. Montant
            amt = rec if rec >0 else dep
            if m_min is not None and amt < m_min:
                continue
            if m_max is not None and amt >m_max:
                continue

            # 4. Dates
            op_dt = str(op.get("date", "")).strip()
            if d_deb and op_dt < d_deb:
                continue
            if d_fin and op_dt >d_fin:
                continue

            # 5. Mot-clé
            if kw:
                haystack = f"{op.get('numero','')} {op.get('date','')} {op.get('tiers','')} {op_m} {op_c} {op.get('note','')} {op.get('pj','')}".lower()
                if kw not in haystack:
                    continue

            current_filtered.append(op)
            tot_rec += rec
            tot_dep += dep

        # Mise à jour du tableau
        if current_filtered:
            rows = []
            for op in current_filtered:
                num_item = TableManager.format_cell_item(op.get("numero", "—"), align="center")
                date_item = TableManager.format_cell_item(op.get("date", "—"), align="center")
                tiers_item = TableManager.format_cell_item(op.get("tiers", "—"))
                motif_item = TableManager.format_cell_item(op.get("motif", "—"))
                cat_item = TableManager.format_cell_item(op.get("categorie", "—"))
                rec = float(op.get("recette", 0) or 0)
                dep = float(op.get("depense", 0) or 0)
                rec_item = TableManager.format_amount_item(rec, show_sign=True) if rec > 0 else TableManager.format_cell_item("—", align="right")
                dep_item = TableManager.format_amount_item(-dep, show_sign=False) if dep > 0 else TableManager.format_cell_item("—", align="right")
                compte_item = TableManager.format_cell_item(op.get("compte", "—"), align="center")
                note_item = TableManager.format_cell_item(op.get("note", "—") if op.get("note") else "—")
                pj_str = f"{op.get('pj')}" if op.get("pj") and str(op.get("pj")) not in ["—", "-", "None", "null"] else "—"
                pj_item = TableManager.format_cell_item(pj_str, align="center")

                rows.append([num_item, date_item, tiers_item, motif_item, cat_item, rec_item, dep_item, compte_item, note_item, pj_item])
            TableManager.populate_table(tbl_results, rows)
        else:
            TableManager.populate_table(tbl_results, [], empty_message="Aucune écriture ne correspond aux critères de recherche actuels.")

        res_net = tot_rec - tot_dep
        res_color = "#059669"if res_net >= 0 else "#dc2626"
        res_sign = "+"if res_net >0 else ""
        rec_str = f"+{tot_rec:,.2f} €".replace(",", "").replace(".", ",")
        dep_str = f"-{tot_dep:,.2f} €".replace(",", "").replace(".", ",")
        net_str = f"{res_sign}{res_net:,.2f} €".replace(",", "").replace(".", ",")

        lbl_summary.setText(
            f"<b>Résultats de la recherche :</b>{len(current_filtered)} écriture(s) trouvée(s) etnbsp;|etnbsp; "
            f"Recettes : <b>{rec_str}</b>etnbsp;|etnbsp; "
            f"Dépenses : <b>{dep_str}</b>etnbsp;|etnbsp; "
            f"Solde Sélection : <b><font color='{res_color}'>{net_str}</font></b>"
        )

    # Réglages des raccourcis trimestres
    def fixer_periode(dt_start, dt_end):
        annee = 2026
        meta_p = SessionManager.get_path("meta.json")
        if meta_p.exists():
            try:
                with open(meta_p, "r", encoding="utf-8") as f:
                    annee = json.load(f).get("annee", 2026)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans search_dialog.py: {err}")

                except Exception:

                    pass
        txt_date_deb.setText(f"{annee}-{dt_start}")
        txt_date_fin.setText(f"{annee}-{dt_end}")
        exec_recherche()

    btn_q1.clicked.connect(lambda: fixer_periode("01-01", "03-31"))
    btn_q2.clicked.connect(lambda: fixer_periode("04-01", "06-30"))
    btn_q3.clicked.connect(lambda: fixer_periode("07-01", "09-30"))
    btn_q4.clicked.connect(lambda: fixer_periode("10-01", "12-31"))
    btn_all_year.clicked.connect(lambda: (txt_date_deb.clear(), txt_date_fin.clear(), exec_recherche()))

    def reinitialiser_filtres():
        txt_keyword.clear()
        txt_date_deb.clear()
        txt_date_fin.clear()
        txt_m_min.clear()
        txt_m_max.clear()
        combo_type.setCurrentIndex(0)
        combo_motif.setCurrentIndex(0)
        combo_cat.setCurrentIndex(0)
        exec_recherche()

    btn_search.clicked.connect(exec_recherche)
    btn_reset.clicked.connect(reinitialiser_filtres)

    txt_keyword.textChanged.connect(lambda _: exec_recherche())
    txt_date_deb.textChanged.connect(lambda _: exec_recherche())
    txt_date_fin.textChanged.connect(lambda _: exec_recherche())
    txt_m_min.textChanged.connect(lambda _: exec_recherche())
    txt_m_max.textChanged.connect(lambda _: exec_recherche())
    combo_type.currentIndexChanged.connect(lambda _: exec_recherche())
    combo_cat.currentIndexChanged.connect(lambda _: exec_recherche())

    # Boutons d'action du bas
    b_lay = QHBoxLayout()

    btn_edit = QPushButton("Modifier l'écriture sélectionnée")
    btn_edit.setObjectName("primaryBtn")
    icon_btn_edit = get_hd_action_icon("edit")
    if icon_btn_edit: btn_edit.setIcon(icon_btn_edit)

    btn_del = QPushButton("Supprimer l'écriture")
    btn_del.setObjectName("dangerBtn")
    icon_btn_del = get_hd_action_icon("delete")
    if icon_btn_del: btn_del.setIcon(icon_btn_del)

    btn_export_pdf = QPushButton("Exporter la Sélection en PDF")
    btn_export_pdf.setObjectName("secondaryBtn")
    icon_btn_export_pdf = get_hd_action_icon("pdf")
    if icon_btn_export_pdf: btn_export_pdf.setIcon(icon_btn_export_pdf)

    btn_close = QPushButton(I18nManager.tr("close"))
    btn_close.setObjectName("cancelBtn")
    icon_btn_close = get_hd_action_icon("close")
    if icon_btn_close: btn_close.setIcon(icon_btn_close)

    b_lay.addWidget(btn_edit)
    b_lay.addWidget(btn_del)
    b_lay.addWidget(btn_export_pdf)
    b_lay.addStretch()
    b_lay.addWidget(btn_close)
    main_lay.addLayout(b_lay)

    def modifier_selection():
        tbl_w_obj = tbl_results.get_widget(dlg)
        row = tbl_w_obj.currentRow() if tbl_w_obj else -1
        if row >= 0 and row < len(current_filtered):
            item = current_filtered[row]
            from ui.views.journal_view import JournalView
            # Modifie l'écriture via le parent widget s'il possède la méthode de saisie
            if hasattr(parent_widget, "_saisie_manuelle_action"):
                parent_widget._saisie_manuelle_action(item_to_edit=item)
                # Recharger journal.json
                if j_path.exists():
                    try:
                        with open(j_path, "r", encoding="utf-8") as f:
                            journal_data.clear()
                            journal_data.extend(json.load(f))
                    except Exception as err:

                        try:

                            
                            SessionManager.get_logger().debug(f"Incident ignoré dans search_dialog.py: {err}")

                        except Exception:

                            pass
                exec_recherche()

    def supprimer_selection():
        tbl_w_obj = tbl_results.get_widget(dlg)
        row = tbl_w_obj.currentRow() if tbl_w_obj else -1
        if row >= 0 and row < len(current_filtered):
            item = current_filtered[row]
            if demander_confirmation_asbel(dlg, "Suppression", f"️ Voulez-vous supprimer l'écriture N° {item.get('numero','')} ?"):
                if item in journal_data:
                    journal_data.remove(item)
                    with open(j_path, "w", encoding="utf-8") as f:
                        json.dump(journal_data, f, indent=2, ensure_ascii=False)
                    if callable(on_journal_updated_cb):
                        on_journal_updated_cb()
                    exec_recherche()

    def exporter_pdf():
        if not current_filtered:
            afficher_message_asbel(dlg, "Export PDF", "ℹ️ Aucune écriture dans les résultats actuels à exporter.", "info")
            return

        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = doc_dir / f"Rapport_Recherche_Journal_{datetime.date.today().strftime('%Y%m%d')}.pdf"

        content = "======================================================================\n"
        content += "️ ASB€L — RAPPORT DE RECHERCHE ET FILTRES DANS LE LIVRE-JOURNAL\n"
        content += "======================================================================\n\n"
        content += f"Critère mot-clé : '{txt_keyword.text().strip() or 'Tous'}'| Période : {txt_date_deb.text() or 'Début'} au {txt_date_fin.text() or 'Fin'}\n"
        content += f"Nombre d'opérations extraites : {len(current_filtered)}\n\n"
        content += "----------------------------------------------------------------------\n"
        for op in current_filtered:
            rec = float(op.get("recette", 0))
            dep = float(op.get("depense", 0))
            m_str = f"+{rec:,.2f} €"if rec >0 else f"-{dep:,.2f} €"
            content += f"• {op.get('numero','—')} [{op.get('date','—')}] {op.get('tiers','—')} ({op.get('motif','—')} / {op.get('categorie','—')}) : {m_str}\n"

        with open(pdf_path, "w", encoding="utf-8") as f:
            f.write(content)

        afficher_message_asbel(dlg, "Rapport PDF Généré", f"<b>Rapport PDF enregistré avec succès !</b><br><br><b>Fichier :</b>{pdf_path.name}", "success")

    btn_edit.clicked.connect(modifier_selection)
    btn_del.clicked.connect(supprimer_selection)
    btn_export_pdf.clicked.connect(exporter_pdf)
    btn_close.clicked.connect(dlg.accept)

    # Lancement de la recherche initiale
    exec_recherche()

    dlg.exec()