"""
Reasons dialog — editor of the reasons (natures) and sub-categories of operations.
ASB€L v0.6.5
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from ui.dialogs.messages import show_message
from ui.managers import DialogManager, create_button
from ui.managers.icons import get_hd_action_icon
from ui.qt_compat import (
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

# Provisional: this constant belongs in core/utils/filenames.py (REASONS_FILE).
REASONS_FILE = "reasons.json"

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


def _log_ignored(err):
    """Log an ignored incident without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans reasons_dialog.py: {err}")


def load_reasons_categories() -> dict:
    """
    Load the reasons and their sub-categories.

    Returns:
        A dictionary ``{reason: [category, ...]}``. The default reasons are returned when
        the active fiscal year has no (or an invalid) reasons file.
    """
    path = SessionManager.get_path(REASONS_FILE)
    if path.exists():
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and data:
                    return data
        except Exception as err:
            _log_ignored(err)

    return {reason: list(categories) for reason, categories in DEFAULT_REASONS.items()}


def save_reasons_categories(reasons: dict):
    """
    Save the reasons and their sub-categories in the active fiscal year.

    Args:
        reasons: dictionary ``{reason: [category, ...]}``.
    """
    try:
        with open(SessionManager.get_path(REASONS_FILE), "w", encoding="utf-8") as f:
            json.dump(reasons, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)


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

    dlg = DialogManager.create_dialog(parent_widget, "Gestionnaire des Motifs et Sous-catégories")

    main_lay = QVBoxLayout(dlg)
    main_lay.setContentsMargins(18, 18, 18, 18)
    main_lay.setSpacing(12)

    hdr = QLabel("<b>Gestionnaire des Motifs et Sous-catégories d'Opérations</b>")
    hdr.setObjectName("viewTitle")
    main_lay.addWidget(hdr)

    sub = QLabel(
        "<i>Définissez les motifs principaux (natures d'opérations) et associez-y leurs sous-catégories. Lors de la saisie d'une écriture, le choix du motif adaptera automatiquement la liste des sous-catégories.</i>"
    )
    sub.setObjectName("subText")
    sub.setWordWrap(True)
    main_lay.addWidget(sub)

    group = QGroupBox("Motifs et Sous-catégories associées")
    group_lay = QHBoxLayout(group)
    group_lay.setSpacing(14)

    # Left: list of reasons
    left_lay = QVBoxLayout()
    left_lay.addWidget(QLabel("<b>Motifs d'opérations (Natures) :</b>"))

    reasons_list = QListWidget()
    left_lay.addWidget(reasons_list, 1)

    reason_btn_lay = QHBoxLayout()
    btn_add_reason = QPushButton("Ajouter")
    btn_add_reason.setObjectName("primaryBtn")
    icon_add_reason = get_hd_action_icon("add")
    if icon_add_reason:
        btn_add_reason.setIcon(icon_add_reason)
    btn_rename_reason = QPushButton("Renommer")
    btn_rename_reason.setObjectName("secondaryBtn")
    icon_rename_reason = get_hd_action_icon("edit")
    if icon_rename_reason:
        btn_rename_reason.setIcon(icon_rename_reason)
    btn_delete_reason = QPushButton("Supprimer")
    btn_delete_reason.setObjectName("secondaryBtn")
    icon_delete_reason = get_hd_action_icon("delete")
    if icon_delete_reason:
        btn_delete_reason.setIcon(icon_delete_reason)

    reason_btn_lay.addWidget(btn_add_reason)
    reason_btn_lay.addWidget(btn_rename_reason)
    reason_btn_lay.addWidget(btn_delete_reason)
    left_lay.addLayout(reason_btn_lay)

    btn_preset = create_button("Charger un modèle prédéfini...", role="secondary", icon="import")
    left_lay.addWidget(btn_preset)

    group_lay.addLayout(left_lay, 1)

    # Right: list of sub-categories
    right_lay = QVBoxLayout()
    right_lay.addWidget(QLabel("<b>Sous-catégories rattachées :</b>"))

    categories_list = QListWidget()
    right_lay.addWidget(categories_list, 1)

    category_btn_lay = QHBoxLayout()
    btn_add_category = QPushButton("Ajouter")
    btn_add_category.setObjectName("primaryBtn")
    icon_add_category = get_hd_action_icon("add")
    if icon_add_category:
        btn_add_category.setIcon(icon_add_category)
    btn_rename_category = QPushButton("Renommer")
    btn_rename_category.setObjectName("secondaryBtn")
    icon_rename_category = get_hd_action_icon("edit")
    if icon_rename_category:
        btn_rename_category.setIcon(icon_rename_category)
    btn_delete_category = QPushButton("Supprimer")
    btn_delete_category.setObjectName("secondaryBtn")
    icon_delete_category = get_hd_action_icon("delete")
    if icon_delete_category:
        btn_delete_category.setIcon(icon_delete_category)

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
        value, ok = QInputDialog.getText(dlg, "Nouveau Motif", "Intitulé du motif principal (ex. Événements et Fêtes) :")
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
        value, ok = QInputDialog.getText(dlg, "Renommer Motif", f"Nouveau nom pour '{old_name}' :", QLineEdit.Normal, old_name)
        if ok and value.strip() and value.strip() != old_name:
            local_reasons[value.strip()] = local_reasons.pop(old_name)
            refresh_reasons()

    def delete_reason():
        selected = reasons_list.selectedItems()
        if not selected:
            return
        reason = selected[0].text()
        answer = QMessageBox.question(
            dlg, "Suppression Motif", f"Supprimer le motif '{reason}' et ses sous-catégories ?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if answer == QMessageBox.Yes:
            local_reasons.pop(reason, None)
            refresh_reasons()

    def add_category():
        selected = reasons_list.selectedItems()
        if not selected:
            show_message(dlg, "Sélection requise", "Veuillez d'abord sélectionner un motif dans la liste de gauche.", "info")
            return
        reason = selected[0].text()
        value, ok = QInputDialog.getText(dlg, "Nouvelle Sous-catégorie", f"Sous-catégorie à ajouter sous '{reason}' :")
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
        value, ok = QInputDialog.getText(dlg, "Renommer Sous-catégorie", f"Nouveau nom pour '{old_name}' :", QLineEdit.Normal, old_name)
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
        name, ok = QInputDialog.getItem(dlg, "Modèle de Motifs", "Choisir un modèle d'activité prédéfini :", preset_names, 0, False)
        if ok and name in REASON_PRESETS:
            for reason, categories in REASON_PRESETS[name].items():
                if reason not in local_reasons:
                    local_reasons[reason] = list(categories)
                else:
                    for category in categories:
                        if category not in local_reasons[reason]:
                            local_reasons[reason].append(category)
            refresh_reasons()
            show_message(dlg, "Modèle Appliqué", f"Le modèle <b>'{name}'</b> a été importé avec succès !", "success")

    btn_add_reason.clicked.connect(add_reason)
    btn_rename_reason.clicked.connect(rename_reason)
    btn_delete_reason.clicked.connect(delete_reason)

    btn_add_category.clicked.connect(add_category)
    btn_rename_category.clicked.connect(rename_category)
    btn_delete_category.clicked.connect(delete_category)

    btn_preset.clicked.connect(load_preset)

    refresh_reasons()

    btn_save = QPushButton("Enregistrer la Structure")
    btn_save.setObjectName("primaryBtn")
    icon_btn_save = get_hd_action_icon("save")
    if icon_btn_save:
        btn_save.setIcon(icon_btn_save)

    def save_structure():
        save_reasons_categories(local_reasons)
        show_message(dlg, "Motifs Enregistrés", "Structure des Motifs et Sous-catégories enregistrée avec succès !", "success")
        dlg.accept()

    btn_save.clicked.connect(save_structure)

    btn_cancel = QPushButton(I18nManager.tr("cancel"))
    btn_cancel.setObjectName("cancelBtn")
    icon_btn_cancel = get_hd_action_icon("close")
    if icon_btn_cancel:
        btn_cancel.setIcon(icon_btn_cancel)
    btn_cancel.clicked.connect(dlg.reject)

    btn_lay = QHBoxLayout()
    btn_lay.addWidget(btn_save, 2)
    btn_lay.addWidget(btn_cancel, 1)
    main_lay.addLayout(btn_lay)

    return dlg.exec() == QDialog.Accepted
