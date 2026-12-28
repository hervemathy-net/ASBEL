# CONVENTIONS.md — ASB€L Architecture, Style and Business Rules Guidelines

## 1. Vision and Founding Principles
- **Software name**: ASB€L (Accounting and simplified management for Belgian nano-NPOs).
- **Author and designer**: Hervé Mathy.
- **Licence**: GNU General Public License v3.0 (GPLv3).
- **Philosophy**: 100% local, offline application, guaranteeing the absolute confidentiality of the association's data without any external server.

---

## 2. Layer Architecture
The application enforces a strict separation of responsibilities:

```
/workspace/
├── core/                  # Pure Python business engine (NO Qt GUI dependency)
│   ├── calculators/       # Regulatory calculations (VAT, IPM, depreciation)
│   ├── managers/          # Business managers (Session, Container, PCMN, PDF, Nomad...)
│   ├── models/            # Typed data models (Decimal, dataclasses)
│   ├── regulatory/        # Legal PCMN nomenclature in JSON (Royal Decree / CSA)
│   └── utils/             # Validators, data file names, amounts (money), JSON reading and writing (session_files)
├── ui/                    # Graphical interface (PySide6 / PyQt6)
│   ├── components/        # Material tables, responsive grids, KPI card
│   ├── dialogs/           # Entry sub-dialogs and modal windows
│   ├── managers/          # Graphical managers (Theme, Icons, Forms...)
│   └── views/             # 10 main views (Journal, Members, AG...)
├── assets/                # Embedded resources (TTF fonts, Lucide SVG icons, i18n .qm, HTML user manuals)
├── docs/manual/           # Sources of the user manual (one Markdown file per language, style sheet)
└── tools/                 # Developer scripts (user manual build and screenshots)
```

---

## 3. Python Code Conventions
1. **Monetary types**: every financial calculation, balance, income or expense MUST use the `decimal.Decimal` type quantized to 2 decimals (`ROUND_HALF_UP`). No direct floating-point calculation. To convert a value (number, text or `None`) into an amount, use `to_money` (`core/utils/money.py`): never write a local copy. For an exact conversion without rounding (rates, ceilings), use `to_decimal`, and `quantize_money` to round a `Decimal`: both are in the same module.
2. **Properties and setters**: every `@property` on a data model MUST come with its `@<property_name>.setter`, safe against conversion errors.
3. **Ban on the `&` character**: NEVER use the `&` character in GUI labels (replaced by "et" in FR, "en" in NL, "und" in DE, "and" in EN) to avoid Qt mnemonic bugs.
4. **No text emojis**: no raw text emoji (e.g. `➕`, `💾`, `✏️`) may appear in buttons or dialogs. Use exclusively the Lucide SVG HD vector library through `get_hd_action_icon()`.
5. **Qt compatibility handling**: Qt imports must go through `ui/qt_compat.py` with graceful fallback if PySide6/PyQt6 is missing.
6. **JSON reading and writing**: the session files go through `read_session_json` and `write_session_json`, and a file at any path through `read_json_file(path, default)` (all in `core/utils/session_files.py`). File names come from `core/utils/filenames.py`. No local `_read_json` function.
7. **Tables with cell widgets**: a table whose cells contain widgets (`setCellWidget`: buttons, input fields) never sets a hard-coded row height. It calls `resizeRowsToContents()` after filling the cells, so that the height follows the theme and the font scale, with `verticalHeader().setMinimumSectionSize()` as a floor.

---

## 4. Internationalisation (I18n) Rule
- All the strings of the interface must use the `I18nManager.tr("key")` manager.
- The official acronym of the association must adapt automatically to the language:
  - **FR** : ASBL (*Association sans but lucratif*)
  - **NL** : VZW (*Vereniging zonder winstoogmerk*)
  - **DE** : WBO (*Vereinigung ohne Gewinnzweck*)
  - **EN** : NPO (*Non-profit Organization*)
- No text displayed to the user is hard-coded in `ui/`: titles, labels, tooltips, messages, file filters and action texts all go through `I18nManager.tr()`. There is no French fallback (`tr("key") or "text"`).
- Each key is declared in `TRANSLATIONS` (`core/managers/i18n.py`) with its 4 languages (`fr`, `nl`, `de`, `en`) and the same replacement markers (`{year}`, `{error}`...) in each. `tests/unit/test_i18n.py` checks it.
- **Button length**: a button label is 20 characters at most in each of the 4 languages (NL and DE are the longest), so as not to hinder the responsive display. The detail goes in the tooltip (`tooltip` of `create_button`). Titles, messages and table headers are not concerned. The check of `tests/unit/test_factory.py` only sees the keys passed directly to `create_button`, not those passed through a variable.
- **Default texts**: a default value that is text (association name, participant, item, category, fiscal year description, proposed file name, resolution title) is written in the active language at creation time, with `I18nManager.tr()`, then stored as is. The classes of `core/models` carry no default text. The content of all the PDFs (journal, annexes, budget, minutes, order forms) and of the generated documents (closing report, cash sheet) also follows the active language, as do the messages of `GovernanceManager`. The `PJ_` prefix of the supporting document names stays identical in the 4 languages.
- **Stored codes**: a stored value that describes a state (status of an order, a campaign, a ticket...) is a language-independent code, translated only for display.
- **Detection keywords**: `check_publication_requirements` looks for keywords in the 4 languages in the text entered for the resolutions. Adding a language implies adding its keywords.
- **Log**: log messages are written in English and are not translated.
- **PCMN labels**: `core/regulatory/pcmn_asbel.json` carries no label. Each account has a `pcmn_<code>` key in `TRANSLATIONS` (4 languages), read by `PCMNManager.get_account_name()`.
- **Exceptions**: the texts entered by the user (document categories, reasons, custom deadlines) are stored as entered.

---

## 5. Naming Rules
1. **Identifiers**: English, in `snake_case`. Classes are in `PascalCase` and constants in `UPPER_CASE`.
2. **Length**: 1 to 3 words, 25 characters at most for a function or a method.
3. **No redundancy with the context**: `_vat_dialog` rather than `_vat_calculator_dialog`.
4. **Form**: a function is named verb + complement (`load_members`). A boolean starts with `is_` or `has_`.
5. **No obscure abbreviation** nor internal jargon, and no one-letter name. Only standard acronyms are kept (VAT, IBAN, PCMN, UBO, CBE, VCS). The notations of a standardised algorithm (QR Code) are tolerated.
6. **A single English word per concept** throughout the code, according to the glossary of chapter 7.
7. **A single name per function and a single key per piece of information**: no second name as an alias, no duplicated dictionary key.
8. **Files and folders**:
   - Modules in `snake_case`, named after their content.
   - Managers and models: `<domain>.py`. Dialogs: `<domain>_dialogs.py`. Views: `<domain>_view.py`. Tests: `test_<tested module>.py`.
   - No vague name (`helpers`, `final`, `new`) and no ambiguous folder.
   - A file is renamed with `git mv`, then all the imports are updated.
9. **Docstrings and comments** in English: a one-line summary, then `Args` and `Returns` when useful.

---

## 6. Persisted Data
- JSON keys and data file names in English, centralised in `core/utils/filenames.py`. No data file name is hard-coded elsewhere.
- No compatibility alias and no fallback reading: the old `.asbel` containers are no longer supported.
- The dictionary keys follow the attributes of the `core/models` models (`name`, `amount`, `status`, `structured_reference`...).
- In `deadlines.json`, `due_date` is written `MM-DD` and `status` is `todo`, `todo_priority` or `done` (constants of `core/models/deadline.py`). `title` and `recipient` hold a code of the standard deadlines (`ld_title_*` and `ld_recipient_*` keys of `TRANSLATIONS`), otherwise the entered text.
- In `import_presets.json`, the key of a preset is a code (`beobank`, `belfius`, `bnp_paribas_fortis`, `kbc_cbc`, `ing_belgium`, `argenta`, `custom`) and `date_format` is `dmy_slash`, `ymd_dash` or `dmy_dash` (constants of `core/managers/bank_parser.py`). The displayed label comes from the `ip_preset_<code>` key of `TRANSLATIONS`.

| Constant | Container file |
|---|---|
| `META_FILE` | `meta.json` |
| `JOURNAL_FILE` | `journal.json` |
| `MEMBERS_FILE` | `members.json` |
| `DEADLINES_FILE` | `deadlines.json` |
| `CAMPAIGNS_FILE` | `campaigns.json` |
| `COUNTER_TICKETS_FILE` | `counter_tickets.json` (list of the tickets) |
| `COUNTER_SESSION_FILE` | `counter_session.json` (configuration and state of the session) |
| `GOVERNANCE_FILE` | `governance.json` |
| `CONVOCATIONS_FILE` | `convocations.json` (notices sent to the members) |
| `VOTING_RULES_FILE` | `voting_rules.json` (majority and quorum per kind of point) |
| `IMPORT_PRESETS_FILE` | `import_presets.json` |
| `REASONS_CATEGORIES_FILE` | `reasons.json` |
| `DOCUMENTS_META_FILE` | `documents_meta.json` |
| `DOCUMENTS_DIR` | `documents/` |
| `SESSION_LOG_FILE` | `asbel_session.log` |
| `BUDGET_FILE` | `budget.json` |
| `FIXED_ASSETS_FILE` | `fixed_assets.json` (register of the fixed assets) |

- In `convocations.json` and `governance.json`, `kind` is `ago`, `age`, `ca` or `bureau`, and the type of a point is a `POINT_*` code of `core/models/governance.py` (label: `gov_point_<code>` key). In `voting_rules.json`, the key of a rule is this point code and `majority` is `unanimity`, `simple`, `two_thirds` or `four_fifths`.

Nomad file: `NOMAD_EXTENSION` (`.pasbel`) designates a partial container (campaigns and counter) carried to another device, created and merged by `NomadManager` (`core/managers/nomad.py`). There are no longer any `campaign_export.json` or `counter_export.json` files. The `meta.json` of a `.pasbel` additionally carries `partial`, `vcs_counter`, `vcs_limit` and `ticket_prefix`, and that of the main fiscal year carries `nomad_count` (number of nomad files created). The detail of the content is in `ARCHITECTURE.md`.

Files outside the container: `config.json` (user preferences, `ConfigManager`) and `core/regulatory/pcmn_asbel.json` (embedded resource, which only contains `account_class` per account).

---

## 7. Glossary (one concept, one word)

| French | English |
|---|---|
| exercice comptable | `fiscal_year` |
| écriture comptable | `journal_entry` |
| livre-journal | `journal` |
| recette / dépense | `income` / `expense` |
| tiers | `counterparty` |
| motif | `reason` |
| catégorie | `category` |
| pièce justificative | `supporting_doc` |
| solde | `balance` |
| banque / caisse | `bank` / `cash` |
| report à nouveau | `carryover` |
| geler / gelé | `freeze` / `frozen` |
| membre | `member` |
| cotisation | `dues` |
| échéance légale | `deadline` |
| comptoir | `counter` |
| campagne | `campaign` |
| bon de commande | `order_form` |
| gouvernance | `governance` |
| assemblée générale | `general_assembly` |
| résolution | `resolution` |
| immobilisation | `fixed_asset` |
| amortissement | `depreciation` |
| modèle d'importation bancaire | `import_preset` |
| communication structurée (VCS) | `structured_reference` |
| conteneur `.asbel` | `container` |
| fichier nomade `.pasbel` | `nomad` |
| tableau | `table` |
| vue / dialogue | `view` / `dialog` |
| année de l'exercice | `year` |
| numéro d'entreprise (BCE) | `cbe_number` |
| bénéficiaire / nom de l'association | `beneficiary_name` / `org_name` |

The word "model" designates only the data classes of `core/models`. A bank import model is a `preset`.

---

## 8. Layer and Import Rules
- `core/` never depends on `ui/` nor on Qt. A `core` function that calls the interface is an architecture error.
- **One object, one import path**: no facade nor re-export that duplicates another path. Each object is imported from the module that defines it.
- The `core` managers are in `core/managers/`, the regulatory calculators in `core/calculators/` (each calculator is imported directly), the graphical managers in `ui/managers/`.
- The utilities shared between layers (`filenames`, `money`, `session_files`, `organization`, `structured_reference`, `validators`, `formatters`) are in `core/utils/`. A utility that uses Qt goes in `ui/utils/`.
- On the interface side, `get_base_dir` is found only in `ui/utils/assets.py`, and the icons (`get_icon`, `get_hd_action_icon`, `get_lucide_icon`) only in `ui/managers/icons.py`. None of these functions is defined in both modules.

## 9. Workflow
* **Aider context management:** at the end of each reply that marks the end of a step, explicitly suggest the exact commands to copy and paste if necessary:
  - `/drop <files>` to remove the files that have become useless.
  - `/add <files>` to load the files of the next step.
  - `/clear` when it is preferable to reset the conversation history.

---

## 10. User Manual
- **Sources**: `docs/manual/src/user_manual.<lang>.md` for `fr`, `nl`, `de` and `en`. French is the reference: the other three are translations with the same chapters in the same order.
- **Audience**: the end users of an association, with no knowledge of the code. No technical jargon, no module or class names, and no file names other than `.asbel` and `.pasbel`.
- **Exact labels**: every button, menu entry or window quoted in the manual is written in **bold**, exactly as `I18nManager.tr()` returns it in that language. Copy it from `TRANSLATIONS`, never retype it from memory.
- **No hard-coded version or date**: the build script adds the version under the title.
- **Generated HTML and PDF**: `assets/manual/user_manual.<lang>.html` and `assets/manual/user_manual.<lang>.pdf` are produced with `uv run python tools/build_manual.py` (requires pandoc, and weasyprint for the PDF), committed, and never edited by hand. Both come from the same source and the same style sheet.
- **Opened from the help dialog**: the manual is reached through `HelpManager.open_user_manual` only. No other code builds the path of a manual file.
- **Screenshots**: images are produced by `tools/generate_screenshots.py` with fictitious data, never by hand and never from a real fiscal year. The script must not read or write the real user configuration. In the sources, an image is written `![caption](images/<lang>/<name>.png)` with the same names and the same number of images in the four languages.
- **Kept up to date**: any user-visible change (button, view, dialog, workflow or label) updates the four sources, regenerates the screenshots and the HTML and PDF files in the same commit, like `ARCHITECTURE.md`.

---

## 11. Executables and Publication
- **Build**: `asbel.spec` (PyInstaller, one-folder). Locally: `uv run --with pyinstaller pyinstaller asbel.spec --noconfirm`. macOS also produces `dist/ASBEL.app`.
- **Run-time resources**: every folder read at run time (`assets/`, `core/regulatory/`) is declared in `datas` of `asbel.spec`, and resolved with `get_base_dir()`. A new resource folder is added there.
- **Release**: `.github/workflows/release.yml` tests, builds Linux, Windows and macOS, then a Flatpak (`flatpak/`, built from the Linux build). A `v*` tag publishes them in a GitHub Release. The tag must match `APP_VERSION` of `main.py`. Without a tag, `gh workflow run release.yml` is a dry run that publishes nothing.
- **Flatpak**: identifier `io.github.hervemathy_net.ASBEL`. The application reads `FLATPAK_ID` (desktop file name, no launcher written in the sandbox).
