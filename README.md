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
* **Self-contained fiscal year container (`.asbel`):** a whole annual fiscal year (accounts, contact details, members register, minutes and attached files) is packed into a single file, with SHA-256 integrity checks.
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
> The whole architecture and the Python / Qt code are developed iteratively in collaboration with artificial intelligence (Gemini Notebook).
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
| **Documents** | Filing of supporting documents by category, SHA-256 fingerprints, external backup. |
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

Executables built automatically by GitHub (GitHub Actions) are planned, so that no Python installation is needed. They are not available yet.

---

## Automated tests

The tests (unit, integration and static checks) run offline. The `offscreen` platform lets the Qt tests run without a display:

```bash
QT_QPA_PLATFORM=offscreen uv run pytest
```

---

## Technical architecture

The business layer (`core/`) is strictly separated from the user interface (`ui/`). `core/` never depends on Qt nor on `ui/`.

```text
asbel/
├── main.py                    # Entry point
├── assets/                    # Embedded resources
│   ├── fonts/                 # TTF fonts (Andika, Hack) and their licenses
│   └── icons/lucide/          # Lucide SVG icons and their license
├── core/                      # Business engine, without any GUI dependency
│   ├── calculators/           # Belgian regulatory calculators (VAT, IPM, volunteers, depreciation)
│   ├── managers/              # Business managers (session, container, PCMN, PDF reports...)
│   ├── models/                # Typed data models (Decimal, dataclasses)
│   ├── regulatory/            # Legal PCMN nomenclature (JSON)
│   └── utils/                 # Validators (CBE, IBAN, structured reference), money, file names, JSON
├── ui/                        # Graphical interface (PySide6 / PyQt6)
│   ├── components/            # Reusable components (tables, responsive grid, KPI card)
│   ├── dialogs/               # Entry dialogs and modal windows
│   ├── managers/              # Graphical managers (theme, icons, forms...)
│   ├── styles/                # QSS theme engine (light, dark, high readability)
│   ├── utils/                 # Font, asset and background task helpers
│   └── views/                 # The main views
├── tests/                     # Automated tests
│   ├── unit/                  # Targeted unit tests
│   ├── integration/           # Integration tests (containers, interface)
│   └── static/                # AST checks and resource verification
└── CONVENTIONS.md             # Architecture, style and business rules (in French)
```

Monetary amounts always use `decimal.Decimal` rounded to 2 decimals (`ROUND_HALF_UP`). The coding rules are detailed in [`CONVENTIONS.md`](CONVENTIONS.md), and the technical details in [`ARCHITECTURE.md`](ARCHITECTURE.md) (both in French).

### Content of a `.asbel` container

| File | Content |
| :--- | :--- |
| `meta.json` | Association details and fiscal year information. |
| `journal.json` | Journal entries. |
| `members.json` | Members and dues. |
| `deadlines.json` | Legal deadlines. |
| `campaigns.json`, `campaign_export.json` | Campaigns and orders. |
| `counter_tickets.json`, `counter_session.json`, `counter_export.json` | Counter tickets, session and export. |
| `governance.json` | General assembly acts. |
| `budget.json` | Forecast budget. |
| `import_presets.json` | Bank import presets. |
| `reasons.json` | Reasons and categories. |
| `documents_meta.json`, `documents/` | Supporting documents and their metadata. |
| `asbel_session.log` | Session log. |

The user preferences (language, theme...) are stored apart, in `config.json`.

---

## Credits

ASB€L embeds the following third-party resources, which keep their own licenses:

| Resource | Use | License |
| :--- | :--- | :--- |
| [Hack](https://sourcefoundry.org/hack/) | Monospaced font | MIT License, together with the Bitstream Vera License for the glyphs it derives from. See [`assets/fonts/LICENSE.md`](assets/fonts/LICENSE.md). |
| [Andika](https://software.sil.org/andika/) | Main font | SIL Open Font License 1.1, copyright SIL Global. See [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt). |
| [Lucide](https://lucide.dev/) | Icons (SVG) | ISC License, and MIT License for the icons derived from Feather. See [`assets/icons/lucide/LICENSE`](assets/icons/lucide/LICENSE). |

The interface is built with [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/) and the PDF documents with [ReportLab](https://www.reportlab.com/).

---

## License

This project is released under the **GNU General Public License v3.0 (GPLv3)**.
*Copyright (C) 2026 Hervé Mathy.*
