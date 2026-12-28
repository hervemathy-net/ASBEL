"""
Generate the screenshots of the user manual, one set per language, in docs/manual/images/<lang>/.

The script never touches the real configuration of the user: config.json and the session
directory are redirected to a temporary folder, filled with fictitious data.

Usage: uv run python tools/generate_screenshots.py --lang fr     (fr, nl, de, en or all)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import argparse
import datetime
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from core.managers.i18n import SUPPORTED_LANGUAGES

IMAGES_DIR = ROOT / "docs" / "manual" / "images"
WINDOW_SIZE = (1280, 820)

# (module key of the main window, name of the image)
MODULE_IMAGES = (
    ("dashboard", "dashboard"),
    ("journal", "journal"),
    ("campaigns", "campaigns"),
    ("counter", "counter"),
    ("members", "members"),
    ("satellites", "regulatory_tools"),
    ("governance", "governance"),
    ("documents", "documents"),
    ("reports", "reports"),
    ("settings", "settings"),
)


def settle(app, rounds: int = 8) -> None:
    """Let Qt process its pending events (layouts, repaints) before a capture."""
    for _ in range(rounds):
        app.processEvents()
        time.sleep(0.03)


def grab_dialog(app, opener, target: Path) -> bool:
    """
    Open a modal dialog, capture it, then close it.

    The opener blocks in ``exec()``, so a timer takes the capture from inside the event loop.

    Args:
        app: The QApplication.
        opener: Function opening the modal dialog.
        target: Image file to write.

    Returns:
        True when a dialog was captured.
    """
    from ui.qt_compat import QTimer

    state = {"attempts": 0, "done": False, "finished": False}

    def capture():
        if state["finished"]:
            return
        dialog = app.activeModalWidget()
        if dialog is None:
            state["attempts"] += 1
            if state["attempts"] < 10:
                QTimer.singleShot(200, capture)
            return
        settle(app, 4)
        dialog.grab().save(str(target))
        state["done"] = True
        dialog.close()

    def sweep():
        # A dialog chained after the captured one must not keep the script blocked: close it
        if state["done"]:
            chained = app.activeModalWidget()
            if chained is not None:
                chained.close()

    sweeper = QTimer()
    sweeper.timeout.connect(sweep)
    sweeper.start(300)
    QTimer.singleShot(400, capture)
    try:
        opener()
    finally:
        # A pending capture must never photograph the next dialog
        state["finished"] = True
        sweeper.stop()
    return state["done"]


def build_data(year: int):
    """
    Build the fictitious fiscal year: metadata, journal entries and members.

    Texts come from the translations, so they follow the active language.
    """
    from core.managers.i18n import I18nManager

    tr = I18nManager.tr
    meta = {
        "year": year,
        "org_name": "Les Amis du Quartier",
        "cbe_number": "0123.456.789",
        "iban": "BE68 5390 0754 7034",
        "initial_bank_balance": 1250.00,
        "initial_cash_balance": 150.00,
    }
    journal = [
        (f"{year}-01-15", "Famille Martin", "rr_dues", "rr_dues_effective", 25.00, 0.00, "bank", "700000"),
        (f"{year}-01-22", "Famille Dupont", "rr_dues", "rr_dues_effective", 25.00, 0.00, "bank", "700000"),
        (f"{year}-02-03", "Papeterie Centrale", "rr_supplies", "rr_supplies_stationery", 0.00, 48.60, "bank", "615000"),
        (f"{year}-02-18", "Assurances Belges", "rr_admin", "rr_admin_insurance", 0.00, 210.00, "bank", "612000"),
        (f"{year}-03-09", "Souper annuel", "rr_events", "rr_events_tickets", 640.00, 0.00, "cash", "701000"),
        (f"{year}-03-09", "Traiteur Leroy", "rr_events", "rr_events_catering", 0.00, 385.00, "bank", "600000"),
        (f"{year}-03-31", "Banque", "rr_bank", "rr_bank_monthly", 0.00, 5.50, "bank", "650000"),
    ]
    entries = [
        {
            "date": date,
            "counterparty": counterparty,
            "reason": tr(reason),
            "category": tr(category),
            "income": income,
            "expense": expense,
            "account": account,
            "pcmn_code": pcmn_code,
            "note": "",
            "supporting_doc": "",
        }
        for date, counterparty, reason, category, income, expense, account, pcmn_code in journal
    ]
    members = [
        {
            "name": name,
            "member_type": role,
            "email": email,
            "phone": "0470 12 34 56",
            "address": "Rue de la Station 15, 1000 Bruxelles",
            "admission_date": f"{year - 2}-05-12",
            "dues_amount": 25.00,
            "dues_status": status,
        }
        for name, role, email, status in (
            ("Martin Claire", "chair", "claire.martin@example.org", "paid"),
            ("Dupont Marc", "treasurer", "marc.dupont@example.org", "paid"),
            ("Leroy Sophie", "secretary", "sophie.leroy@example.org", "due"),
            ("Peeters Jan", "effective", "jan.peeters@example.org", "due"),
        )
    ]
    return meta, entries, members


def list_dialogs(window, journal: list, members: list) -> list:
    """
    Return the dialogs to capture, as ``(image name, function opening it)`` tuples.

    Args:
        window: The main window, parent of the dialogs.
        journal: Fictitious journal entries.
        members: Fictitious members.
    """
    from core.managers.i18n import I18nManager
    from ui.dialogs.detail_dialogs import show_entry_details
    from ui.dialogs.fiscal_year_wizard import new_fiscal_year_wizard
    from ui.dialogs.import_preset_dialogs import edit_import_preset
    from ui.dialogs.journal_dialogs import attach_missing_docs, edit_journal_entry
    from ui.dialogs.legal_dialogs import edit_organization_details, show_deadlines_calendar
    from ui.dialogs.messages import show_layout_preview_dialog
    from ui.dialogs.password_dialogs import ask_password
    from ui.dialogs.reasons_dialog import edit_reasons_categories_dialog
    from ui.dialogs.search_dialogs import search_journal
    from ui.managers.help import HelpManager
    from ui.managers.shortcut import ShortcutManager

    def ask_open_password():
        ask_password(
            window,
            I18nManager.tr("pw_open_title"),
            I18nManager.tr("pw_open_prompt").format(name=f"{I18nManager.tr('fw_default_filename').format(year=window.active_year)}"),
        )

    return [
        # Help, shortcuts and general dialogs
        ("help", lambda: HelpManager.show_help_dialog(window)),
        ("help_vat", lambda: HelpManager.show_help_dialog(window, "tva")),
        ("shortcuts", lambda: ShortcutManager.show_shortcuts_dialog(window)),
        ("identity", lambda: edit_organization_details(window)),
        ("deadlines", lambda: show_deadlines_calendar(window)),
        ("new_fiscal_year", lambda: new_fiscal_year_wizard(window)),
        ("password_open", ask_open_password),
        # Journal
        ("journal_entry", lambda: edit_journal_entry(window, [])),
        ("journal_search", lambda: search_journal(window, on_updated=lambda: None)),
        ("missing_documents", lambda: attach_missing_docs(window, journal, on_updated=lambda: None)),
        ("import_presets", lambda: edit_import_preset(window)),
        ("reasons_categories", lambda: edit_reasons_categories_dialog(window)),
        ("entry_details", lambda: show_entry_details(window, journal[0], sheet_type="entry")),
        # Members
        ("member_details", lambda: show_entry_details(window, members[0], sheet_type="member")),
        # Campaigns: layouts of the order forms
        ("layout_model_1", lambda: show_layout_preview_dialog(1, window)),
        ("layout_model_2", lambda: show_layout_preview_dialog(2, window)),
        ("layout_model_3", lambda: show_layout_preview_dialog(3, window)),
    ]


def run_capture(lang: str) -> int:
    """Take all the screenshots of one language."""
    from core.managers.config import ConfigManager
    from core.managers.journal_numbering import renumber_entries
    from core.managers.session import SessionManager
    from core.utils.filenames import JOURNAL_FILE, MEMBERS_FILE, META_FILE
    from core.utils.session_files import write_session_json
    from main import APP_VERSION
    from ui.managers.theme import ThemeManager
    from ui.managers.translator import TranslatorManager
    from ui.qt_compat import QApplication
    from ui.utils.assets import get_qss_font_px, load_custom_fonts
    from ui.views.main_window import MainWindow

    output_dir = IMAGES_DIR / lang
    output_dir.mkdir(parents=True, exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix="asbel_shots_"))
    failures = 0
    try:
        # Isolation: nothing is read from, or written to, the real configuration of the user
        ConfigManager.set_config_path(str(workdir / "config.json"))
        ConfigManager.save({"language": lang, "theme": "light", "font_scale": "normal", "density": "comfortable", "show_legal_reminders": False})
        session_dir = workdir / "session"
        session_dir.mkdir()
        SessionManager.set_session_dir(str(session_dir))

        app = QApplication.instance() or QApplication(sys.argv[:1])
        app.setStyle("Fusion")
        app.setApplicationName("ASB€L")
        app.setApplicationVersion(f"v{APP_VERSION}")
        TranslatorManager.apply_language(app, lang)
        load_custom_fonts(app, font_scale="normal")
        app.setStyleSheet(ThemeManager.get_theme_qss("light", font_size=get_qss_font_px("normal"), density="comfortable"))

        year = datetime.date.today().year
        meta, journal, members = build_data(year)
        renumber_entries(journal)
        write_session_json(META_FILE, meta)
        write_session_json(JOURNAL_FILE, journal)
        write_session_json(MEMBERS_FILE, members)

        window = MainWindow()
        window.active_year = year
        window.container_path = str(workdir / f"exercise_{year}.asbel")
        window.resize(*WINDOW_SIZE)
        window.show()
        window.update_fiscal_year_display()
        window.refresh_all_views()
        settle(app)

        for module_key, image_name in MODULE_IMAGES:
            try:
                window.display_module(module_key)
                settle(app)
                window.grab().save(str(output_dir / f"{image_name}.png"))
            except Exception as err:
                failures += 1
                print(f"[failed] {lang}/{image_name}: {err}", file=sys.stderr)

        window.display_module("dashboard")
        settle(app)
        for image_name, opener in list_dialogs(window, journal, members):
            try:
                if not grab_dialog(app, opener, output_dir / f"{image_name}.png"):
                    failures += 1
                    print(f"[failed] {lang}/{image_name}: no dialog was shown", file=sys.stderr)
            except Exception as err:
                failures += 1
                print(f"[failed] {lang}/{image_name}: {err}", file=sys.stderr)

        window.close()
        app.processEvents()
    finally:
        SessionManager.cleanup()
        shutil.rmtree(workdir, ignore_errors=True)

    print(f"[{lang}] screenshots written in {output_dir.relative_to(ROOT)} ({failures} failure(s))")
    return 1 if failures else 0


def main() -> int:
    """Parse the arguments and take the screenshots of one language, or of all of them."""
    parser = argparse.ArgumentParser(description="Generate the screenshots of the user manual.")
    parser.add_argument("--lang", choices=(*SUPPORTED_LANGUAGES, "all"), default="fr", help="language of the interface (default: fr)")
    args = parser.parse_args()

    if args.lang == "all":
        # One process per language: the Qt and application state starts clean each time
        status = 0
        for code in SUPPORTED_LANGUAGES:
            status |= subprocess.run([sys.executable, str(Path(__file__).resolve()), "--lang", code], check=False).returncode
        return status
    return run_capture(args.lang)


if __name__ == "__main__":
    sys.exit(main())
