"""
Reasons dialog — editor of the reasons (natures) and sub-categories of operations.
ASB€L v0.6.5
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.config import ConfigManager
from core.managers.i18n import I18nManager
from core.utils.filenames import REASONS_CATEGORIES_FILE
from core.utils.session_files import read_session_json, write_session_json
from ui.dialogs.messages import ask_confirmation, show_message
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
    QVBoxLayout,
)

# Structure of the reasons: the translation key of each reason, then those of its sub-categories.
_DEFAULT_STRUCTURE = (
    ("rr_dues", ("rr_dues_effective", "rr_dues_associate", "rr_dues_support", "rr_dues_annual")),
    (
        "rr_events",
        ("rr_events_supplies", "rr_events_bar", "rr_events_tickets", "rr_events_catering", "rr_events_drinks", "rr_events_hall"),
    ),
    (
        "rr_supplies",
        ("rr_supplies_stationery", "rr_supplies_equipment", "rr_supplies_misc", "rr_supplies_internet", "rr_supplies_office"),
    ),
    ("rr_admin", ("rr_admin_insurance", "rr_admin_gazette", "rr_admin_postage", "rr_admin_registry", "rr_admin_ubo")),
    ("rr_bank", ("rr_bank_card", "rr_bank_monthly", "rr_bank_statement")),
)

_SPORT_STRUCTURE = (
    ("rr_sport_dues", ("rr_member_dues", "rr_sport_license", "rr_sport_insurance")),
    ("rr_bank", ("rr_bank_card", "rr_bank_monthly_short")),
    ("rr_sport_competition", ("rr_sport_entry", "rr_sport_referee", "rr_sport_camp", "rr_sport_sales")),
    ("rr_sport_facilities", ("rr_sport_rent", "rr_sport_gear", "rr_sport_upkeep")),
    ("rr_sport_events", ("rr_events_drinks", "rr_sport_tournament", "rr_sport_sponsors")),
)

_CULTURE_STRUCTURE = (
    ("rr_culture_dues", ("rr_member_dues", "rr_culture_workshop")),
    ("rr_bank", ("rr_bank_card", "rr_bank_monthly_short")),
    ("rr_culture_shows", ("rr_culture_ticketing", "rr_culture_rights", "rr_culture_fees", "rr_culture_rental")),
    ("rr_culture_comms", ("rr_culture_print", "rr_culture_web", "rr_culture_grants")),
)

# Name of each preset (translation key) and its structure.
_PRESET_STRUCTURES = (
    ("rr_preset_general", _DEFAULT_STRUCTURE),
    ("rr_preset_sport", _SPORT_STRUCTURE),
    ("rr_preset_culture", _CULTURE_STRUCTURE),
)


def _build_reasons(structure: tuple) -> dict[str, list[str]]:
    """Translate a structure of keys into ``{reason: [category, ...]}`` in the active language."""
    return {I18nManager.tr(reason): [I18nManager.tr(category) for category in categories] for reason, categories in structure}


def get_default_reasons() -> dict[str, list[str]]:
    """
    Return the default reasons and their sub-categories, written in the active language.

    Returns:
        A dictionary ``{reason: [category, ...]}``.
    """
    return _build_reasons(_DEFAULT_STRUCTURE)


def get_reason_presets() -> dict[str, dict[str, list[str]]]:
    """
    Return the activity presets of reasons, written in the active language.

    Returns:
        A dictionary ``{preset name: {reason: [category, ...]}}``.
    """
    return {I18nManager.tr(name): _build_reasons(structure) for name, structure in _PRESET_STRUCTURES}


def load_user_presets() -> dict[str, dict[str, list[str]]]:
    """
    Load the presets of reasons created by the user (shared by all the fiscal years).

    Returns:
        A dictionary ``{preset name: {reason: [category, ...]}}``. Invalid entries are ignored.
    """
    data = ConfigManager.get("reason_presets")
    presets: dict[str, dict[str, list[str]]] = {}
    if not isinstance(data, dict):
        return presets
    for name, reasons in data.items():
        if isinstance(reasons, dict):
            presets[str(name)] = {str(reason): [str(category) for category in categories] for reason, categories in reasons.items() if isinstance(categories, list)}
    return presets


def save_user_preset(name: str, reasons: dict):
    """
    Save a preset of reasons under a name, replacing any user preset with the same name.

    Args:
        name: name of the preset.
        reasons: dictionary ``{reason: [category, ...]}``.
    """
    presets = load_user_presets()
    presets[name] = {reason: list(categories) for reason, categories in reasons.items()}
    ConfigManager.set("reason_presets", presets)


def delete_user_preset(name: str):
    """
    Delete a user preset of reasons.

    Args:
        name: name of the preset; nothing is done when it does not exist.
    """
    presets = load_user_presets()
    if presets.pop(name, None) is not None:
        ConfigManager.set("reason_presets", presets)


def load_reasons_categories() -> dict:
    """
    Load the reasons and their sub-categories.

    Returns:
        A dictionary ``{reason: [category, ...]}``. The default reasons (in the active language) are
        returned when the active fiscal year has no (or an invalid) reasons file.
    """
    data = read_session_json(REASONS_CATEGORIES_FILE)
    if isinstance(data, dict) and data:
        return data

    return get_default_reasons()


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

    preset_btn_lay = QHBoxLayout()
    btn_save_preset = create_button(
        I18nManager.tr("rs_save_preset"), role="secondary", icon="save", tooltip=I18nManager.tr("rs_save_preset_tooltip")
    )
    btn_delete_preset = create_button(
        I18nManager.tr("rs_delete_preset"), role="secondary", icon="delete", tooltip=I18nManager.tr("rs_delete_preset_tooltip")
    )
    preset_btn_lay.addWidget(btn_save_preset)
    preset_btn_lay.addWidget(btn_delete_preset)
    left_lay.addLayout(preset_btn_lay)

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
        if ask_confirmation(dlg, I18nManager.tr("rs_delete_reason"), I18nManager.tr("rs_delete_reason_confirm").format(reason=reason)):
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
        presets = {**get_reason_presets(), **load_user_presets()}
        name, ok = QInputDialog.getItem(dlg, I18nManager.tr("rs_preset_title"), I18nManager.tr("rs_preset_prompt"), list(presets), 0, False)
        if ok and name in presets:
            for reason, categories in presets[name].items():
                if reason not in local_reasons:
                    local_reasons[reason] = list(categories)
                else:
                    for category in categories:
                        if category not in local_reasons[reason]:
                            local_reasons[reason].append(category)
            refresh_reasons()
            show_message(dlg, I18nManager.tr("rs_preset_done_title"), I18nManager.tr("rs_preset_done").format(name=name), "success")

    def save_preset():
        title = I18nManager.tr("rs_preset_name_title")
        name, ok = QInputDialog.getText(dlg, title, I18nManager.tr("rs_preset_name_prompt"))
        if not ok:
            return
        name = name.strip()
        if not name:
            show_message(dlg, title, I18nManager.tr("rs_preset_name_empty"), "warning")
            return
        if name in get_reason_presets():
            show_message(dlg, title, I18nManager.tr("rs_preset_name_reserved"), "warning")
            return
        if name in load_user_presets() and not ask_confirmation(dlg, title, I18nManager.tr("rs_preset_overwrite").format(name=name)):
            return
        save_user_preset(name, local_reasons)
        show_message(dlg, title, I18nManager.tr("rs_preset_saved").format(name=name), "success")

    def delete_preset():
        title = I18nManager.tr("rs_preset_delete_title")
        names = list(load_user_presets())
        if not names:
            show_message(dlg, title, I18nManager.tr("rs_preset_delete_none"), "info")
            return
        name, ok = QInputDialog.getItem(dlg, title, I18nManager.tr("rs_preset_delete_prompt"), names, 0, False)
        if ok and ask_confirmation(dlg, title, I18nManager.tr("rs_preset_delete_confirm").format(name=name)):
            delete_user_preset(name)

    btn_add_reason.clicked.connect(add_reason)
    btn_rename_reason.clicked.connect(rename_reason)
    btn_delete_reason.clicked.connect(delete_reason)

    btn_add_category.clicked.connect(add_category)
    btn_rename_category.clicked.connect(rename_category)
    btn_delete_category.clicked.connect(delete_category)

    btn_preset.clicked.connect(load_preset)
    btn_save_preset.clicked.connect(save_preset)
    btn_delete_preset.clicked.connect(delete_preset)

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
