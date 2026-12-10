"""
Counter dialogs — Dialogs of the cash counter (configuration, sales, closing, export and merge)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import os
import shutil
from pathlib import Path

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.sepa.qr_generator import generate_sepa_qr, matrix_to_qpixmap
from core.utils.filenames import COUNTER_EXPORT_FILE, DOCUMENTS_DIR
from core.utils.organization import get_organization_metadata
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_file_path, show_message
from ui.managers.dialog import DialogManager
from ui.managers.icons import get_hd_action_icon
from ui.managers.theme import ThemeManager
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
from ui.utils.assets import apply_window_icon

# Id of the ticket line recording the initial cash float.
_FLOAT_TICKET_ID = "FOND-INIT"
_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M"


def _euro(value) -> str:
    """Format an amount the French way: no thousands separator, decimal comma, euro sign."""
    return f"{value:,.2f} €".replace(",", "").replace(".", ",")


def _fiscal_year() -> int:
    """Return the year of the active fiscal year (the current year when it is unknown)."""
    try:
        return int(get_organization_metadata().get("year"))
    except (TypeError, ValueError):
        return datetime.date.today().year


def _new_ticket(parent_widget, detail: str, mode: str, total: float, status: str, **extra) -> dict:
    """
    Build a ticket line numbered after the existing ones.

    Args:
        parent_widget: The counter view (its ``counter_data`` gives the next number).
        detail: Description of what was sold.
        mode: Payment mode.
        total: Amount of the sale.
        status: Displayed status of the ticket.
        **extra: Additional keys stored in the ticket (e.g. ``structured_reference``).
    """
    return {
        "ticket_id": f"TK-{len(parent_widget.counter_data) + 1:03d}",
        "timestamp": datetime.datetime.now().strftime(_TIMESTAMP_FORMAT),
        "detail": detail,
        "mode": mode,
        "total": total,
        "status": status,
        **extra,
    }


def _record_ticket(parent_widget, ticket: dict, on_updated=None):
    """Append a ticket to the counter, save the counter and notify the caller."""
    parent_widget.counter_data.append(ticket)
    parent_widget._save_counter()
    if on_updated:
        on_updated()


def _float_entry(event_name: str, initial_float: float) -> dict:
    """Build the ticket line recording the initial cash float."""
    return {
        "ticket_id": _FLOAT_TICKET_ID,
        "timestamp": datetime.datetime.now().strftime(_TIMESTAMP_FORMAT),
        "detail": f"Fond de caisse initial — {event_name}",
        "mode": "Espèces / Monnaie",
        "total": initial_float,
        "status": "Fond Initial",
    }


def open_counter(parent_widget, on_updated=None):
    """
    Show the dialogs opening or reconfiguring the counter session.

    When a session is already open, the user first chooses between starting a new one (which
    resets the tickets) and editing the configuration of the current one.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the session has been saved.
    """
    if not require_fiscal_year(parent_widget, "Ouverture du Comptoir Caisse"):
        return

    is_open = parent_widget.session_config.get("status") == "open" and bool(parent_widget.session_config.get("event_name"))
    action_mode = ["new"]  # "new" or "update"

    if is_open or parent_widget.counter_data:
        current_event = parent_widget.session_config.get("event_name", "Comptoir Active")
        dlg_ask = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
        dlg_ask.setWindowTitle("ASB€L — Session Comptoir en cours")
        dlg_ask.resize(480, 260)
        apply_window_icon(dlg_ask)

        lay_ask = QVBoxLayout(dlg_ask)
        lay_ask.setContentsMargins(16, 16, 16, 16)
        lay_ask.setSpacing(12)

        lbl_ask = QLabel(
            f"<b>Une session de comptoir est actuellement ouverte :</b><br>"
            f"<font color='#059669' size='3'><b>{current_event}</b></font><br><br>"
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
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(14)

    hdr = QLabel("<b>Configuration et Choix de la Formule de Caisse</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(12)

    default_event = parent_widget.session_config.get("event_name") if action_mode[0] == "update" else "Bar / Buvette"
    default_float = float(parent_widget.session_config.get("initial_float", 100.0))

    txt_event = QLineEdit(default_event or "Bar / Buvette")
    spn_float = QDoubleSpinBox()
    spn_float.setRange(0, 5000)
    spn_float.setValue(default_float)
    spn_float.setSuffix("€")

    f_lay.addRow("Nom de l'Événement / Stand :", txt_event)
    f_lay.addRow("Fond de Caisse Initial (€) :", spn_float)
    lay.addLayout(f_lay)

    # Choice of the formula
    lbl_formula = QLabel("<b>Sélectionnez la Formule de Caisse :</b>")
    lay.addWidget(lbl_formula)

    rad_tickets = QRadioButton("Formule A : Caisse Tickets / Buvette (Mode Ultra-Rapide)")
    lbl_tickets_desc = QLabel(
        "<i>• Espèces physiques : aucun encodage au verre près (décompte au comptage du soir).<br>• QR Code SEPA : pavé numérique rapide pour générer le code QR instantanément.</i>"
    )
    lbl_tickets_desc.setObjectName("subText")

    rad_products = QRadioButton("Formule B : Caisse Produits / Marché (Catalogue et Articles)")
    lbl_products_desc = QLabel(
        "<i>• Catalogue d'articles avec prix unitaires, panier et calcul automatique du total.<br>• Règlement immédiat au choix en Cash, QR Code SEPA ou Carte.</i>"
    )
    lbl_products_desc.setObjectName("subText")

    if parent_widget.session_config.get("formula") == "products":
        rad_products.setChecked(True)
    else:
        rad_tickets.setChecked(True)

    lay.addWidget(rad_tickets)
    lay.addWidget(lbl_tickets_desc)
    lay.addWidget(rad_products)
    lay.addWidget(lbl_products_desc)

    def start_session():
        event_name = txt_event.text().strip() or "Comptoir"
        initial_float = spn_float.value()
        formula = "products" if rad_products.isChecked() else "tickets"

        parent_widget.session_config = {"event_name": event_name, "formula": formula, "initial_float": initial_float, "status": "open"}

        if action_mode[0] == "new":
            parent_widget.counter_data = [_float_entry(event_name, initial_float)]
        else:
            float_ticket = next((t for t in parent_widget.counter_data if t.get("ticket_id") == _FLOAT_TICKET_ID), None)
            if float_ticket:
                float_ticket["detail"] = f"Fond de caisse initial — {event_name}"
                float_ticket["total"] = initial_float
            else:
                parent_widget.counter_data.insert(0, _float_entry(event_name, initial_float))

        parent_widget._save_counter()
        if on_updated:
            on_updated()

        formula_label = "Caisse Tickets / Buvette" if formula == "tickets" else "Caisse Produits / Marché"
        show_message(
            dlg,
            "Comptoir Configuré",
            f"<b>Comptoir caisse ouvert avec succès pour '{event_name}' !</b><br><br>"
            f"• <b>Formule choisie :</b> {formula_label}<br>"
            f"• <b>Fond de caisse initial :</b> {_euro(initial_float)}",
            "success",
        )
        dlg.accept()

    btn_start = QPushButton("Valider la Configuration de Caisse")
    btn_start.setObjectName("primaryBtn")
    icon_btn_start = get_hd_action_icon("counter")
    if icon_btn_start:
        btn_start.setIcon(icon_btn_start)
    btn_start.clicked.connect(start_session)

    lay.addWidget(btn_start)
    dlg.exec()


def collect_payment(parent_widget, on_updated=None):
    """
    Show the dialog registering a sale at the counter, according to the formula of the session.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the sale has been saved.
    """
    if not require_fiscal_year(parent_widget, "Encaissement Direct"):
        return

    if parent_widget.session_config.get("formula", "tickets") == "tickets":
        _sell_tickets(parent_widget, on_updated)
    else:
        _sell_products(parent_widget, on_updated)


def _sell_tickets(parent_widget, on_updated=None):
    """Formula A (tickets / bar): quick keypad, cash or SEPA QR code."""
    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Caisse Tickets / Buvette (Encaissement Rapide)")
    dlg.resize(480, 360)
    apply_window_icon(dlg)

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

    def pay_by_qr():
        amount = spn_amount.value()
        if amount <= 0:
            show_message(dlg, "Erreur", "Le montant doit être supérieur à 0 €.", "error")
            return
        dlg.accept()
        _show_sepa_qr(parent_widget, amount, "Tickets / Buvette", on_updated)

    def pay_cash():
        amount = spn_amount.value()
        ticket = _new_ticket(parent_widget, "Tickets / Buvette", "Cash / Espèces", amount, "Encaissé Cash")
        _record_ticket(parent_widget, ticket, on_updated)
        show_message(
            dlg,
            "Vente Espèces",
            f"<b>{_euro(amount)} encaissés en liquide !</b><br><br>"
            "<i>Les espèces s'accumulent dans le tiroir-caisse et seront certifiées lors du comptage de clôture.</i>",
            "success",
        )
        dlg.accept()

    btn_qr.clicked.connect(pay_by_qr)
    btn_cash.clicked.connect(pay_cash)

    lay.addWidget(btn_qr)
    lay.addWidget(btn_cash)
    dlg.exec()


def _sell_products(parent_widget, on_updated=None):
    """Formula B (products / market): catalog of articles and basket."""
    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Caisse Produits / Marché (Catalogue et Panier)")
    dlg.resize(540, 460)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(16, 16, 16, 16)
    lay.setSpacing(12)

    hdr = QLabel("<b>Sélection d'Articles et Panier Client</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    catalog = [
        ("Confiture Artisanale", 4.00),
        ("Jus de Pomme 1L", 3.50),
        ("Livre Souvenir ASBL", 10.00),
        ("T-Shirt / Goodies", 15.00),
        ("Article Divers / Custom", 1.00),
    ]

    basket = {}  # (name, unit price) -> quantity

    lbl_catalog = QLabel("<b>Catalogue d'Articles Prédéfinis :</b>")
    lay.addWidget(lbl_catalog)

    grid_lay = QHBoxLayout()

    lbl_total = QLabel("<b>Total Panier : 0,00 €</b>")
    lbl_total.setObjectName("viewTitle")

    def update_total():
        total = sum(quantity * price for (_name, price), quantity in basket.items())
        lbl_total.setText(f"<b>Total Panier : {_euro(total)}</b>")

    for item_name, price in catalog:
        btn_product = QPushButton(f"{item_name}\n({_euro(price)})")
        btn_product.setObjectName("secondaryBtn")

        def add_item(name=item_name, unit_price=price):
            basket[(name, unit_price)] = basket.get((name, unit_price), 0) + 1
            update_total()

        btn_product.clicked.connect(add_item)
        grid_lay.addWidget(btn_product)

    lay.addLayout(grid_lay)
    lay.addWidget(lbl_total)

    f_lay = QFormLayout()
    combo_mode = QComboBox()
    combo_mode.addItems(["Cash / Espèces", "QR Code SEPA", "Carte / Terminal"])
    f_lay.addRow("Mode de Paiement :", combo_mode)
    lay.addLayout(f_lay)

    def validate_basket():
        total = sum(quantity * price for (_name, price), quantity in basket.items())
        if total <= 0:
            show_message(dlg, "Panier Vide", "Veuillez ajouter au moins un article au panier.", "error")
            return

        detail = ", ".join([f"{quantity}x {name}" for (name, _price), quantity in basket.items()])
        mode = combo_mode.currentText()

        if "QR" in mode:
            dlg.accept()
            _show_sepa_qr(parent_widget, total, detail, on_updated)
        else:
            _record_ticket(parent_widget, _new_ticket(parent_widget, detail, mode, total, "Encaissé"), on_updated)
            show_message(
                dlg,
                "Vente Validée",
                f"<b>Vente de {_euro(total)} enregistrée avec succès !</b><br><br><b>Articles :</b> {detail}",
                "success",
            )
            dlg.accept()

    btn_validate = QPushButton("Encaisser le Panier")
    btn_validate.setObjectName("primaryBtn")
    icon_btn_validate = get_hd_action_icon("save")
    if icon_btn_validate:
        btn_validate.setIcon(icon_btn_validate)
    btn_validate.clicked.connect(validate_basket)
    lay.addWidget(btn_validate)

    dlg.exec()


def _show_sepa_qr(parent_widget, amount: float, detail: str, on_updated=None):
    """Show the SEPA QR code payment window, with a unique structured reference."""
    organization = get_organization_metadata()
    iban = organization.get("iban") or "BE00 0000 0000 0000"
    beneficiary_name = organization.get("name") or "Votre ASBL"

    sequence = len(parent_widget.counter_data) + 1
    check_digits = sequence % 97 or 97
    reference = f"+++{_fiscal_year():04d}/9000/{sequence:03d}{check_digits:02d}+++"

    sepa_data = generate_sepa_qr(iban=iban, beneficiary_name=beneficiary_name, amount=amount, reference=reference)

    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Paiement QR Code EPC-SEPA")
    dlg.resize(460, 520)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(f"<b>Scanner pour Payer — {_euro(amount)}</b>")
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
    f_info.addRow("Montant :", QLabel(f"<b>{_euro(amount)}</b>"))
    f_info.addRow("Communication VCS :", QLabel(f"<b><font color='{ThemeManager.get_color_hex('info')}'>{reference}</font></b>"))
    f_info.addRow("Bénéficiaire :", QLabel(f"{beneficiary_name}"))
    f_info.addRow("Compte IBAN :", QLabel(f"<code>{iban}</code>"))
    lay.addWidget(card_info)

    def confirm_payment():
        ticket = _new_ticket(parent_widget, detail, "QR Code SEPA", amount, "Payé (QR SEPA)", structured_reference=reference)
        _record_ticket(parent_widget, ticket, on_updated)
        show_message(
            dlg,
            "Paiement QR Reçu",
            f"<b>Paiement de {_euro(amount)} validé avec succès !</b><br>Communication VCS : {reference}",
            "success",
        )
        dlg.accept()

    btn_confirm = QPushButton("Paiement Effectué par le Client")
    btn_confirm.setObjectName("primaryBtn")
    icon_btn_confirm = get_hd_action_icon("save")
    if icon_btn_confirm:
        btn_confirm.setIcon(icon_btn_confirm)
    btn_confirm.clicked.connect(confirm_payment)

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


def close_counter(parent_widget):
    """
    Show the closing dialog: cash count by denomination and generation of the closing sheet.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
    """
    if not parent_widget.counter_data:
        show_message(parent_widget, "Clôture et comptage", "Aucune vente enregistrée dans la session de caisse actuelle.", "info")
        return

    initial_float = float(parent_widget.session_config.get("initial_float", 100.0))
    electronic_total = sum(float(ticket.get("total", 0.0)) for ticket in parent_widget.counter_data if "QR" in ticket.get("mode", "") or "Carte" in ticket.get("mode", ""))

    dlg = DialogManager.create_dialog(parent_widget, "Comptoir Caisse")
    dlg.setWindowTitle("ASB€L — Clôture et Comptage de Caisse (Feuille d'Arrêté)")
    dlg.resize(580, 520)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Clôture et Décompte Officiel de Caisse (Annexe 8)</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    lbl_esp = QLabel("<b>Décompte physique des pièces et billets dans la caisse :</b>")
    lay.addWidget(lbl_esp)

    count_spinners = {}  # (label, value) -> spinner
    denominations = [
        ("Billets 50 €", 50.0),
        ("Billets 20 €", 20.0),
        ("Billets 10 €", 10.0),
        ("Billets 5 €", 5.0),
        ("Pièces 2 €", 2.0),
        ("Pièces 1 €", 1.0),
        ("Pièces 0.50 €", 0.50),
        ("Petite monnaie (rouleaux)", 1.0),
    ]

    scroll = QScrollArea(dlg)
    scroll.setWidgetResizable(True)
    scroll.setMaximumHeight(160)

    count_widget = QWidget()
    f_count = QFormLayout(count_widget)
    f_count.setVerticalSpacing(6)

    for label, value in denominations:
        spinner = QSpinBox()
        spinner.setRange(0, 1000)
        spinner.setValue(0)
        count_spinners[(label, value)] = spinner
        f_count.addRow(f"{label} :", spinner)

    scroll.setWidget(count_widget)
    lay.addWidget(scroll)

    lbl_counted = QLabel("<b>Total Espèces Compté : 0,00 €</b>")
    lbl_counted.setObjectName("subText")
    lay.addWidget(lbl_counted)

    def totals() -> tuple[float, float, float]:
        """Return the counted cash, the net cash receipts and the global certified receipts."""
        counted = sum(spinner.value() * value for (_label, value), spinner in count_spinners.items())
        net_cash = max(0.0, counted - initial_float)
        return counted, net_cash, net_cash + electronic_total

    def update_count():
        counted, net_cash, global_receipts = totals()
        lbl_counted.setText(
            f"<b>Espèces Comptées : {_euro(counted)}</b>&nbsp;|&nbsp; "
            f"<b>Recette Nette Cash : <font color='{ThemeManager.get_color_hex('success')}'>{_euro(net_cash)}</font></b>&nbsp;|&nbsp; "
            f"<b>TOTAL CERTIFIÉ : <font color='{ThemeManager.get_color_hex('info')}'>{_euro(global_receipts)}</font></b>"
        )

    for spinner in count_spinners.values():
        spinner.valueChanged.connect(update_count)

    update_count()

    def generate_report():
        counted, net_cash, global_receipts = totals()

        event_name = parent_widget.session_config.get("event_name", "Comptoir Caisse")
        date_text = datetime.date.today().strftime("%d/%m/%Y")
        slug = event_name.replace(" ", "_").replace("'", "_")
        file_name = f"{_fiscal_year()}-PJ_Feuille_Caisse_{slug}.pdf"

        target_path = ask_file_path(
            dlg, "Sélectionner l'emplacement de sauvegarde de la Feuille de Caisse PDF", "Fichiers PDF (*.pdf)", mode="save", default_name=file_name
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".pdf"):
            target_path += ".pdf"

        SessionManager.get_path(DOCUMENTS_DIR).mkdir(parents=True, exist_ok=True)

        report = (
            "======================================================================\n"
            "ASB€L — FEUILLE DE CAISSE NUMÉRIQUE ET DÉCOMPTE D'ARRÊTÉ (AR CSA)\n"
            "======================================================================\n\n"
            f"Événement / Comptoir : {event_name}\n"
            f"Date d'Arrêté : {date_text}\n\n"
            "1. DÉCOMPTE DES ESPÈCES (FOND ET RECETTES) :\n"
            "----------------------------------------------------------------------\n"
            f"Fond de Caisse Initial [A] : {_euro(initial_float)}\n"
            f"Total Espèces Physiques Comptées [B] : {_euro(counted)}\n"
            f"Recette Nette Espèces [B - A] : {_euro(net_cash)}\n\n"
            "2. ENCAISSEMENTS ÉLECTRONIQUES CERTIFIÉS (QR SEPA / CARTE) :\n"
            "----------------------------------------------------------------------\n"
            f"Total Ventes QR Code SEPA / Carte [C] : {_euro(electronic_total)}\n\n"
            "3. RECETTE GLOBALE CERTIFIÉE D'ÉVÉNEMENT [ (B - A) + C ] :\n"
            "----------------------------------------------------------------------\n"
            f"TOTAL GÉNÉRAL DE SESSION : {_euro(global_receipts)}\n\n"
            "[Document d'arrêté généré automatiquement par ASB€L — Pièce justificative certifiée]\n"
        )
        Path(target_path).write_text(report, encoding="utf-8")

        show_message(
            dlg,
            "Clôture Validée",
            f"<b>Arrêté de caisse certifié avec succès !</b><br><br>"
            f"• <b>Recette Nette Espèces :</b> {_euro(net_cash)}<br>"
            f"• <b>Recette Électronique (QR/Carte) :</b> {_euro(electronic_total)}<br>"
            f"• <b>RECETTE GLOBALE SESSION :</b> <b>{_euro(global_receipts)}</b><br><br>"
            f"<b>Pièce justificative légale générée :</b> {file_name}",
            "success",
        )
        dlg.accept()

    btn_pdf = QPushButton("Générer la Feuille de Caisse PDF et Clôturer")
    btn_pdf.setObjectName("primaryBtn")
    icon_btn_pdf = get_hd_action_icon("pdf")
    if icon_btn_pdf:
        btn_pdf.setIcon(icon_btn_pdf)
    btn_pdf.clicked.connect(generate_report)

    lay.addWidget(btn_pdf)
    dlg.exec()


def delete_counter(parent_widget, on_updated=None):
    """
    Delete the selected ticket, or reset the whole counter session, after confirmation.

    Args:
        parent_widget: The counter view (exposing ``mat_tbl``, ``container``, ``session_config``
            and ``counter_data``).
        on_updated: Optional function called after the counter has been modified.
    """
    table = parent_widget.mat_tbl.get_widget(parent_widget.container)
    row = table.currentRow() if table else -1

    if 0 <= row < len(parent_widget.counter_data):
        ticket = parent_widget.counter_data[row]
        answer = QMessageBox.question(
            parent_widget,
            "ASB€L — Option de Suppression",
            f"<b>Que souhaitez-vous supprimer ?</b><br><br>"
            f"• <b>Oui :</b> Supprimer uniquement la ligne sélectionnée ({ticket.get('ticket_id', '—')} : {ticket.get('detail', '—')})<br>"
            f"• <b>Non :</b> Réinitialiser et effacer COMPLÈTEMENT la session du comptoir caisse",
            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            QMessageBox.Yes,
        )
        if answer == QMessageBox.Yes:
            parent_widget.counter_data.pop(row)
            parent_widget._save_counter()
            if on_updated:
                on_updated()
            show_message(parent_widget, "Suppression", "La ligne sélectionnée a été supprimée.", "success")
            return
        elif answer != QMessageBox.No:
            return

    answer = QMessageBox.question(
        parent_widget,
        "ASB€L — Réinitialiser / Effacer le Comptoir",
        "<b>Voulez-vous réinitialiser et EFFACER COMPLÈTEMENT le comptoir caisse ?</b><br><br>"
        "Cette action va :<br>"
        "• Effacer toutes les lignes et tickets enregistrés.<br>"
        "• Fermer la session de caisse active.<br>"
        "• Remettre l'affichage du comptoir à zéro.",
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No,
    )
    if answer == QMessageBox.Yes:
        parent_widget.counter_data = []
        parent_widget.session_config = {"event_name": "", "formula": "tickets", "initial_float": 0.0, "status": "closed"}
        parent_widget._save_counter()
        if on_updated:
            on_updated()
        show_message(parent_widget, "Réinitialisation", "Le comptoir caisse a été complètement réinitialisé et fermé.", "success")


def export_counter(parent_widget):
    """
    Export the counter session and its tickets to a JSON file for another device.

    A copy of the file is also stored in the session directory.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
    """
    target_path = ask_file_path(
        parent_widget,
        "Sélectionner l'emplacement d'export de la Caisse Nomade",
        "Fichiers JSON Nomades (*.json)",
        mode="save",
        default_name=COUNTER_EXPORT_FILE,
    )
    if not target_path:
        return

    if not target_path.lower().endswith(".json"):
        target_path += ".json"

    try:
        with open(target_path, "w", encoding="utf-8") as f:
            json.dump({"session": parent_widget.session_config, "tickets": parent_widget.counter_data}, f, indent=2, ensure_ascii=False)

        # Also keep a copy in the session directory
        shutil.copy(target_path, SessionManager.get_path(COUNTER_EXPORT_FILE))

        show_message(
            parent_widget,
            "Export Caisse Nomade",
            f"<b>Session nomade de caisse exportée avec succès !</b><br><br><b>Emplacement :</b><br>{target_path}",
            "success",
        )
    except Exception as err:
        show_message(parent_widget, "Erreur", f"Erreur lors de l'export nomade : {err}", "error")


def merge_counter(parent_widget, on_updated=None):
    """
    Merge a counter export file (see ``export_counter``) into the current counter.

    The session of the file replaces the current one and its tickets are appended.

    Args:
        parent_widget: The counter view (exposing ``session_config`` and ``counter_data``).
        on_updated: Optional function called after the tickets have been merged.
    """
    path = ask_file_path(parent_widget, "Fusionner Caisse Nomade", "Fichiers JSON Nomades (*.json)", mode="open")
    if path and os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            new_tickets = []
            if isinstance(data, dict):
                if data.get("session"):
                    parent_widget.session_config = data.get("session")
                new_tickets = data.get("tickets", [])
            elif isinstance(data, list):
                new_tickets = data

            if new_tickets:
                parent_widget.counter_data.extend(new_tickets)
                parent_widget._save_counter()
                if on_updated:
                    on_updated()
                show_message(
                    parent_widget, "Fusion Caisse Nomade", f"<b>{len(new_tickets)} ligne(s) de caisse comptoir fusionnée(s) avec succès !</b>", "success"
                )
        except Exception as err:
            show_message(parent_widget, "Erreur", f"Erreur lors de la fusion de caisse : {err}", "error")
