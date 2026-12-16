"""
Bank Statement Dialogs — ASB€L
Reminder about the monthly bank statements of the fiscal year.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.bank_statements import BankStatementManager
from core.managers.i18n import I18nManager
from ui.dialogs.messages import ask_confirmation


def remind_statements(parent) -> None:
    """
    Remind the user that bank statements are not confirmed, and offer to open the documents archive.

    Does nothing when no fiscal year is open or when every statement is confirmed.

    Args:
        parent: Widget the dialog is attached to (the main window).
    """
    status = BankStatementManager.get_status()
    if status is None or status["is_complete"]:
        return

    message = I18nManager.tr("da_st_remind").format(
        year=status["year"],
        period=BankStatementManager.format_period(status),
        archived=status["archived_count"],
    )
    if ask_confirmation(parent, I18nManager.tr("da_st_title"), message):
        window = parent.window()
        if hasattr(window, "display_module"):
            window.display_module("documents")
