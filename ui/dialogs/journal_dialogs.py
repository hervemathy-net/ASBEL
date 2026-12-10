"""
Journal dialogs — dialog to add or edit an entry of the journal.
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import os
import shutil
from decimal import Decimal

from core.managers.i18n import I18nManager
from core.managers.pcmn import PCMNManager
from core.managers.session import SessionManager
from core.models.journal_entry import JournalEntry
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_file_path, show_message
from ui.dialogs.reasons_dialog import add_or_update_reason_category, load_reasons_categories
from ui.managers.dialog import DialogManager
from ui.managers.form import FormManager
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)
from ui.utils.assets import apply_window_icon


def edit_journal_entry(parent_widget, journal_data: list, item_to_edit: dict | None = None, on_updated=None):
    """
    Add an entry to the journal, or edit an existing one.

    Args:
        parent_widget: widget the dialog is attached to.
        journal_data: list of entry dictionaries, modified in place.
        item_to_edit: the entry to edit, or None to add a new one.
        on_updated: callback called once the journal has been modified.
    """
    is_edit = item_to_edit is not None
    if not require_fiscal_year(parent_widget, "Encodage du Livre-Journal"):
        return

    dlg = DialogManager.create_dialog(parent_widget, "Saisie d'Écriture Comptable")
    dlg.setWindowTitle("ASB€L — Modifier une Écriture" if is_edit else "ASB€L — Encodage d'une Nouvelle Écriture")
    dlg.resize(540, 500)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel("<b>Modification d'une Écriture Comptable</b>" if is_edit else "<b>Saisie d'une Nouvelle Écriture au Livre-Journal</b>")
    hdr.setObjectName("viewTitle")
    lay.addWidget(hdr)

    f_lay = QFormLayout()
    f_lay.setVerticalSpacing(10)

    default_date = str(item_to_edit.get("date", datetime.date.today().strftime("%Y-%m-%d"))) if is_edit else datetime.date.today().strftime("%Y-%m-%d")
    txt_date = QLineEdit(default_date)

    txt_counterparty = QLineEdit(str(item_to_edit.get("counterparty", "")) if is_edit else "")
    txt_counterparty.setPlaceholderText("ex. Proximus / SPF Finances / Famille Martin")

    reasons = load_reasons_categories()
    all_reasons = sorted(reasons.keys())

    combo_reason = QComboBox()
    combo_reason.setEditable(True)
    combo_reason.addItems(all_reasons)

    combo_category = QComboBox()
    combo_category.setEditable(True)

    def update_categories():
        known_categories = reasons.get(combo_reason.currentText().strip(), [])
        current_category = combo_category.currentText().strip()

        combo_category.blockSignals(True)
        combo_category.clear()
        if known_categories:
            combo_category.addItems(sorted(known_categories))
        if current_category:
            combo_category.setEditText(current_category)
        combo_category.blockSignals(False)

    combo_reason.currentTextChanged.connect(lambda _: update_categories())
    combo_reason.editTextChanged.connect(lambda _: update_categories())

    if is_edit:
        combo_reason.setEditText(str(item_to_edit.get("reason", "")))
        update_categories()
        initial_category = str(item_to_edit.get("category", ""))
        if initial_category:
            combo_category.setEditText(initial_category)
    elif all_reasons:
        combo_reason.setCurrentIndex(0)
        update_categories()

    combo_type = QComboBox()
    combo_type.addItems(["Recette", "Dépense"])
    if is_edit and float(item_to_edit.get("expense", 0)) > 0:
        combo_type.setCurrentIndex(1)

    combo_pcmn = QComboBox()
    for code, info in sorted(PCMNManager.load_accounts().items()):
        combo_pcmn.addItem(f"{code} — {info['label']}", code)

    def select_pcmn_code(code):
        for index in range(combo_pcmn.count()):
            if combo_pcmn.itemData(index) == code:
                combo_pcmn.setCurrentIndex(index)
                break

    def update_pcmn_code():
        code = PCMNManager.detect_pcmn_code(
            combo_reason.currentText().strip(),
            combo_category.currentText().strip(),
            is_income=combo_type.currentIndex() == 0,
        )
        select_pcmn_code(code)

    combo_reason.currentTextChanged.connect(lambda _: update_pcmn_code())
    combo_type.currentIndexChanged.connect(lambda _: update_pcmn_code())

    initial_pcmn = str(item_to_edit.get("pcmn_code", "")) if is_edit else ""
    if initial_pcmn:
        select_pcmn_code(initial_pcmn)
    else:
        update_pcmn_code()

    spn_amount = QDoubleSpinBox()
    spn_amount.setRange(0.01, 1000000.0)
    initial_amount = (float(item_to_edit.get("income", 0)) or float(item_to_edit.get("expense", 0))) if is_edit else 50.0
    spn_amount.setValue(initial_amount)
    spn_amount.setSuffix("€")

    combo_account = QComboBox()
    combo_account.addItems(["Banque", "Caisse"])
    if is_edit and "Caisse" in str(item_to_edit.get("account", "")):
        combo_account.setCurrentIndex(1)

    txt_note = QLineEdit(str(item_to_edit.get("note", "")) if is_edit else "")
    txt_supporting_doc = QLineEdit(str(item_to_edit.get("supporting_doc", "")) if is_edit else "")
    txt_supporting_doc.setReadOnly(True)

    btn_browse_doc = QPushButton("Joindre une Pièce...")
    btn_browse_doc.setObjectName("secondaryBtn")
    icon_btn_browse_doc = get_hd_action_icon("open")
    if icon_btn_browse_doc:
        btn_browse_doc.setIcon(icon_btn_browse_doc)

    def browse_document():
        source = ask_file_path(dlg, "Sélectionner la pièce justificative", "Documents (*.pdf *.png *.jpg *.jpeg *.csv *.txt)", mode="open")
        if source and os.path.exists(source):
            documents_dir = SessionManager.get_path("documents")
            documents_dir.mkdir(parents=True, exist_ok=True)
            target = documents_dir / os.path.basename(source)
            try:
                shutil.copy(source, target)
                txt_supporting_doc.setText(target.name)
            except Exception:
                txt_supporting_doc.setText(os.path.basename(source))

    btn_browse_doc.clicked.connect(browse_document)

    lbl_date_feedback = QLabel()
    lbl_date_feedback.setObjectName("subText")
    lbl_amount_feedback = QLabel()
    lbl_amount_feedback.setObjectName("subText")

    FormManager.validate_date_field(txt_date, lbl_date_feedback, required=True)
    FormManager.validate_amount_field(spn_amount, lbl_amount_feedback, min_amount=0.01, required=True)

    f_lay.addRow("Date (AAAA-MM-JJ) :", txt_date)
    f_lay.addRow("", lbl_date_feedback)
    f_lay.addRow("Tiers / Contact :", txt_counterparty)
    f_lay.addRow("Motif / Libellé :", combo_reason)
    f_lay.addRow("Sous-catégorie :", combo_category)
    f_lay.addRow("Type d'opération :", combo_type)
    f_lay.addRow("Montant (€) :", spn_amount)
    f_lay.addRow("", lbl_amount_feedback)
    f_lay.addRow("Compte PCMN (AR/CSA) :", combo_pcmn)
    f_lay.addRow("Compte :", combo_account)
    f_lay.addRow("Note / Remarque :", txt_note)
    f_lay.addRow("Pièce Justificative :", txt_supporting_doc)
    f_lay.addRow("", btn_browse_doc)

    lay.addLayout(f_lay)

    def save_entry():
        amount_value = spn_amount.value()
        is_income = combo_type.currentIndex() == 0
        reason = combo_reason.currentText().strip() or "Opération comptable"
        category = combo_category.currentText().strip() or "Général"

        add_or_update_reason_category(reason, category)

        amount = Decimal(str(amount_value)).quantize(Decimal("0.01"))
        journal_entry = JournalEntry(
            entry_id=item_to_edit.get("entry_id") if is_edit else None,
            date=txt_date.text().strip(),
            counterparty=txt_counterparty.text().strip() or "Divers",
            reason=reason,
            category=category,
            pcmn_code=combo_pcmn.currentData() or "610000",
            income=amount if is_income else Decimal("0.00"),
            expense=Decimal("0.00") if is_income else amount,
            account=combo_account.currentText(),
            note=txt_note.text().strip(),
            supporting_doc=txt_supporting_doc.text().strip() or "—",
            number=str(item_to_edit.get("number", "")) if is_edit else "",
        )
        entry = journal_entry.to_dict()

        if is_edit and item_to_edit in journal_data:
            journal_data[journal_data.index(item_to_edit)] = entry
        else:
            journal_data.append(entry)

        if on_updated:
            on_updated()
        show_message(
            dlg, "Écriture Enregistrée", f"<b>Écriture de {amount_value:,.2f} € enregistrée avec succès !</b>".replace(",", "").replace(".", ","), "success"
        )
        dlg.accept()

    btn_save = QPushButton(I18nManager.tr("save"))
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save:
        btn_save.setIcon(icon_btn_save)
    btn_save.clicked.connect(save_entry)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    lay.addLayout(btn_lay)

    dlg.exec()
