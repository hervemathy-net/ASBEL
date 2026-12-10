"""
UI dialogs package — Dialogs, message windows and wizards
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.dialogs.detail_dialogs import (
    show_entry_details,
    show_supporting_document,
)
from ui.dialogs.fiscal_year_wizard import (
    new_fiscal_year_wizard,
    require_fiscal_year,
)
from ui.dialogs.legal_dialogs import (
    edit_organization_details,
    show_deadlines_calendar,
    show_overdue_reminder,
)
from ui.dialogs.messages import (
    ask_confirmation,
    ask_file_path,
    ask_number,
    ask_text,
    choose_duplicates_to_keep_dialog,
    show_layout_preview_dialog,
    show_message,
)
from ui.dialogs.reasons_dialog import (
    add_or_update_reason_category,
    edit_reasons_categories_dialog,
    load_reasons_categories,
    save_reasons_categories,
)
from ui.dialogs.search_dialogs import search_journal

__all__ = [
    "add_or_update_reason_category",
    "ask_confirmation",
    "ask_file_path",
    "ask_number",
    "ask_text",
    "choose_duplicates_to_keep_dialog",
    "edit_organization_details",
    "edit_reasons_categories_dialog",
    "load_reasons_categories",
    "new_fiscal_year_wizard",
    "require_fiscal_year",
    "save_reasons_categories",
    "search_journal",
    "show_deadlines_calendar",
    "show_entry_details",
    "show_layout_preview_dialog",
    "show_message",
    "show_overdue_reminder",
    "show_supporting_document",
]
