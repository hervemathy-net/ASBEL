"""
Reasons dialog — editor of the reasons (natures) and sub-categories of operations.
ASB€L v0.6.5
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from core.utils.filenames import REASONS_CATEGORIES_FILE
from core.utils.session_files import read_session_json, write_session_json
from ui.dialogs.messages import show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.qt_compat import (
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QVBoxLayout,
)

DEFAULT_REASONS = {
    "Cotisations": ["Cotisation membre effectif", "Adhésion membre adhérent", "Cotisation de soutien", "Appel annuel"],
    "Événements et Fêtes": [
        "Achat fournitures et denrées",
        "Recette bar et buvette",
        "Entrée et Billetterie",
        "Commande traiteur",
        "Vente boissons et snacks",
        "Location de salle",
    ],
    "Fournitures et Fonctionnement": [
        "Papeterie et Imprimerie",
        "Petit équipement",
        "Achats divers",
        "Abonnement internet et téléphone",
        "Fournitures de bureau",
    ],
    "Assurances et Administration": [
        "Assurance RC et Accident",
        "Frais de publication Moniteur Belge",
        "Frais postaux et timbres",
        "Honoraires et Greffe",
        "Registre UBO",
    ],
    "Frais bancaires": ["Carte de débit", "Forfait mensuel de compte", "Frais d'extrait et tenues de compte"],
}

REASON_PRESETS = {
    "Nano-ASBL Générale / École / Parents d'élèves": DEFAULT_REASONS,
    "ASBL Sportive et Loisirs": {
        "Cotisations et Licences": ["Cotisation membre", "Licence fédération", "Assurance sportive"],
        "Frais bancaires": ["Carte de débit", "Forfait mensuel"],
        "Compétitions et Stages": ["Frais d'inscription", "Arbitrage et Officiels", "Stage vacances", "Vente équipements"],
        "Infrastructures et Matériel": ["Location salle et terrain", "Achat matériel sportif", "Entretien"],
        "Événements et Buvette": ["Vente boissons et snacks", "Tournoi annuel", "Sponsors"],
    },
    "ASBL Culturelle et Artistique": {
        "Cotisations et Stages": ["Cotisation membre", "Frais d'atelier et stage"],
        "Frais bancaires": ["Carte de débit", "Forfait mensuel"],
        "Spectacles et Expositions": ["Billetterie", "Droits d'auteur et SABAM", "Cachets et Remboursements", "Location matériel"],
        "Communication et Admin": ["Impression affiches et flyers", "Site web et domaine", "Subsides et Subventions"],
    },
}


def load_reasons_categories() -> dict:
    """
    Load the reasons and their sub-categories.

    Returns:
        A dictionary ``{reason: [category, ...]}``. The default reasons are returned when
        the active fiscal year has no (or an invalid) reasons file.
    """
    data = read_session_json(REASONS_CATEGORIES_FILE)
    if isinstance(data, dict) and data:
        return data

    return {reason: list(categories) for reason, categories in DEFAULT_REASONS.items()}


def save_reasons_categories(reasons: dict):
    """
    Save the reasons and their sub-categories in the active fiscal year.

    Args:
        reasons: dictionary ``{reason: [category, ...]}``.
    """
    write_session_json(REASONS_CATEGORIES_FILE, reasons)


def add_or_update_reason_category(reason: str, category: str = ""):
    """
    Register a reason and, optionally, one of its sub-categories.

    Args:
        reason: the reason (nature of the operation); nothing is done when it is empty.
        category: the sub-category to attach to the reason.
    """
    reason = str(reason or "").strip()
    category = str(category or "").strip()
    if not reason:
        return
    reasons = load_reasons_categories()
    if reason not in reasons:
        reasons[reason] = []
    if category and category not in reasons[reason]:
        reasons[reason].append(category)
    save_reasons_categories(reasons)


def edit_reasons_categories_dialog(parent_widget) -> bool:
    """
    Open the editor of the reasons and sub-categories of operations.

    It manages the link between the reasons (natures) and their sub-categories.

    Args:
        parent_widget: widget the dialog is attached to.

    Returns:
        True when the structure has been saved.
    """
    local_reasons = load_reasons_categories()

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("rs_dialog"))

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 18, 18, 18)
    main_lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("rs_header"))
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    sub = QLabel(I18nManager.tr("rs_subtitle"))
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_lay.addWidget(sub)

    group = QGroupBox(I18nManager.tr("rs_group"))
    group_lay = QHBoxLayout(group)
    group_lay.setSpacing(14)

    # Left: list of reasons
    left_lay = QVBoxLayout()
    left_lay.addWidget(QLabel(I18nManager.tr("rs_reasons_label")))

    reasons_list = QListWidget()
    left_lay.addWidget(reasons_list, 1)

    reason_btn_lay = QHBoxLayout()
    btn_add_reason = create_button(I18nManager.tr("add"), role="primary", icon="add")
    btn_rename_reason = create_button(I18nManager.tr("rename"), role="secondary", icon="edit")
    btn_delete_reason = create_button(I18nManager.tr("delete"), role="secondary", icon="delete")

    reason_btn_lay.addWidget(btn_add_reason)
    reason_btn_lay.addWidget(btn_rename_reason)
    reason_btn_lay.addWidget(btn_delete_reason)
    left_lay.addLayout(reason_btn_lay)

    btn_preset = create_button(I18nManager.tr("rs_load_preset"), role="secondary", icon="import", tooltip=I18nManager.tr("rs_load_preset_tooltip"))
    left_lay.addWidget(btn_preset)

    group_lay.addLayout(left_lay, 1)

    # Right: list of sub-categories
    right_lay = QVBoxLayout()
    right_lay.addWidget(QLabel(I18nManager.tr("rs_categories_label")))

    categories_list = QListWidget()
    right_lay.addWidget(categories_list, 1)

    category_btn_lay = QHBoxLayout()
    btn_add_category = create_button(I18nManager.tr("add"), role="primary", icon="add")
    btn_rename_category = create_button(I18nManager.tr("rename"), role="secondary", icon="edit")
    btn_delete_category = create_button(I18nManager.tr("delete"), role="secondary", icon="delete")

    category_btn_lay.addWidget(btn_add_category)
    category_btn_lay.addWidget(btn_rename_category)
    category_btn_lay.addWidget(btn_delete_category)
    right_lay.addLayout(category_btn_lay)

    group_lay.addLayout(right_lay, 1)
    main_lay.addWidget(group)

    def refresh_reasons():
        reasons_list.clear()
        for reason in sorted(local_reasons.keys()):
            reasons_list.addItem(reason)
        if reasons_list.count() > 0:
            reasons_list.setCurrentRow(0)

    def refresh_categories():
        categories_list.clear()
        selected = reasons_list.selectedItems()
        if not selected:
            return
        for category in sorted(local_reasons.get(selected[0].text(), [])):
            categories_list.addItem(category)

    reasons_list.itemSelectionChanged.connect(refresh_categories)

    def add_reason():
        value, ok = QInputDialog.getText(dlg, I18nManager.tr("rs_new_reason"), I18nManager.tr("rs_new_reason_prompt"))
        if ok and value.strip():
            reason = value.strip()
            if reason not in local_reasons:
                local_reasons[reason] = []
                refresh_reasons()

    def rename_reason():
        selected = reasons_list.selectedItems()
        if not selected:
            return
        old_name = selected[0].text()
        value, ok = QInputDialog.getText(
            dlg, I18nManager.tr("rs_rename_reason"), I18nManager.tr("rs_new_name").format(name=old_name), QLineEdit.Normal, old_name
        )
        if ok and value.strip() and value.strip() != old_name:
            local_reasons[value.strip()] = local_reasons.pop(old_name)
            refresh_reasons()

    def delete_reason():
        selected = reasons_list.selectedItems()
        if not selected:
            return
        reason = selected[0].text()
        answer = QMessageBox.question(
            dlg,
            I18nManager.tr("rs_delete_reason"),
            I18nManager.tr("rs_delete_reason_confirm").format(reason=reason),
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer == QMessageBox.Yes:
            local_reasons.pop(reason, None)
            refresh_reasons()

    def add_category():
        selected = reasons_list.selectedItems()
        if not selected:
            show_message(dlg, I18nManager.tr("jr_select_title"), I18nManager.tr("rs_select_reason"), "info")
            return
        reason = selected[0].text()
        value, ok = QInputDialog.getText(dlg, I18nManager.tr("rs_new_category"), I18nManager.tr("rs_new_category_prompt").format(reason=reason))
        if ok and value.strip():
            category = value.strip()
            if category not in local_reasons[reason]:
                local_reasons[reason].append(category)
                refresh_categories()

    def rename_category():
        selected_reason = reasons_list.selectedItems()
        selected_category = categories_list.selectedItems()
        if not selected_reason or not selected_category:
            return
        reason = selected_reason[0].text()
        old_name = selected_category[0].text()
        value, ok = QInputDialog.getText(
            dlg, I18nManager.tr("rs_rename_category"), I18nManager.tr("rs_new_name").format(name=old_name), QLineEdit.Normal, old_name
        )
        if ok and value.strip() and value.strip() != old_name:
            index = local_reasons[reason].index(old_name)
            local_reasons[reason][index] = value.strip()
            refresh_categories()

    def delete_category():
        selected_reason = reasons_list.selectedItems()
        selected_category = categories_list.selectedItems()
        if not selected_reason or not selected_category:
            return
        reason = selected_reason[0].text()
        category = selected_category[0].text()
        if category in local_reasons[reason]:
            local_reasons[reason].remove(category)
            refresh_categories()

    def load_preset():
        preset_names = list(REASON_PRESETS.keys())
        name, ok = QInputDialog.getItem(dlg, I18nManager.tr("rs_preset_title"), I18nManager.tr("rs_preset_prompt"), preset_names, 0, False)
        if ok and name in REASON_PRESETS:
            for reason, categories in REASON_PRESETS[name].items():
                if reason not in local_reasons:
                    local_reasons[reason] = list(categories)
                else:
                    for category in categories:
                        if category not in local_reasons[reason]:
                            local_reasons[reason].append(category)
            refresh_reasons()
            show_message(dlg, I18nManager.tr("rs_preset_done_title"), I18nManager.tr("rs_preset_done").format(name=name), "success")

    btn_add_reason.clicked.connect(add_reason)
    btn_rename_reason.clicked.connect(rename_reason)
    btn_delete_reason.clicked.connect(delete_reason)

    btn_add_category.clicked.connect(add_category)
    btn_rename_category.clicked.connect(rename_category)
    btn_delete_category.clicked.connect(delete_category)

    btn_preset.clicked.connect(load_preset)

    refresh_reasons()

    btn_save = create_button(I18nManager.tr("save"), role="primary", icon="save", tooltip=I18nManager.tr("rs_save_tooltip"))

    def save_structure():
        save_reasons_categories(local_reasons)
        show_message(dlg, I18nManager.tr("rs_saved_title"), I18nManager.tr("rs_saved"), "success")
        dlg.accept()

    btn_save.clicked.connect(save_structure)

    btn_cancel = create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    main_lay.addLayout(btn_lay)

    return dlg.exec() == QDialog.Accepted
