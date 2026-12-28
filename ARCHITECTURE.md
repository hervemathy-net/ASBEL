# ASB€L Project Architecture

This document describes the technical organisation of ASB€L: layers, modules, fiscal year life cycle and fonts. It does not repeat the other documents:

- [`README.md`](README.md) (and its translations): presentation, installation, features, credits.
- [`CONVENTIONS.md`](CONVENTIONS.md): coding, naming and internationalisation rules, persisted data and business rules.

## Core principles

1. **Layer separation (Core vs UI)**: the `core` module has no dependency on graphical components (PySide6/PyQt6). The whole user interface lives exclusively in `ui/`.
2. **Single Responsibility Principle (SRP)**: each file has a single, clearly identified responsibility.
3. **Standalone persistence (.asbel)**: all the data of a fiscal year is stored in an `.asbel` container (compressed ZIP archive), together with a SHA-256 integrity check. No data ever leaves the computer.
4. **One object, one import path**: each object is imported from the module that defines it, without facade or re-export.
5. **Cross-cutting rules in `CONVENTIONS.md`**: monetary types (`Decimal`), emoji-free interface, internationalisation, naming and JSON are detailed there and not repeated here.
6. **An up-to-date document**: every module, manager or file format that is added, renamed or removed is reflected in the folder tree, in the "File formats" section and in the "Where to find what" table below. This document must make it possible to locate any feature without browsing the code.

---

## Folder organisation

```text
asbel/
├── main.py                    # Application entry point
├── README.md                  # User documentation and getting started guide (English)
├── README.fr.md               # Same in French
├── README.nl.md               # Same in Dutch
├── README.de.md               # Same in German
├── ARCHITECTURE.md            # Technical architecture manual
├── CONVENTIONS.md             # Code conventions, i18n and business rules
├── assets/                    # Embedded resources
│   ├── fonts/                 # TTF/OTF fonts: Andika (interface) and Hack (monospace), with their licences (OFL.txt, LICENSE.md)
│   ├── icons/                 # Control icons (checkboxes, arrows) and Lucide SVG library (licence in lucide/LICENSE)
│   ├── i18n/                  # Qt translations (.qm) FR / NL / DE / EN
│   ├── manual/                # User manual: one self-contained HTML file and one PDF file per language (generated, see "User manual")
│   └── models/                # Explanatory diagrams of the order form layouts
├── core/                      # Business engine (no Qt dependency)
│   ├── calculators/           # Belgian regulatory calculators (VAT, IPM, volunteers, depreciation), imported directly
│   │   └── regulatory.py      # VATCalculator (VAT franchise) and HeritageTaxCalculator (IPM)
│   ├── managers/              # Business managers
│   │   ├── session.py         # SessionManager: temporary working folder (owner-only access), cleanup of abandoned sessions, .bak backups, session log
│   │   ├── container.py       # AsbelContainerManager: creation, extraction and integrity check of the .asbel files
│   │   ├── config.py          # ConfigManager: user preferences (config.json), cached in memory
│   │   ├── fiscal_year.py     # FiscalYearManager: totals, carryover, freezing and unfreezing of a fiscal year
│   │   ├── i18n.py            # I18nManager and TRANSLATIONS dictionary (FR / NL / DE / EN)
│   │   ├── pcmn.py            # PCMNManager: loading of the accounts, translated labels, account suggestion
│   │   ├── pdf_report.py      # PDF reports (ReportLab) and "Page X of Y" numbering
│   │   ├── bank_parser.py     # Import of bank statements and import presets
│   │   ├── bank_statements.py # Bank statements
│   │   ├── dues_reconciliation.py # Reconciliation of the dues
│   │   ├── journal_numbering.py # Numbering of the journal
│   │   ├── budget.py          # Budget
│   │   ├── campaign.py        # Campaigns
│   │   ├── counter.py         # CounterManager: reconciliation of the closed counter session with the journal
│   │   ├── nomad.py           # NomadManager: creation and merge of the .pasbel nomad files
│   │   ├── order_form.py      # Order forms
│   │   ├── governance.py      # Governance (assemblies, resolutions)
│   │   ├── member.py          # Members
│   │   ├── fixed_assets.py    # Fixed assets and depreciation
│   │   └── legal_calendar.py  # LegalCalendarManager: legal deadlines and dashboard
│   ├── models/                # Typed data models (dataclasses, Decimal), without default text
│   │   ├── campaign.py        # Campaigns
│   │   ├── counter.py         # Counter
│   │   ├── deadline.py        # Legal deadlines
│   │   ├── fixed_asset.py     # Fixed assets
│   │   ├── governance.py      # Governance and voting rules
│   │   ├── import_preset.py   # Bank import presets
│   │   ├── journal_entry.py   # Journal entries
│   │   └── member.py          # Members
│   ├── regulatory/            # pcmn_asbel.json: class of each account of the legal PCMN
│   ├── sepa/                  # qr_generator.py: EPC-SEPA payload and QR Code in pure Python (ISO/IEC 18004)
│   └── utils/                 # Utilities shared between layers
│       ├── filenames.py       # Names of the data files of the container
│       ├── session_files.py   # JSON reading and writing (read_session_json, write_session_json, read_json_file)
│       ├── money.py           # to_money, to_decimal, quantize_money
│       ├── encryption.py      # Password-based encryption of the containers (DecryptionError)
│       ├── entry_ids.py       # next_entry_id: numbering of the journal entries
│       ├── organization.py    # Metadata of the association
│       ├── validators.py      # Validators (CBE, IBAN, structured reference, NRN)
│       ├── structured_reference.py # normalize_reference: structured reference
│       ├── supporting_docs.py # Names and renaming of the supporting documents
│       ├── pdf_fonts.py       # Fonts of the PDF reports
│       ├── formatters.py      # Data conversion and import helpers
│       └── mailto.py          # Building of mailto: links
├── ui/                        # User interface (PySide6 / PyQt6)
│   ├── qt_compat.py           # Single entry point of the Qt imports, with graceful fallback if Qt is missing
│   ├── components/            # Reusable graphical components
│   │   ├── material_table.py  # MaterialTable (with file drop)
│   │   ├── responsive_grid.py # ResponsiveGrid
│   │   ├── responsive_scroll.py # BaseResponsiveView: base class of the views, vertical scrolling without horizontal scrolling
│   │   ├── stat_card.py       # StatCard
│   │   └── status_badge.py    # StatusBadge
│   ├── dialogs/               # Entry dialogs and modal windows
│   │   ├── messages.py        # show_message, ask_confirmation
│   │   ├── fiscal_year_wizard.py # Fiscal year wizard
│   │   ├── journal_dialogs.py # Journal entries
│   │   ├── bank_statement_dialogs.py # Bank statements
│   │   ├── import_preset_dialogs.py # Bank import presets
│   │   ├── payment_dialogs.py # Payments
│   │   ├── member_dialogs.py  # Members
│   │   ├── campaign_dialogs.py # Campaigns
│   │   ├── counter_dialogs.py # Counter
│   │   ├── nomad_dialogs.py   # .pasbel nomad files
│   │   ├── governance_dialogs.py # Governance
│   │   ├── legal_dialogs.py   # Legal deadlines
│   │   ├── budget_dialogs.py  # Budget
│   │   ├── document_dialogs.py # Supporting documents and documents
│   │   ├── reasons_dialog.py  # Reasons
│   │   ├── detail_dialogs.py  # Detail windows
│   │   ├── search_dialogs.py  # Search
│   │   └── password_dialogs.py # Passwords of the encrypted containers
│   ├── managers/              # Graphical managers
│   │   ├── theme.py           # ThemeManager: colours, fonts, contrasts, palette (light, dark, high legibility)
│   │   ├── icons.py           # IconManager, get_icon, get_hd_action_icon: Lucide icons adapted to the theme
│   │   ├── factory.py         # create_button and other widget factories
│   │   ├── table.py           # TableManager: creation and filling of the tables
│   │   ├── dialog.py          # DialogManager: themed modal windows
│   │   ├── notification.py    # NotificationManager: messages, confirmations, toasts
│   │   ├── sidebar.py         # SidebarManager: collapsible sidebar
│   │   ├── translator.py      # TranslatorManager: Qt translations (assets/i18n/*.qm)
│   │   ├── form.py            # FormManager: visual validation of the forms
│   │   ├── export.py          # ExportManager: CSV, Excel, PDF, text and clipboard exports
│   │   ├── print.py           # PrintManager: preview and printing of documents
│   │   ├── filter.py          # SearchFilterManager: search and multi-criteria filters
│   │   ├── help.py            # HelpManager: contextual help, regulatory guides, shortcuts
│   │   ├── responsive.py      # ResponsiveManager: breakpoints and adaptive behaviour
│   │   └── shortcut.py        # Keyboard shortcuts
│   ├── utils/                 # Utilities that use Qt
│   │   ├── assets.py          # Paths, fonts, window icon
│   │   ├── background.py      # Background tasks
│   │   └── system.py          # Opening of files and folders with the default application
│   └── views/                 # The 10 main views and main_window.py (main window)
│       ├── main_window.py     # Main window
│       ├── dashboard_view.py  # Dashboard
│       ├── journal_view.py    # Journal
│       ├── members_dues_view.py # Members and dues
│       ├── campaigns_view.py  # Campaigns
│       ├── counter_view.py    # Counter
│       ├── governance_view.py # Governance
│       ├── documents_archive_view.py # Document archive
│       ├── regulatory_tools_view.py # Regulatory tools
│       ├── reports_view.py    # Reports
│       └── settings_view.py   # Settings
├── docs/                      # Documentation sources that do not live at the root
│   └── manual/                # User manual sources
│       ├── style.css          # Style sheet embedded in every manual (HTML and PDF)
│       ├── fonts.css          # Andika and Hack @font-face rules, embedded in the PDF manuals only
│       ├── src/               # user_manual.<lang>.md (French is the reference, the others are translated from it)
│       └── images/            # Screenshots of the manual, one folder per language (generated by tools/generate_screenshots.py)
├── tools/                     # Developer scripts (not shipped)
│   ├── build_manual.py        # Builds assets/manual/user_manual.<lang>.html and .pdf with pandoc (and weasyprint for the PDF)
│   └── generate_screenshots.py # Takes the screenshots of the manual in a given language, with fictitious data and an isolated configuration
└── tests/                     # Automated test suite
    ├── conftest.py            # Single QApplication for the session, blocking modal dialogs neutralised
    ├── unit/                  # Unit tests targeted by component
    ├── integration/           # Integration tests (containers, interface)
    └── static/                # AST syntax check and presence of the resources
```

---

## Dependencies between layers

```text
ui/views ──► ui/dialogs ──► ui/managers, ui/components, ui/utils
    │              │                  │
    └──────────────┴──────────────────┴──►  core/ (managers, calculators, models, utils)
```

- `ui/` calls `core/`; `core/` never calls `ui/`. A `core` function that opens a dialog box is an architecture error.
- The Qt imports of `ui/` go through `ui/qt_compat.py`, which chooses PySide6 or PyQt6.
- Utilities shared between layers live in `core/utils/`; those that use Qt go in `ui/utils/`.
- A long-running task runs with `run_in_background` (`ui/utils/background.py`) so that it does not block the interface.

---

## Fiscal year life cycle

1. **Opening**: `AsbelContainerManager` extracts the `.asbel` container (ZIP archive) into the temporary working folder managed by `SessionManager`.
2. **Work**: the views read and write the JSON files of the session with `read_session_json` and `write_session_json`, under the names defined in `core/utils/filenames.py`. `SessionManager` creates safety backups (`.bak`) and provides the session log.
3. **Saving**: the working folder is packed into an `.asbel` container. Its integrity (SHA-256) is checked with `AsbelContainerManager.validate_container_integrity`.
4. **Calculations and freezing**: `FiscalYearManager` computes the totals and the carryover, and freezes the fiscal year (read-only).
5. **Closing**: `SessionManager.cleanup()` cleans the temporary folder.

The list of the files of the container and their constants is given in `CONVENTIONS.md` (chapter 6). The user preferences (language, theme...) stay outside the container, in `config.json`, through `ConfigManager`.

---

## File formats

| Extension | Role | Content |
| :--- | :--- | :--- |
| `.asbel` | Complete container of a fiscal year | All the data files listed in `CONVENTIONS.md` (chapter 6): journal, members, deadlines, governance, budget, campaigns, counter, documents... |
| `.pasbel` | Nomad file, "light" version of the `.asbel` | Only the data needed by the campaigns and the counter. It carries this data outside the full fiscal year, without embedding the rest (journal, members, governance...). |

The `.pasbel` files are handled by `NomadManager` (`core/managers/nomad.py`) and by `ui/dialogs/nomad_dialogs.py` (tests: `tests/unit/test_nomad.py`). The extension is the `NOMAD_EXTENSION` constant of `core/utils/filenames.py`.

- `NomadManager.create_package(target_path)` creates the `.pasbel` file. To do so, it reserves a block of 1000 structured references (`NOMAD_VCS_BLOCK`).
- `NomadManager.merge_package(package_path)` merges a `.pasbel` into the active session and returns counters.
- `NomadManager.is_partial()` tells whether the session is a partial container.
- The data concerned is that of the `CAMPAIGNS_FILE`, `COUNTER_TICKETS_FILE` and `COUNTER_SESSION_FILE` constants of `core/utils/filenames.py`. The former `campaign_export.json` and `counter_export.json` files no longer exist.

Content of a `.pasbel` (ZIP archive produced by `AsbelContainerManager.pack_asbel`, like an `.asbel`):

| File | Content |
| :--- | :--- |
| `meta.json` | Identity of the association (`org_name`, `cbe_number`, `iban`, `year`), format version (`format_version`), `partial` flag set to `true`, block of structured references reserved for the device (`vcs_counter` and `vcs_limit`) and ticket prefix (`ticket_prefix`, of the form `N1`, `N2`...). |
| `campaigns.json` | Only the orders of the main fiscal year that are not closed. |
| `counter_tickets.json` | Empty at creation: the tickets are entered on the nomad device. |
| `counter_session.json` | Counter session of the main fiscal year, if any. |

Operating rules:

- **No encryption, but a version**: `create_package` does not call `pack_asbel` with a password. However `pack_asbel` writes `format_version` (the `FORMAT_VERSION` constant of `core/managers/container.py`) in the `meta.json` of every container, `.pasbel` included. `unpack_asbel`, also used by `merge_package`, refuses a file whose version is missing or different (key `cn_unknown_version`).
- **Reservation**: each creation reserves `NOMAD_VCS_BLOCK` (1000) structured references in the main fiscal year with `reserve_references`, and increments `nomad_count` in its `meta.json`. The references generated on the nomad device therefore cannot conflict with those of the main fiscal year.
- **Merge**: `merge_package` refuses a file that is not a nomad file (key `nm_not_nomad`) or whose year differs from the active fiscal year (key `nm_wrong_year`). The orders are merged field by field with `CampaignManager.merge_orders`. The tickets are added if their `ticket_id` is unknown. The counter session of the file is adopted only if it is open (`status` equal to `open`) and if the fiscal year does not have an open session itself.
- **Direct opening**: "Open" also accepts `.pasbel` files (key `mw_open_filter`). The main window then shows the `mw_status_partial` status and reports that the other modules are unavailable (key `mw_partial_module`).

---

## Where to find what

| Need | Location |
| :--- | :--- |
| Add or edit a displayed text | `TRANSLATIONS` in `core/managers/i18n.py` (4 languages), read with `I18nManager.tr()` |
| Label of a PCMN account | `pcmn_<code>` key of `TRANSLATIONS`, read by `PCMNManager.get_account_name()` |
| Name of a data file | `core/utils/filenames.py` |
| Read or write a JSON of the session | `core/utils/session_files.py` (`read_session_json`, `write_session_json`, `read_json_file`) |
| Convert or round an amount | `core/utils/money.py` (`to_money`, `to_decimal`, `quantize_money`) |
| User preferences (language, theme, font scale) | `core/managers/config.py` (`ConfigManager`, `config.json` file) |
| Working folder, `.bak` backups, session log | `core/managers/session.py` (`SessionManager`) |
| Open, save, check an `.asbel` | `core/managers/container.py` (`AsbelContainerManager`) |
| Encrypt or decrypt a container | `core/utils/encryption.py` |
| Totals, carryover, freezing of a fiscal year | `core/managers/fiscal_year.py` (`FiscalYearManager`) |
| Legal deadlines and dashboard | `core/managers/legal_calendar.py` (`LegalCalendarManager`) |
| VAT, IPM, volunteers, depreciation calculations | `core/calculators/` |
| Fixed assets | `core/models/fixed_asset.py`, `core/managers/fixed_assets.py` |
| Voting rules and governance | `core/models/governance.py` |
| Import of bank statements | `core/managers/bank_parser.py` |
| SEPA payment QR Code | `core/sepa/qr_generator.py` |
| PDF reports | `core/managers/pdf_report.py`, fonts in `core/utils/pdf_fonts.py` |
| Supporting documents (names, renaming) | `core/utils/supporting_docs.py` |
| Validation (CBE, IBAN, structured reference, NRN) | `core/utils/validators.py` |
| Number of a new entry | `core/utils/entry_ids.py` |
| Numbering of the journal | `core/managers/journal_numbering.py` |
| Bank statements (reconciliation) | `core/managers/bank_statements.py`, `ui/dialogs/bank_statement_dialogs.py` |
| Reconciliation of the dues | `core/managers/dues_reconciliation.py`, `ui/views/members_dues_view.py` |
| Members | `core/models/member.py`, `core/managers/member.py`, `ui/dialogs/member_dialogs.py` |
| Campaigns | `core/models/campaign.py`, `core/managers/campaign.py`, `ui/views/campaigns_view.py`, `ui/dialogs/campaign_dialogs.py` |
| Counter (sale, closing, reconciliation). Closing is refused in a `.pasbel` | `core/models/counter.py`, `core/managers/counter.py`, `ui/views/counter_view.py`, `ui/dialogs/counter_dialogs.py` |
| `.pasbel` nomad files | `core/managers/nomad.py`, `ui/dialogs/nomad_dialogs.py` |
| Order forms | `core/managers/order_form.py` |
| Budget | `core/managers/budget.py`, `ui/dialogs/budget_dialogs.py` |
| Assemblies, resolutions, notices | `core/managers/governance.py`, `ui/views/governance_view.py`, `ui/dialogs/governance_dialogs.py` |
| mailto links | `core/utils/mailto.py` |
| Help, keyboard shortcuts | `ui/managers/help.py`, `ui/managers/shortcut.py` |
| Import Qt | `ui/qt_compat.py` |
| Colours, fonts, contrasts, themes | `ui/managers/theme.py` (`ThemeManager`) |
| Icons | `ui/managers/icons.py` (`get_icon`, `get_hd_action_icon`) |
| Create a button | `ui/managers/factory.py` (`create_button`) |
| Create or fill a table | `ui/managers/table.py` (`TableManager`), component in `ui/components/material_table.py` |
| Statistic card | `ui/components/stat_card.py` |
| Themed modal dialog | `ui/managers/dialog.py` (`DialogManager`) |
| Message, confirmation, toast | `ui/managers/notification.py` (`NotificationManager`) |
| Visual validation of a form | `ui/managers/form.py` (`FormManager`) |
| Sidebar and navigation | `ui/managers/sidebar.py` (`SidebarManager`), `ui/views/main_window.py` |
| Resource paths, font loading | `ui/utils/assets.py` |
| Long-running task without blocking the interface | `ui/utils/background.py` (`run_in_background`) |
| User manual (text) | `docs/manual/src/user_manual.<lang>.md` |
| Build the HTML user manuals | `tools/build_manual.py` (output in `assets/manual/`) |
| Screenshots of the user manual | `tools/generate_screenshots.py` (output in `docs/manual/images/<lang>/`) |
| Open the user manual from the application | `ui/managers/help.py` (`HelpManager.get_manual_path`, `HelpManager.open_user_manual`), button of the help dialog |
| Run the tests | "Automated tests" section of the README; files in `tests/` |

---

## Internationalisation

Every displayed text goes through `I18nManager.tr()`, which reads the `TRANSLATIONS` dictionary (`core/managers/i18n.py`). `TranslatorManager` also installs the Qt translations (`assets/i18n/*.qm`) for the standard Qt dialog boxes. The detailed rules are in `CONVENTIONS.md` (chapter 4).

---

## Tests

The tests are split into `tests/unit`, `tests/integration` and `tests/static`. The command to run them is given in the "Automated tests" section of the README.

---

## User manual

The user manual is written for the end users of an association, in the four languages of the interface. It is documentation for users, not for developers: the technical documentation is this file and `CONVENTIONS.md`.

- **Sources**: `docs/manual/src/user_manual.<lang>.md` (Markdown with a Pandoc YAML header) and `docs/manual/style.css`. French is the reference; the other languages are translated from it with the same chapters in the same order.
- **Build**: `uv run python tools/build_manual.py` (requires pandoc) writes `assets/manual/user_manual.<lang>.html`. Each file is self-contained (style sheet and images embedded) and shows the application version read from `main.py`. When `weasyprint` is installed, the same command also writes `assets/manual/user_manual.<lang>.pdf` from the same source and style sheet; without it, the PDF files are skipped.
- **Shipping**: the generated HTML and PDF files are committed, because the application ships them and the users do not have pandoc. They are never edited by hand. The PDF files are meant for printing and distribution; the application itself opens the HTML file.
- **Opening**: the "User manual" button of the help dialog (`help_user_manual` key) opens the manual of the language of the interface in the default web browser, through `open_with_system`. When that language has no manual, the English one is used, then the French one.
- **Fonts**: `docs/manual/fonts.css` declares Andika and Hack with `@font-face` rules pointing to `assets/fonts/`. It is embedded in the PDF manuals only, which therefore use the same fonts as the application whatever is installed on the machine that builds them. The HTML manuals stay light: they use Andika when it is installed, otherwise the font of the system.
- **Image size**: the HTML and the PDF manuals both use reduced copies of the screenshots (256 colours, made by `tools/build_manual.py` in a temporary folder with Pillow), and the files of `docs/manual/images/` are never modified by the build. When the installed WeasyPrint supports it, the script also asks it to optimise the size of the PDF files.
- **Cover and layout**: the logo of the application (found with `get_icon_path`) is copied in a temporary folder and placed above the title by a generated style sheet. On a wide screen, the HTML manuals show the table of contents as a fixed sidebar on the left (rules in `docs/manual/style.css`); the PDF files keep it above the text.
- **Screenshots**: `uv run python tools/generate_screenshots.py --lang <fr|nl|de|en|all>` writes `docs/manual/images/<lang>/*.png` (the ten modules and a few dialogs). The script starts the real `MainWindow` with fictitious data. `config.json` and the session directory are redirected to a temporary folder, so the configuration of the user is never read nor written. The images are committed, and the manuals refer to them as `images/<lang>/<name>.png`.
- **Consistency test**: `tests/unit/test_user_manual.py` checks that the four sources have the same chapters, images and table rows, that the images exist, that an HTML file is built for each language, and that the labels quoted in bold are the exact ones of `TRANSLATIONS`.
- **Rules**: see `CONVENTIONS.md` (chapter 10).

---

## Review guide

| Profile | Where to look |
| :--- | :--- |
| Developers | `core/managers/`, `ui/`, `tests/`, with the rules of `CONVENTIONS.md`. |
| Accountants | `core/calculators/`, `core/managers/pcmn.py`, `core/regulatory/pcmn_asbel.json` and the `pcmn_<code>` keys of `TRANSLATIONS`, `core/managers/fiscal_year.py`, PDF reports (`core/managers/pdf_report.py`). |
| Native speakers | `TRANSLATIONS` in `core/managers/i18n.py` (each key carries `fr`, `nl`, `de` and `en`), the translated READMEs and the user manuals. |

---

## Fonts

Two fonts are embedded in `assets/fonts/`:

| Role | Family | Usage |
| :--- | :--- | :--- |
| `main` | **Andika** | Font of the whole interface |
| `monospace` | **Hack** | Monospace text: SHA-256 fingerprints, raw content of the documents (.txt, .json, .csv) |

The licences are detailed in the "Credits" section of the README. The licence files (`assets/fonts/OFL.txt`, `assets/fonts/LICENSE.md`, `assets/icons/lucide/LICENSE`) must remain next to the resources, because the licences require them to be redistributed with them.

No emoji font is used. If such a file remains in `assets/fonts/`, it must be deleted.

### Initialisation order (see `main.py`)

1. `load_custom_fonts(app, font_scale)` (`ui/utils/assets.py`) registers the files with Qt through `QFontDatabase`. It then resolves the **real name** of each family, because the one declared in the file may differ from the expected name. Finally it prints a diagnostic in the terminal, with `[ASBEL fonts]` lines.
2. `ThemeManager.get_theme_qss(...)` generates the style sheet with `font-family: "<resolved family>"`. A single family name between quotes is required: a list such as `'Andika', sans-serif` is read by Qt as a non-existent name. This method also calls `reapply_app_font()` to reassert the family on `QApplication`.
3. `app.setStyleSheet(...)` applies the style sheet.

The fonts must always be loaded **before** the style sheet is generated.

### Using the monospace font

In a widget, simply give it one of the following object names. The matching QSS rule applies Hack:

- `QLabel#monoLabel`
- `QLineEdit#monoField`
- `QTextEdit#monoText` and `QPlainTextEdit#monoText`

In HTML displayed by a `QLabel`, use `ThemeManager.get_mono_font_family()`.

### Troubleshooting

- A line `[ASBEL fonts] main: Andika (OK, Qt really uses this family)` means that the loading is correct.
- The `diagnose_widget_font(widget, label)` diagnostic prints the requested family and the family actually used by Qt for a displayed widget.
- If the interface still keeps another font, look for a `setStyleSheet(...)` or a `setFont(...)` called later on the main window or on widgets (settings view, theme or font scale change).
