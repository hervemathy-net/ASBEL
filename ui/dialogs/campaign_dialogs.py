"""
Campaign dialogs — management of the sales campaigns and of their order forms.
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
from core.managers.order_form import OrderFormPdfExporter
from core.managers.session import SessionManager
from core.utils.filenames import CAMPAIGN_EXPORT_FILE, CAMPAIGNS_FILE
from core.utils.organization import get_organization_metadata
from core.utils.structured_reference import next_structured_reference
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import (
    ask_confirmation,
    ask_file_path,
    ask_text,
    show_layout_preview_dialog,
    show_message,
)
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.icons import get_hd_action_icon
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
from ui.utils.assets import apply_window_icon


def _log_ignored(err):
    """Log an ignored incident without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans campaign_dialogs.py: {err}")


def _active_year(parent_widget) -> int:
    """Return the year of the active fiscal year, read from the main window (2026 when unavailable)."""
    return getattr(parent_widget.window(), "active_year", 2026) or 2026


# ---------------------------------------------------------------------------
# Access to the campaign data (shared with the calling view)
# ---------------------------------------------------------------------------
def _load_campaigns() -> list:
    """Read the campaign orders of the active fiscal year (empty list when unavailable)."""
    path = SessionManager.get_path(CAMPAIGNS_FILE)
    if path.exists():
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except Exception as err:
            _log_ignored(err)
    return []


def _get_campaigns_data(parent_widget) -> list:
    """
    Return the (mutable) list of the campaign orders.

    The list of the calling view is used when it exists, otherwise the file of the fiscal year is read.
    """
    data = getattr(parent_widget, "campaigns_data", None)
    if isinstance(data, list):
        return data
    return _load_campaigns()


def _save_campaigns(campaigns_data: list):
    """Write the campaign orders in the active fiscal year."""
    try:
        with open(SessionManager.get_path(CAMPAIGNS_FILE), "w", encoding="utf-8") as f:
            json.dump(campaigns_data, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)


def _format_euro(value) -> str:
    """Format an amount in euros."""
    return f"{float(value or 0):,.2f} €".replace(",", " ").replace(".", ",")


def _campaign_names(campaigns_data: list, active_only: bool = False, default: str = "Événement") -> list:
    """Return the sorted names of the campaigns found in the orders (the open ones only when ``active_only``)."""
    names = {str(order.get("campaign", default)) for order in campaigns_data if order.get("campaign") and not (active_only and order.get("closed"))}
    return sorted(names)


# ---------------------------------------------------------------------------
# Editing of an order
# ---------------------------------------------------------------------------
def edit_order(parent_widget, item: dict, all_campaigns: list | None = None, on_updated=None):
    """
    Edit the details of an order.

    Args:
        parent_widget: widget the dialog is attached to.
        item: the order dictionary, modified in place.
        all_campaigns: campaigns the order can be attached to (a selector is shown when given).
        on_updated: callback called once the order has been saved.
    """
    dlg = DialogManager.create_dialog(parent_widget, "Modification de Commande", min_width=500, min_height=450)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Modification des Informations de la Commande</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    txt_ref = QLineEdit(str(item.get("ref", "")))
    txt_name = QLineEdit(str(item.get("name", "")))

    combo_campaign = QComboBox()
    if all_campaigns:
        for campaign in all_campaigns:
            combo_campaign.addItem(str(campaign.get("name", "")))
        current_campaign = str(item.get("campaign", ""))
        if current_campaign in [combo_campaign.itemText(i) for i in range(combo_campaign.count())]:
            combo_campaign.setCurrentText(current_campaign)

    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.0, 100000.0)
    spn_amount.setValue(float(item.get("amount", 0.0)))
    spn_amount.setSuffix(" €")

    combo_status = QComboBox()
    combo_status.addItems(["En attente", "Livré", "Payé", "Livré et Payé", "Annulé"])
    combo_status.setCurrentText(str(item.get("status", "En attente")))

    txt_note = QLineEdit(str(item.get("note", "")))

    f_lay.addRow("Référence VCS :", txt_ref)
    f_lay.addRow("Nom / Client :", txt_name)
    if all_campaigns:
        f_lay.addRow("Campagne rattachée :", combo_campaign)
    f_lay.addRow("Montant Total (€) :", spn_amount)
    f_lay.addRow("Statut Commande :", combo_status)
    f_lay.addRow("Note / Remarque :", txt_note)

    lay.addLayout(f_lay)

    lbl_total = QLabel()
    lay.addWidget(lbl_total)

    def update_total():
        products = item.get("products", [])
        if products:
            total = sum(float(p.get("quantity", 0)) * float(p.get("price", 0)) for p in products)
            lbl_total.setText(f"<b>Calcul automatique : {_format_euro(total)}</b> ({len(products)} article(s))")

    update_total()

    def save_order():
        item["ref"] = txt_ref.text().strip()
        item["name"] = txt_name.text().strip()
        if all_campaigns:
            item["campaign"] = combo_campaign.currentText()
        item["amount"] = float(spn_amount.value())
        item["status"] = combo_status.currentText()
        item["note"] = txt_note.text().strip()

        if on_updated:
            on_updated()
        show_message(dlg, "Enregistrement", "Fiche de commande mise à jour avec succès !", "success")
        dlg.accept()

    btn_lay = QHBoxLayout()
    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=save_order)
    btn_close = create_button(I18nManager.tr("close"), role="cancel", icon="close", on_click=dlg.reject)
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_close, 1)
    lay.addLayout(btn_lay)

    dlg.exec()


# ---------------------------------------------------------------------------
# Launch of a campaign (wizard)
# ---------------------------------------------------------------------------
def launch_campaign(parent_widget, on_updated=None):
    """
    Open the wizard that creates the order forms of a campaign from a CSV list of participants.

    The wizard registers one order per participant, then generates the double-sided PDF of the order forms.

    Args:
        parent_widget: widget the dialog is attached to (its ``campaigns_data`` list is updated when it exists).
        on_updated: callback called once the orders have been created.
    """
    if not require_fiscal_year(parent_widget, "Lancement d'une Campagne de Précommandes"):
        return

    dlg = DialogManager.create_dialog(parent_widget, "Assistant de Création de Bons de Commande")
    dlg.setWindowTitle("ASB€L — Assistant de Création de Bons de Commande")
    dlg.resize(720, 580)
    dlg.setMinimumHeight(440)
    apply_window_icon(dlg)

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

    def browse_csv():
        selected = ask_file_path(dlg, "Sélectionner le fichier CSV des participants", "Fichiers CSV (*.csv *.txt);;Tous les fichiers (*.*)", mode="open")
        if selected:
            txt_csv_path.setText(selected)

    btn_browse_csv.clicked.connect(browse_csv)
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
        for row, product in enumerate(catalog_items):
            tbl_catalog.setItem(row, 0, QTableWidgetItem(product["name"]))
            tbl_catalog.setItem(row, 1, QTableWidgetItem(_format_euro(product["price"])))

            btn_delete = QPushButton("Supprimer")
            btn_delete.setObjectName("dangerBtn")

            def make_delete(row_index):
                return lambda: remove_catalog_item(row_index)

            btn_delete.clicked.connect(make_delete(row))
            tbl_catalog.setCellWidget(row, 2, btn_delete)

    def remove_catalog_item(row_index):
        if 0 <= row_index < len(catalog_items):
            catalog_items.pop(row_index)
            update_catalog_table()

    def add_catalog_item():
        product_name = txt_prod_name.text().strip()
        if not product_name:
            show_message(dlg, "Produit Invalide", "Veuillez entrer le nom du produit (ex: Pain saucisse).", "warning")
            return
        product_price = float(spin_prod_price.value())

        # Update the price when the product already exists
        for product in catalog_items:
            if product["name"].lower() == product_name.lower():
                product["price"] = product_price
                update_catalog_table()
                txt_prod_name.clear()
                txt_prod_name.setFocus()
                return

        catalog_items.append({"name": product_name, "price": product_price})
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
    btn_view_m1.clicked.connect(lambda: show_layout_preview_dialog(1, dlg))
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
    btn_view_m2.clicked.connect(lambda: show_layout_preview_dialog(2, dlg))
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

    def browse_pdf():
        selected = ask_file_path(
            dlg,
            "Sélectionner le fichier PDF modèle de fond",
            "Fichiers PDF et Images (*.pdf *.png *.jpg *.jpeg);;Fichiers PDF (*.pdf);;Tous les fichiers (*.*)",
            mode="open",
        )
        if selected:
            txt_pdf_path.setText(selected)
            try:
                size_kb = os.path.getsize(selected) / 1024.0
                if size_kb > 500:
                    lbl_pdf_warn.setText(f"<b>Fichier PDF modèle volumineux ({size_kb:.0f} Ko).</b> Recommandation : moins de 500 Ko.")
                else:
                    lbl_pdf_warn.setText(f"<b>Modèle valide ({size_kb:.0f} Ko)</b>")
            except Exception:
                lbl_pdf_warn.setText("")

    btn_browse_pdf.clicked.connect(browse_pdf)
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

    def _read_recipients(csv_file: str) -> list:
        recipients = []
        try:
            raw_rows = []
            for encoding in ["utf-8-sig", "utf-8", "latin1", "cp1252"]:
                try:
                    with open(csv_file, encoding=encoding) as f:
                        sample = f.read(4096)
                        f.seek(0)
                        delimiter = ";" if sample.count(";") > sample.count(",") else ("," if "," in sample else "\t")
                        reader = list(csv.reader(f, delimiter=delimiter))
                        if reader:
                            raw_rows = reader
                            break
                except Exception:
                    continue

            def _is_csv_header(row_cells):
                combined = "".join(str(c).lower() for c in row_cells)
                return any(kw in combined for kw in ["nom", "prénom", "prenom", "client", "contact", "email", "adresse", "rue", "famille", "id", "name"])

            for row_index, row in enumerate(raw_rows):
                if not row:
                    continue
                cells = [str(c).strip() for c in row if str(c).strip()]
                if not cells:
                    continue
                if row_index == 0 and _is_csv_header(cells):
                    continue
                recipients.append(" ".join(cells))
        except Exception as err:
            _log_ignored(err)
        return recipients

    def generate_orders():
        operation_name = txt_op_name.text().strip()
        csv_file = txt_csv_path.text().strip()
        pdf_file = txt_pdf_path.text().strip()
        category = txt_cat.text().strip() or "Ventes"

        if not operation_name:
            show_message(dlg, "Information Requise", "Veuillez indiquer le nom de l'événement / motif.", "warning")
            return

        if not csv_file or not os.path.exists(csv_file):
            show_message(dlg, "Fichier Requis", "Veuillez sélectionner un fichier CSV valide des participants.", "warning")
            return

        if not pdf_file or not os.path.exists(pdf_file):
            show_message(dlg, "Modèle Requis", "Veuillez sélectionner un fichier PDF modèle de fond.", "warning")
            return

        if not catalog_items:
            # Default product when the user has not built a catalog
            catalog_items.append({"name": "Souscription Événement", "price": 5.0})

        catalog = {product["name"]: float(product["price"]) for product in catalog_items}

        slug = "".join(c if c.isalnum() else "_" for c in operation_name).strip("_") or "Campagne"
        default_name = f"bons_commande_{slug}.pdf"
        output_path = ask_file_path(dlg, "Sauvegarder le fichier PDF de Bons de Commande", "Fichiers PDF (*.pdf)", mode="save", default_name=default_name)

        if not (output_path and output_path.strip()):
            return

        if not output_path.lower().endswith(".pdf"):
            output_path += ".pdf"

        recipients = _read_recipients(csv_file) or ["Participant 1"]

        today = datetime.date.today().strftime("%Y-%m-%d")
        year = _active_year(parent_widget)

        new_orders = []
        for number, name in enumerate(recipients, 1):
            new_orders.append(
                {
                    "ref": f"BC-{year}-{number:03d}",
                    "date": today,
                    "name": name,
                    "campaign": operation_name,
                    "category": category,
                    "amount": 0.0,
                    "structured_reference": next_structured_reference(),
                    "form_status": "En attente",
                    "status": "En attente",
                    "items": {},
                    "catalog": catalog,
                }
            )

        campaigns_data = _get_campaigns_data(parent_widget)
        campaigns_data.extend(new_orders)
        _save_campaigns(campaigns_data)

        progress_dlg = QDialog(dlg)
        progress_dlg.setWindowTitle("ASB€L — Génération en cours...")
        progress_dlg.setFixedSize(460, 160)
        progress_dlg.setWindowModality(Qt.ApplicationModal)
        apply_window_icon(progress_dlg)

        progress_lay = QVBoxLayout(progress_dlg)
        progress_lay.setContentsMargins(18, 16, 18, 16)
        progress_lay.setSpacing(10)

        lbl_progress_title = QLabel("<b>Génération des bons de commande en cours...</b>")
        lbl_progress_title.setObjectName("viewTitle")
        lbl_progress_title.setAlignment(Qt.AlignCenter)
        progress_lay.addWidget(lbl_progress_title)

        lbl_progress_status = QLabel("Préparation des données et création des QR codes SEPA...")
        lbl_progress_status.setObjectName("subText")
        lbl_progress_status.setAlignment(Qt.AlignCenter)
        progress_lay.addWidget(lbl_progress_status)

        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(0)
        progress_lay.addWidget(progress_bar)
        progress_dlg.show()
        QApplication.processEvents()

        def update_progress(current, total):
            progress_bar.setMaximum(total)
            progress_bar.setValue(current)
            lbl_progress_status.setText(f"Impression du bulletin {current} / {total} participant(s)...")
            QApplication.processEvents()

        organization = get_organization_metadata()
        layout_mode = 1 if radio_m1.isChecked() else 2

        ok, message = OrderFormPdfExporter.export_order_forms(
            csv_path=csv_file,
            template_pdf_path=pdf_file,
            output_pdf_path=output_path,
            operation_name=operation_name,
            org_name=organization["name"],
            org_iban=organization["iban"],
            layout_mode=layout_mode,
            progress_callback=update_progress,
        )

        progress_dlg.accept()

        if ok:
            try:
                documents_dir = SessionManager.get_path("documents")
                documents_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy(output_path, documents_dir / Path(output_path).name)
            except Exception as err:
                _log_ignored(err)

            if on_updated:
                on_updated()
            show_message(dlg, "Bons de Commande PDF Générés", f"{message}<br><br><b>Fichier PDF enregistré :</b> {Path(output_path).name}", "success")
            dlg.accept()
        else:
            show_message(dlg, "Erreur", message, "error")

    btn_gen.clicked.connect(generate_orders)

    dlg.exec()


# ---------------------------------------------------------------------------
# Payment matching, summary, closing
# ---------------------------------------------------------------------------
def match_payments(parent_widget, on_updated=None):
    """
    Match the unpaid orders with the income entries of the journal.

    An order is matched on its structured reference, or else on the customer name and the amount.

    Args:
        parent_widget: widget the dialogs are attached to.
        on_updated: callback called when at least one payment has been matched.
    """
    if not require_fiscal_year(parent_widget, "Rapprochement Automatique des Paiements"):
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
    for order in campaigns_data:
        if "Payé" in order.get("status", ""):
            continue

        reference = order.get("structured_reference", "")
        customer = str(order.get("name", "")).lower()
        amount = float(order.get("amount", 0.0))

        for entry in journal_data:
            text = f"{entry.get('reason', '')} {entry.get('note', '')} {entry.get('counterparty', '')}".lower()
            income = float(entry.get("income", 0.0))

            # Match on the structured reference, or else on the name and the amount
            reference_match = bool(reference) and reference.replace("+", "").replace("/", "") in text.replace("+", "").replace("/", "")
            name_match = bool(customer) and customer in text and abs(income - amount) < 0.01 and amount > 0
            if reference_match or name_match:
                order["status"] = "Payé (Virement)"
                order["payment_date"] = entry.get("date", "")
                matches += 1
                break

    if matches > 0:
        _save_campaigns(campaigns_data)
        if on_updated:
            on_updated()
        show_message(parent_widget, "Rapprochement VCS", f"<b>{matches} paiement(s) rapproché(s) automatiquement !</b>", "success")
    else:
        show_message(
            parent_widget, "Rapprochement VCS", "Aucun nouveau paiement correspondant n'a été détecté dans les extraits bancaires importés.", "info"
        )


def show_supplier_summary(parent_widget):
    """
    Show the summary of a campaign to hand over to the supplier (number of orders, total, recipients).

    Args:
        parent_widget: widget the dialogs are attached to.
    """
    campaigns_data = _get_campaigns_data(parent_widget)
    if not campaigns_data:
        show_message(parent_widget, "Synthèse Fournisseur", "Aucune commande enregistrée pour générer la synthèse fournisseur.", "info")
        return

    names = _campaign_names(campaigns_data) or ["Campagne"]

    campaign_name, ok = ask_text(parent_widget, "Synthèse Fournisseur", f"Entrez la campagne à synthétiser ({', '.join(names)}) :", default_value=names[0])
    if not ok or not campaign_name:
        return

    orders = [x for x in campaigns_data if str(x.get("campaign", "")).lower() == campaign_name.lower()]
    total_amount = sum(float(x.get("amount", 0.0)) for x in orders)

    summary = f"<b>Synthèse Fournisseur / Bon Global — {campaign_name}</b><br><br>"
    summary += f"• <b>Nombre total de commandes reçues :</b> {len(orders)}<br>"
    summary += f"• <b>Montant total estimé des ventes :</b> {_format_euro(total_amount)}<br><br>"
    summary += "<b>Détail des destinataires et souscriptions :</b><br>"

    for order in orders[:10]:
        summary += f"- {order.get('name', '—')} : {_format_euro(order.get('amount', 0))} ({order.get('form_status', '—')})<br>"
    if len(orders) > 10:
        summary += f"<i>... et {len(orders) - 10} autre(s) commande(s).</i>"

    show_message(parent_widget, "Synthèse Fournisseur", summary, "info")


def close_campaign(parent_widget, on_updated=None):
    """
    Close a campaign definitively and attach a closing report to the matching journal entries.

    Args:
        parent_widget: widget the dialogs are attached to.
        on_updated: callback called once the campaign has been closed.
    """
    if not require_fiscal_year(parent_widget, "Clôture de la Campagne"):
        return

    campaigns_data = _get_campaigns_data(parent_widget)

    names = _campaign_names(campaigns_data, active_only=True) or _campaign_names(campaigns_data)
    if not names:
        show_message(parent_widget, "Clôture de Campagne", "Aucune campagne active enregistrée à clôturer.", "info")
        return

    campaign_name, ok = ask_text(
        parent_widget, "Clôture de Campagne", f"Nom de la campagne à clôturer définitivement ({', '.join(names)}) :", default_value=names[0]
    )
    if not ok or not campaign_name:
        return

    orders = [x for x in campaigns_data if str(x.get("campaign", "")).lower() == campaign_name.lower()]
    for order in orders:
        order["closed"] = True
        order["campaign_status"] = "Clôturée"
    _save_campaigns(campaigns_data)

    today = datetime.date.today().strftime("%d/%m/%Y")
    slug = campaign_name.replace(" ", "_").replace("'", "_")
    report_name = f"{_active_year(parent_widget)}-PJ_Bilan_{slug}.pdf"

    target_path = ask_file_path(
        parent_widget, "Sélectionner l'emplacement de sauvegarde du Bilan de Clôture PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=report_name
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".pdf"):
        target_path += ".pdf"

    documents_dir = SessionManager.get_path("documents")
    documents_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = Path(target_path)

    total_collected = sum(float(x.get("amount", 0) or 0) for x in orders)

    report = (
        "======================================================================\n"
        "ASB€L — BILAN DE SYNTHÈSE NUMÉRIQUE DE CLÔTURE DE CAMPAGNE\n"
        "======================================================================\n\n"
        f"Campagne / Motif : {campaign_name}\n"
        f"Date de Clôture : {today}\n"
        "Statut : CLÔTURÉE ET CERTIFIÉE NUMÉRIQUEMENT\n\n"
        "1. RÉSULTATS FINANCIERS :\n"
        "----------------------------------------------------------------------\n"
        f"Nombre de commandes traitées : {len(orders)}\n"
        f"Montant total encaissé : {_format_euro(total_collected)}\n\n"
        "2. ATTESTATION DE CONFORMITÉ NUMÉRIQUE :\n"
        "----------------------------------------------------------------------\n"
        "Le présent bilan récapitule l'ensemble des souscriptions et encaissements\n"
        f"réalisés pour la campagne '{campaign_name}'. Il est archivé en toute sécurité\n"
        "dans le conteneur d'exercice .asbel et fait office de pièce justificative\n"
        "numérique certifiée pour la comptabilité simplifiée (AR CSA).\n\n"
        "[Document généré automatiquement par ASB€L — Sans signature physique]\n"
    )

    with open(pdf_path, "w", encoding="utf-8") as f:
        f.write(report)

    journal_path = SessionManager.get_path("journal.json")
    if journal_path.exists():
        try:
            with open(journal_path, encoding="utf-8") as f:
                journal_data = json.load(f)
            updated = False
            for entry in journal_data:
                if str(entry.get("reason", "")).lower() == campaign_name.lower():
                    entry["supporting_doc"] = report_name
                    updated = True
            if updated:
                with open(journal_path, "w", encoding="utf-8") as f:
                    json.dump(journal_data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            _log_ignored(err)

    if on_updated:
        on_updated()

    show_message(
        parent_widget,
        "Campagne Clôturée",
        f"<b>La campagne '{campaign_name}' a été clôturée avec succès !</b><br><br>"
        f"<b>Bilan de synthèse numérique généré :</b> {report_name}<br>"
        f"Ce document a été automatiquement rattaché comme pièce justificative aux écritures comptables liées.",
        "success",
    )


# ---------------------------------------------------------------------------
# Deletion
# ---------------------------------------------------------------------------
def delete_campaign_or_order(parent_widget, on_updated=None):
    """
    Delete the order selected in the table of the view, or a whole campaign.

    Args:
        parent_widget: widget the dialogs are attached to (the view exposing the orders table).
        on_updated: callback called once something has been deleted.
    """
    campaigns_data = _get_campaigns_data(parent_widget)
    if not campaigns_data:
        show_message(parent_widget, "Suppression", "Aucune commande enregistrée à supprimer.", "info")
        return

    # The table of the view may be filtered: the row index refers to the displayed list.
    displayed = getattr(parent_widget, "filtered_campaigns_data", None)
    if not isinstance(displayed, list):
        displayed = campaigns_data

    selected_item = None
    orders_table = getattr(parent_widget, "mat_tbl", None)
    container = getattr(parent_widget, "container", None)
    if orders_table is not None:
        table_widget = orders_table.get_widget(container)
        current_row = table_widget.currentRow() if table_widget else -1
        if 0 <= current_row < len(displayed):
            selected_item = displayed[current_row]

    dlg = DialogManager.create_dialog(parent_widget, "Supprimer Campagne ou Bon de Commande")
    dlg.setWindowTitle("ASB€L — Supprimer Campagne ou Bon de Commande")
    dlg.resize(500, 260)
    apply_window_icon(dlg)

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
        ref = selected_item.get("ref", "Ligne")
        customer = selected_item.get("name", "Client")
        btn_del_line.setText(f"Supprimer la commande {ref} ({customer})")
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
        if ask_confirmation(
            parent_widget,
            "Confirmation de Suppression",
            f"<b>Voulez-vous vraiment supprimer la commande {selected_item.get('ref')} ({selected_item.get('name')}) ?</b>",
        ):
            campaigns_data.remove(selected_item)
            _save_campaigns(campaigns_data)
            if on_updated:
                on_updated()
            show_message(parent_widget, "Suppression", "La commande a été supprimée.", "success")

    elif choice[0] == "camp":
        names = _campaign_names(campaigns_data, default="Campagne") or ["Campagne"]

        campaign_name, ok = ask_text(
            parent_widget, "Supprimer une Campagne Entière", f"Nom de la campagne à supprimer intégralement ({', '.join(names)}) :", default_value=names[0]
        )
        if (
            ok
            and campaign_name
            and ask_confirmation(
                parent_widget,
                "Confirmation de Suppression d'une Campagne",
                f"<b>Voulez-vous vraiment supprimer TOUTES les commandes de la campagne '{campaign_name}' ?</b>",
            )
        ):
            # In-place modification: the list is shared with the calling view
            campaigns_data[:] = [x for x in campaigns_data if str(x.get("campaign", "")).lower() != campaign_name.lower()]
            _save_campaigns(campaigns_data)
            if on_updated:
                on_updated()
            show_message(parent_widget, "Suppression de Campagne", f"La campagne '{campaign_name}' et ses commandes ont été supprimées.", "success")


# ---------------------------------------------------------------------------
# Mobile export / merge
# ---------------------------------------------------------------------------
def export_campaign(parent_widget):
    """
    Export the campaign orders to a JSON file, to carry them to another device.

    A copy of the export is also kept in the active fiscal year.

    Args:
        parent_widget: widget the dialogs are attached to.
    """
    campaigns_data = _get_campaigns_data(parent_widget)

    target_path = ask_file_path(
        parent_widget,
        "Sélectionner l'emplacement d'export de la Campagne Nomade",
        "Fichiers JSON Nomades (*.json)",
        mode="save",
        default_name=CAMPAIGN_EXPORT_FILE,
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".json"):
        target_path += ".json"

    try:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump(campaigns_data, f, indent=2, ensure_ascii=False)

        shutil.copy(target_path, SessionManager.get_path(CAMPAIGN_EXPORT_FILE))

        show_message(
            parent_widget, "Export Campagne Nomade", f"<b>Campagne nomade exportée avec succès !</b><br><br><b>Emplacement :</b><br>{target_path}", "success"
        )
    except Exception as err:
        show_message(parent_widget, "Erreur", f"Erreur lors de l'export nomade : {err}", "error")


def merge_campaign(parent_widget, on_updated=None):
    """
    Merge the orders of a campaign export (JSON file) into the orders of the active fiscal year.

    Args:
        parent_widget: widget the dialogs are attached to.
        on_updated: callback called once the orders have been merged.
    """
    selected = ask_file_path(parent_widget, "Fusionner Campagne Nomade", "Fichiers JSON Nomades (*.json)", mode="open")
    if selected and os.path.exists(selected):
        try:
            with open(selected, encoding="utf-8") as f:
                imported_orders = json.load(f)
            if isinstance(imported_orders, list):
                campaigns_data = _get_campaigns_data(parent_widget)
                campaigns_data.extend(imported_orders)
                _save_campaigns(campaigns_data)
                if on_updated:
                    on_updated()
                show_message(
                    parent_widget, "Fusion Campagne Nomade", f"<b>{len(imported_orders)} commande(s) de campagne fusionnée(s) avec succès !</b>", "success"
                )
        except Exception as err:
            show_message(parent_widget, "Erreur", f"Erreur lors de la fusion : {err}", "error")
