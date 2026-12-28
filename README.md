**English** | [Français](README.fr.md) | [Nederlands](README.nl.md) | [Deutsch](README.de.md)

# ASB€L — Simplified Accounting and Management for Belgian Nano-NPOs

**Free desktop software, 100% local, offline, and designed around the Belgian Code of Companies and Associations (CCA).**

In Belgium the legal form is called ASBL in French, VZW in Dutch and WBO in German. This document uses the English term "NPO" (non-profit organization).

---

## Overview and philosophy

**ASB€L** is an integrated management suite built to cover the legal, accounting and administrative duties of small and nano Belgian non-profit organizations.

### Why ASB€L?

Small associations (schools, sports clubs, neighbourhood committees, cultural circles) often lack simple, free tools adapted to Belgian regulations. ASB€L is an ethical, sovereign alternative:

* **100% local and confidential:** no external web server is involved. Financial data, the members register and supporting documents stay under the exclusive control of the directors.
* **Self-contained fiscal year container (`.asbel`):** a whole annual fiscal year (accounts, contact details, members register, minutes and attached files) is packed into a single file, with integrity checks. External backups are encrypted with a password (AES-256).
* **Built around Belgian rules:**
  * Simplified income / expense accounting, with the Annex 8 PDF (A4 landscape).
  * Statement of assets at closing, with the Annex 7 PDF (A4 portrait).
  * Payment slips with an EPC-SEPA QR code, following the European banking standards.
  * Follow-up of the legal thresholds: VAT exemption Art. 56bis (EUR 25,000), heritage tax (IPM) exemption (EUR 50,000), volunteer allowance ceilings (EUR 41.48 per day).
* **Four interface languages:** French, Dutch, German and English, switchable from the settings. The acronym of the association follows the language (ASBL, VZW, WBO, NPO).

---

## Origin of the project and transparency

> **Author's note:**
> This software was designed, from the functional and business point of view, by a Belgian primary school teacher who is a director of his school's non-profit organization.
> The whole architecture and the Python / Qt code are developed iteratively in collaboration with artificial intelligence.
>
> Every module and every calculator is covered by automated tests and carefully checked.

---

## Modules and key features

The application has ten main views, reachable from the sidebar.

| View | Description |
| :--- | :--- |
| **Dashboard** | Cash balances (bank and cash), latest journal entries and reminder of the next legal formalities. |
| **Journal** | Chronological entry of income and expenses, multi-criteria search, attachment of supporting documents, bank statement import (CSV) with reusable import presets, reasons and categories, net result of the fiscal year. |
| **Campaigns** | Order forms with structured references (VCS), payment matching against the bank statement, campaign closing, and export for use on the go. |
| **Counter** | Event cash desk: tickets, cash float, session opening and closing, cash sheet and export. |
| **Members and dues** | Register of members, yearly dues, dues call with an EPC-SEPA QR code, official register as PDF, CSV export of contacts. |
| **Governance** | General assembly acts, quorum check, publication requirements, minutes as PDF. |
| **Documents** | Filing of supporting documents by category, external backup encrypted with a password (AES-256). |
| **Regulatory tools** | Belgian calculators: VAT exemption threshold, heritage tax (IPM), volunteer allowances and depreciation of fixed assets. |
| **Reports** | PDF reports: Annex 8 (annual accounts), Annex 7 (assets), complete journal and forecast budget, with an indicator showing whether each report is up to date. |
| **Settings** | Language, theme (light, dark, high readability), font size and other preferences. |

Across the application you will also find:

* a **legal calendar** of Belgian formalities and deadlines (general assembly, registry, VAT, IPM, UBO);
* the **PCMN** chart of accounts (Belgian standard accounting plan), with automatic account suggestion;
* a **forecast budget** with its PDF;
* **freezing** of a fiscal year, which makes it read-only;
* automatic **safety backups** (`.bak`) of the working files;
* keyboard shortcuts (summary with `F1` or `Ctrl+H`).

### Fiscal year creation and carry-over wizard

When you start a new year, the guided wizard lets you:

1. Compute and carry over the opening cash balance (carryover) at 01/01 without polluting the history of the journal.
2. Enter an opening bank and cash balance directly for a blank fiscal year.
3. Choose, case by case, which attached documents and categories to copy from the previous fiscal year.

---

## User manual

A complete user manual is available in the four languages of the interface, as a self-contained HTML file and as a PDF file:

| Language | HTML | PDF |
| :--- | :--- | :--- |
| English | [`user_manual.en.html`](assets/manual/user_manual.en.html) | [`user_manual.en.pdf`](assets/manual/user_manual.en.pdf) |
| Français | [`user_manual.fr.html`](assets/manual/user_manual.fr.html) | [`user_manual.fr.pdf`](assets/manual/user_manual.fr.pdf) |
| Nederlands | [`user_manual.nl.html`](assets/manual/user_manual.nl.html) | [`user_manual.nl.pdf`](assets/manual/user_manual.nl.pdf) |
| Deutsch | [`user_manual.de.html`](assets/manual/user_manual.de.html) | [`user_manual.de.pdf`](assets/manual/user_manual.de.pdf) |

From the application, open the help (`F1`), then click **User manual**: the manual of the interface language opens in your web browser. The sources are in `docs/manual/src` and the files are generated with `uv run python tools/build_manual.py` (see [`ARCHITECTURE.md`](ARCHITECTURE.md)).

---

## Installation and launch

### Requirements

* **Python 3.10 or newer** (development is done with Python 3.15).
* [uv](https://docs.astral.sh/uv/), which creates the virtual environment and installs the dependencies (PySide6, ReportLab, pandas...).

### From the sources

Clone the repository, then, from its root folder:

```bash
uv sync
uv run python main.py
```

### Ready-to-run executables

Executables built automatically by GitHub (GitHub Actions) need no Python installation. Download the archive of your system from the **Releases** page of the GitHub repository, extract it, then run `ASBEL` (`ASBEL.exe` on Windows):

| System | Archive |
| :--- | :--- |
| Windows | `ASBEL-<version>-windows.zip` |
| macOS | `ASBEL-<version>-macos.tar.gz` |
| Linux | `ASBEL-<version>-linux.tar.gz` |

On Linux, the executable needs a distribution with glibc 2.35 or newer (Ubuntu 22.04, Debian 12, Fedora 36 or newer, for example) and the XCB cursor library (`libxcb-cursor0` on Debian and Ubuntu, `xcb-util-cursor` on Fedora). The macOS build is made for Intel processors and also runs on Apple Silicon through Rosetta 2.

On Linux you can also install the Flatpak bundle of the same Release, with `flatpak install --user ASBEL-<version>-linux.flatpak`, then run it with `flatpak run io.github.hervemathy_net.ASBEL`. It works on any distribution with Flatpak and needs no extra library.

The macOS archive contains the application `ASBEL.app`. The executables are not signed. Windows (SmartScreen) and macOS (Gatekeeper) may therefore show a warning at the first launch: on Windows choose "More info", then "Run anyway"; on macOS run `xattr -dr com.apple.quarantine ASBEL.app` in the extracted folder.

---

## Automated tests

The tests (unit, integration and static checks) run offline. The `offscreen` platform lets the Qt tests run without a display:

```bash
QT_QPA_PLATFORM=offscreen uv run pytest
```

---

## Technical architecture

The business layer (`core/`) is strictly separated from the user interface (`ui/`): `core/` never depends on Qt. Monetary amounts always use `decimal.Decimal` rounded to 2 decimals (`ROUND_HALF_UP`).

* [`ARCHITECTURE.md`](ARCHITECTURE.md): folder layout, role of each module, fiscal year life cycle, fonts.
* [`CONVENTIONS.md`](CONVENTIONS.md): coding, internationalization and business rules.

Both documents are written in French.

### Content of a `.asbel` container

| File | Content |
| :--- | :--- |
| `meta.json` | Association details and fiscal year information. |
| `journal.json` | Journal entries. |
| `members.json` | Members and dues. |
| `deadlines.json` | Legal deadlines. |
| `campaigns.json` | Campaigns and orders. |
| `counter_tickets.json`, `counter_session.json` | Counter tickets and session. |
| `governance.json` | General assembly acts. |
| `budget.json` | Forecast budget. |
| `fixed_assets.json` | Register of fixed assets. |
| `import_presets.json` | Bank import presets. |
| `reasons.json` | Reasons and categories. |
| `documents_meta.json`, `documents/` | Supporting documents and their metadata. |
| `asbel_session.log` | Session log. |

The user preferences (language, theme...) are stored apart, in `config.json`.

### Nomad file (`.pasbel`)

A `.pasbel` file is a partial container holding only the campaigns and the counter. It is carried to another device, then merged back into the fiscal year. It is not encrypted, and it can only be merged into the fiscal year it was created from. Each nomad file reserves its own block of 1,000 structured references, so that the references generated on the other device never clash with those of the main one.

---

## Contributing: reviews are welcome

ASB€L is a young project, developed by one person with the help of artificial intelligence. Three kinds of review are especially valuable:

* **Experienced developers (Python / Qt):** review of the code, the architecture and the tests. Starting points: [`ARCHITECTURE.md`](ARCHITECTURE.md) and [`CONVENTIONS.md`](CONVENTIONS.md) (both in French).
* **Accountants and NPO experts:** check of the regulatory compliance: chart of accounts (PCMN), Annexes 7 and 8, calculators (VAT exemption, IPM, volunteers, depreciation) and legal deadlines.
* **Native speakers (Dutch, German, English):** check of the interface translations and of the accounting and legal terminology. The texts are in the `TRANSLATIONS` dictionary of `core/managers/i18n.py`.

The "Guide de relecture" section of [`ARCHITECTURE.md`](ARCHITECTURE.md) tells you where to look according to your profile. To report a mistake or suggest an improvement, open an *issue* or a *pull request* on the project repository. Even a short remark is very useful.

---

## Credits

ASB€L embeds the following third-party resources, which keep their own licenses:

| Resource | Use | License |
| :--- | :--- | :--- |
| [Hack](https://sourcefoundry.org/hack/) | Monospaced font | MIT License, together with the Bitstream Vera License for the glyphs it derives from. See [`assets/fonts/LICENSE.md`](assets/fonts/LICENSE.md). |
| [Andika](https://software.sil.org/andika/) | Main font | SIL Open Font License 1.1, copyright SIL Global. See [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt). |
| [Lucide](https://lucide.dev/) | Icons (SVG) | ISC License, and MIT License for the icons derived from Feather. See [`assets/icons/lucide/LICENSE`](assets/icons/lucide/LICENSE). |

The interface is built with [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/), the PDF documents with [ReportLab](https://www.reportlab.com/) and the backup encryption with [cryptography](https://cryptography.io/).

---

## License

This project is released under the **GNU General Public License v3.0 (GPLv3)**.
*Copyright (C) 2026 Hervé Mathy.*
