"""
TEMPORARY MODULE — to be deleted at the end of the renaming (``git rm core/utils/helpers.py``).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

The real functions now live in ``core.utils.organization``, ``core.utils.structured_reference``
and ``ui.utils.system``. This file only keeps re-exports and lazy facades so that the modules
that have not been processed yet still import. Every caller must import from the original
module; once ``grep -rn "core.utils.helpers"`` finds nothing, this file is removed.
"""

from core.utils.organization import get_organization_metadata
from core.utils.structured_reference import next_structured_reference

# Temporary alias of the former name.
generate_next_vcs = next_structured_reference

__all__ = ["generate_next_vcs", "get_organization_metadata", "next_structured_reference"]


# --- Lazy facades towards the UI layer (avoid circular imports) ---


def open_with_system(*args, **kwargs):
    """Facade for ``ui.utils.system.open_with_system``."""
    from ui.utils.system import open_with_system as _fn

    return _fn(*args, **kwargs)


def show_message(*args, **kwargs):
    """Facade for ``ui.dialogs.messages.show_message``."""
    from ui.dialogs.messages import show_message as _fn

    return _fn(*args, **kwargs)


def require_fiscal_year(*args, **kwargs):
    """Facade for ``ui.dialogs.fiscal_year_wizard.require_fiscal_year``."""
    from ui.dialogs.fiscal_year_wizard import require_fiscal_year as _fn

    return _fn(*args, **kwargs)


def new_fiscal_year_wizard(*args, **kwargs):
    """Facade for ``ui.dialogs.fiscal_year_wizard.new_fiscal_year_wizard``."""
    from ui.dialogs.fiscal_year_wizard import new_fiscal_year_wizard as _fn

    return _fn(*args, **kwargs)


def edit_organization_details(*args, **kwargs):
    """Facade for ``ui.dialogs.legal_dialogs.edit_organization_details``."""
    from ui.dialogs.legal_dialogs import edit_organization_details as _fn

    return _fn(*args, **kwargs)


def show_deadlines_calendar(*args, **kwargs):
    """Facade for ``ui.dialogs.legal_dialogs.show_deadlines_calendar``."""
    from ui.dialogs.legal_dialogs import show_deadlines_calendar as _fn

    return _fn(*args, **kwargs)


def show_supporting_document(*args, **kwargs):
    """Facade for ``ui.dialogs.detail_dialogs.show_supporting_document``."""
    from ui.dialogs.detail_dialogs import show_supporting_document as _fn

    return _fn(*args, **kwargs)


def show_entry_details(*args, **kwargs):
    """Facade for ``ui.dialogs.detail_dialogs.show_entry_details``."""
    from ui.dialogs.detail_dialogs import show_entry_details as _fn

    return _fn(*args, **kwargs)


def handle_import_duplicates(*args, **kwargs):
    """Facade for ``ui.dialogs.messages.handle_import_duplicates``."""
    from ui.dialogs.messages import handle_import_duplicates as _fn

    return _fn(*args, **kwargs)


def get_qicon(*args, **kwargs):
    """Facade for ``ui.utils.assets.get_qicon``."""
    from ui.utils.assets import get_qicon as _fn

    return _fn(*args, **kwargs)


def load_custom_fonts(*args, **kwargs):
    """Facade for ``ui.utils.assets.load_custom_fonts``."""
    from ui.utils.assets import load_custom_fonts as _fn

    return _fn(*args, **kwargs)


def install_linux_desktop_file(*args, **kwargs):
    """Facade for ``ui.utils.assets.install_linux_desktop_file``."""
    from ui.utils.assets import install_linux_desktop_file as _fn

    return _fn(*args, **kwargs)


def get_hd_action_icon(*args, **kwargs):
    """Facade for ``ui.utils.assets.get_hd_action_icon``."""
    from ui.utils.assets import get_hd_action_icon as _fn

    return _fn(*args, **kwargs)


def get_lucide_icon(*args, **kwargs):
    """Facade for ``ui.utils.assets.get_lucide_icon``."""
    from ui.utils.assets import get_lucide_icon as _fn

    return _fn(*args, **kwargs)


def get_icon(*args, **kwargs):
    """Facade for ``ui.managers.get_icon``."""
    from ui.managers import get_icon as _fn

    return _fn(*args, **kwargs)
