"""
ASB€L v0.7.64 — Central helpers and lazy facades towards the UI layer
Strict core / ui separation without circular imports.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3

The ``core`` layer never imports ``ui`` at module level. The wrappers at the end of this
file import the UI functions only when they are called, so that views and dialogs can
reach them through ``core.utils.helpers`` without creating import cycles.
"""

import contextlib
import json
import os
from pathlib import Path

from core.storage.session import SessionManager
from core.utils.filenames import META_FILE


def _log_ignored(err: Exception) -> None:
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in helpers.py: {err}")


def _read_meta() -> dict:
    """
    Read the metadata of the active fiscal year.

    Returns:
        The content of ``meta.json``, or an empty dictionary when the file is missing,
        unreadable or not a JSON object.
    """
    meta_path = SessionManager.get_path(META_FILE)
    if not meta_path.exists():
        return {}
    try:
        with open(meta_path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception as err:
        _log_ignored(err)
        return {}


def get_organization_metadata() -> dict:
    """
    Return the official identity of the organization, read from the active container.

    Returns:
        A dictionary with the keys ``name``, ``cbe_number``, ``iban``, ``year`` (int) and
        ``raw`` (the whole content of ``meta.json``). Placeholders are used for the missing values.
    """
    meta = _read_meta()
    return {
        "name": meta.get("org_name") or "Votre ASBL",
        "cbe_number": meta.get("cbe_number") or "0000.000.000",
        "iban": meta.get("iban") or "BE68 0000 0000 0000",
        "year": int(meta.get("year", 2026) or 2026),
        "raw": meta,
    }


def generate_next_vcs(target_year: int | None = None) -> str:
    """
    Generate the next Belgian structured communication (VCS), unique within the container.

    The communication has 12 digits (10-digit base made of the year and a counter, followed by
    2 modulo-97 control digits) and is formatted ``+++XXX/XXXX/XXXXX+++``. The counter is
    persisted in ``meta.json`` (key ``vcs_counter``).

    Args:
        target_year: Year used in the base number. Defaults to the year of the fiscal year.

    Returns:
        The formatted structured communication.
    """
    meta = _read_meta()
    year = int(target_year or meta.get("year", 2026) or 2026)
    counter = int(meta.get("vcs_counter", 0)) + 1
    meta["vcs_counter"] = counter

    try:
        with open(SessionManager.get_path(META_FILE), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)
    except Exception as err:
        _log_ignored(err)

    base_number = int(f"{year:04d}{counter:06d}")
    remainder = base_number % 97
    check_digits = 97 if remainder == 0 else remainder

    full_number = f"{base_number}{check_digits:02d}"
    return f"+++{full_number[:3]}/{full_number[3:7]}/{full_number[7:]}+++"


def open_with_system(path) -> bool:
    """
    Open a file or a folder with the default application of the operating system.

    Qt's ``QDesktopServices`` is tried first, then ``xdg-open`` (Linux), ``os.startfile``
    (Windows) or ``open`` (macOS).

    Args:
        path: Path of the file or folder.

    Returns:
        True if an opening command was launched, False when the path is empty, missing or
        when every method failed.
    """
    if not path:
        return False
    target = Path(path).resolve()
    if not target.exists():
        return False
    try:
        from ui.qt_compat import QDesktopServices, QUrl

        if QDesktopServices.openUrl(QUrl.fromLocalFile(str(target))):
            return True
    except Exception as err:
        _log_ignored(err)

    try:
        import subprocess
        import sys

        if sys.platform.startswith("linux"):
            subprocess.run(["xdg-open", str(target)], check=False)
            return True
        elif sys.platform == "win32":
            os.startfile(str(target))
            return True
        elif sys.platform == "darwin":
            subprocess.run(["open", str(target)], check=False)
            return True
    except Exception as err:
        _log_ignored(err)

    return False


# --- Lazy facades towards the UI layer (avoid circular imports) ---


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
