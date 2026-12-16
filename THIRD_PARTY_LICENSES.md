# Licences des composants tiers

ASB€L est distribué sous licence **GNU GPL version 3 ou ultérieure** (voir `LICENSE`).
Il utilise les composants libres ci-dessous, tous compatibles avec cette licence.
Les textes complets des licences se trouvent dans `assets/licenses/`.

## Bibliothèques Python

| Composant | Version | Licence | Usage |
|---|---|---|---|
| PySide6 (Qt for Python) | 6.12 | LGPL-3.0 | Interface graphique |
| PyQt6 (optionnel) | 6.12 | GPL-3.0 | Alternative à PySide6 |
| ReportLab | 5.1 | BSD 3-Clause | Génération des PDF |
| pypdf | 7.3 | BSD 3-Clause | Lecture et assemblage de PDF |
| openpyxl | 3.1 | MIT | Export Excel |
| Pillow | 13.0 | MIT-CMU (HPND) | Traitement des images |
| cryptography | 42+ | Apache-2.0 ou BSD 3-Clause | Chiffrement des sauvegardes (AES-256-GCM) |

Qt est utilisé en liaison dynamique, comme le prévoit la LGPL v3 : l'utilisateur peut remplacer la bibliothèque par une autre version.

## Polices embarquées (`assets/fonts/`)

| Composant | Licence | Fichier |
|---|---|---|
| Andika | SIL Open Font License 1.1 | `assets/fonts/OFL.txt` |
| Hack | MIT (basée sur Bitstream Vera et DejaVu) | `assets/fonts/LICENSE.md` |

## Icônes embarquées (`assets/icons/lucide/`)

| Composant | Licence |
|---|---|
| Lucide | ISC |

## Outils de développement

pytest, pytest-qt, pytest-cov, pytest-timeout et ruff ne sont pas distribués avec l'application.
