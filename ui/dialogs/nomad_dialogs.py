"""
Nomad dialogs — Export and merge of the nomad files (.pasbel) carrying the campaigns and the counter
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from core.managers.nomad import NomadManager
from core.utils.filenames import NOMAD_EXTENSION
from core.utils.organization import get_organization_metadata
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_file_path, show_message


def export_nomad(parent_widget):
    """
    Create a nomad file with the open campaigns and the counter, to carry them to another device.

    Args:
        parent_widget: Widget the dialogs are attached to.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("nm_export_title")):
        return

    year = get_organization_metadata().get("year")
    target_path = ask_file_path(
        parent_widget,
        I18nManager.tr("nm_export_save"),
        I18nManager.tr("nm_filter"),
        mode="save",
        default_name=I18nManager.tr("nm_default_filename").format(year=year),
    )
    if not target_path:
        return
    if not target_path.lower().endswith(NOMAD_EXTENSION):
        target_path += NOMAD_EXTENSION

    try:
        NomadManager.create_package(target_path)
    except (OSError, ValueError) as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("nm_export_failed").format(error=err), "error")
        return

    show_message(parent_widget, I18nManager.tr("nm_export_title"), I18nManager.tr("nm_export_done").format(path=target_path), "success")


def merge_nomad(parent_widget, on_updated=None):
    """
    Merge a nomad file into the active fiscal year (orders and counter tickets).

    Args:
        parent_widget: Widget the dialogs are attached to.
        on_updated: Optional function called once the file has been merged.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("nm_merge_title")):
        return

    path = ask_file_path(parent_widget, I18nManager.tr("nm_merge_title"), I18nManager.tr("nm_filter"), mode="open")
    if not path:
        return

    try:
        result = NomadManager.merge_package(path)
    except (OSError, ValueError) as err:
        show_message(parent_widget, I18nManager.tr("error"), I18nManager.tr("nm_merge_failed").format(error=err), "error")
        return

    if on_updated:
        on_updated()
    show_message(
        parent_widget,
        I18nManager.tr("nm_merge_title"),
        I18nManager.tr("nm_merge_done").format(added=result["added"], updated=result["updated"], tickets=result["tickets"]),
        "success",
    )
