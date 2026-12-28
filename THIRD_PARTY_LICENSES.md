# Third-Party Component Licences

ASB€L is distributed under the **GNU GPL version 3 or later** licence (see `LICENSE`).
It uses the free components below, all compatible with this licence.
The full texts of the licences are in `assets/licenses/`.

## Python libraries

| Component | Version | Licence | Usage |
|---|---|---|---|
| PySide6 (Qt for Python) | 6.12 | LGPL-3.0 | Graphical interface |
| PyQt6 (optional) | 6.12 | GPL-3.0 | Alternative to PySide6 |
| ReportLab | 5.1 | BSD 3-Clause | PDF generation |
| pypdf | 7.3 | BSD 3-Clause | PDF reading and assembly |
| openpyxl | 3.1 | MIT | Excel export |
| Pillow | 13.0 | MIT-CMU (HPND) | Image processing |
| cryptography | 42+ | Apache-2.0 or BSD 3-Clause | Backup encryption (AES-256-GCM) |

Qt is used through dynamic linking, as provided for by the LGPL v3: the user can replace the library with another version.

## Embedded fonts (`assets/fonts/`)

| Component | Licence | File |
|---|---|---|
| Andika | SIL Open Font License 1.1 | `assets/fonts/OFL.txt` |
| Hack | MIT (based on Bitstream Vera and DejaVu) | `assets/fonts/LICENSE.md` |

## Embedded icons (`assets/icons/lucide/`)

| Component | Licence |
|---|---|
| Lucide | ISC |

## Development tools

pytest, pytest-qt, pytest-cov, pytest-timeout and ruff are not distributed with the application.
