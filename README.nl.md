[English](README.md) | [Français](README.fr.md) | **Nederlands** | [Deutsch](README.de.md)

# ASB€L — Boekhouding en vereenvoudigd beheer voor Belgische nano-VZW's

**Vrije desktopsoftware, 100% lokaal, offline en ontworpen voor het Belgische Wetboek van vennootschappen en verenigingen (WVV).**

---

## Voorstelling en filosofie

**ASB€L** is een geïntegreerde beheersuite die is ontworpen om te voldoen aan de wettelijke, boekhoudkundige en administratieve verplichtingen van kleine en nano-verenigingen zonder winstoogmerk (VZW's) in België.

### Waarom ASB€L?

Kleine verenigingen (scholen, sportclubs, wijkcomités, culturele kringen) beschikken vaak niet over eenvoudige, gratis tools die zijn afgestemd op de Belgische regelgeving. ASB€L biedt een ethisch en soeverein alternatief:

* **100% lokaal en vertrouwelijk:** er is geen externe webserver bij betrokken. De financiële gegevens, het ledenregister en de bewijsstukken blijven onder de uitsluitende controle van de bestuurders.
* **Zelfstandige boekjaarcontainer (`.asbel`):** een volledig jaarlijks boekjaar (boekhouding, contactgegevens, ledenregister, notulen en bijgevoegde bestanden) wordt in één bestand gebundeld, met een SHA-256-integriteitscontrole.
* **Ontworpen voor de Belgische wetgeving:**
  * Vereenvoudigde boekhouding van ontvangsten en uitgaven, met Bijlage 8 in PDF (A4 liggend).
  * Staat van het vermogen bij afsluiting, met Bijlage 7 in PDF (A4 staand).
  * Overschrijvingsformulieren met EPC-SEPA-QR-code, conform de Europese bankstandaarden.
  * Opvolging van de wettelijke drempels: btw-vrijstelling art. 56bis (25 000 €), vrijstelling van de belasting op het vermogen (RPB) (50 000 €), plafonds voor vrijwilligersvergoedingen (41,48 € per dag).
* **Vier interfacetalen:** Frans, Nederlands, Duits en Engels, te kiezen in de instellingen. Het acroniem van de vereniging volgt de taal (ASBL, VZW, WBO, NPO).

---

## Oorsprong van het project en transparantie

> **Opmerking van de auteur:**
> Deze software is functioneel en inhoudelijk ontworpen door een Belgische lagere-schoolleraar, bestuurder van de VZW van zijn school.
> De volledige architectuur en de Python- / Qt-code worden iteratief ontwikkeld in samenwerking met artificiële intelligentie (Gemini Notebook).
>
> Elke module en elke rekenmodule wordt gedekt door geautomatiseerde tests en zorgvuldige controles.

---

## Modules en belangrijkste functies

De toepassing heeft tien hoofdweergaven, bereikbaar via de zijbalk.

| Weergave | Beschrijving |
| :--- | :--- |
| **Dashboard** | Kassaldi (bank en kas), laatste boekingen van het dagboek en herinnering aan de volgende wettelijke formaliteiten. |
| **Dagboek** | Chronologische invoer van ontvangsten en uitgaven, zoeken op meerdere criteria, koppeling van bewijsstukken, import van bankuittreksels (CSV) met herbruikbare importsjablonen, redenen en categorieën, netto resultaat van het boekjaar. |
| **Campagnes** | Bestelbonnen met gestructureerde mededelingen (VCS), afstemming van betalingen met het bankuittreksel, afsluiting van de campagne en export voor gebruik onderweg. |
| **Kassa** | Evenementenkassa: tickets, kasvoorschot, openen en afsluiten van de sessie, kasblad en export. |
| **Leden en bijdragen** | Ledenregister, jaarlijkse bijdragen, bijdrageoproep met EPC-SEPA-QR-code, officieel register in PDF, CSV-export van de contactgegevens. |
| **Bestuur** | Akten van de algemene vergadering, controle van het quorum, publicatieverplichtingen, notulen in PDF. |
| **Documenten** | Indeling van de bewijsstukken per categorie, SHA-256-vingerafdrukken, externe back-up. |
| **Regelgevende tools** | Belgische rekenmodules: btw-vrijstellingsdrempel, belasting op het vermogen (RPB), vrijwilligersvergoedingen en afschrijving van vaste activa. |
| **Rapporten** | PDF-rapporten: Bijlage 8 (jaarrekening), Bijlage 7 (vermogen), volledig dagboek en voorlopige begroting, met een indicator « up-to-date » of « opnieuw te genereren ». |
| **Instellingen** | Taal, thema (licht, donker, hoge leesbaarheid), lettergrootte en andere voorkeuren. |

In de hele toepassing vindt u bovendien:

* een **wettelijke kalender** van de Belgische formaliteiten en termijnen (AV, griffie, btw, RPB, UBO);
* het **MAR** (minimaal genormaliseerd rekeningstelsel, PCMN), met automatische suggestie van de rekening;
* een **voorlopige begroting** en de bijhorende PDF;
* het **bevriezen** van een boekjaar, waardoor het alleen-lezen wordt;
* automatische **veiligheidskopieën** (`.bak`) van de werkbestanden;
* sneltoetsen (overzicht met `F1` of `Ctrl+H`).

### Wizard voor het aanmaken en overnemen van een boekjaar

Bij de overgang naar een nieuw jaar kunt u met de begeleide wizard:

1. Het openingssaldo (overgedragen saldo) van de thesaurie op 01/01 berekenen en overdragen, zonder de geschiedenis van het dagboek te vervuilen.
2. Rechtstreeks een openingssaldo van bank en kas invoeren voor een blanco boekjaar.
3. Geval per geval kiezen welke bijgevoegde documenten en categorieën uit het vorige boekjaar worden overgenomen.

---

## Installatie en opstarten

### Vereisten

* **Python 3.10 of nieuwer** (de ontwikkeling gebeurt met Python 3.15).
* [uv](https://docs.astral.sh/uv/), dat de virtuele omgeving aanmaakt en de afhankelijkheden installeert (PySide6, ReportLab, pandas...).

### Vanuit de broncode

Kloon de repository en voer daarna in de hoofdmap uit:

```bash
uv sync
uv run python main.py
```

### Kant-en-klare uitvoerbare bestanden

Uitvoerbare bestanden die automatisch door GitHub (GitHub Actions) worden gebouwd, zijn gepland, zodat Python niet meer geïnstalleerd hoeft te worden. Ze zijn nog niet beschikbaar.

---

## Geautomatiseerde tests

De tests (unit-, integratie- en statische tests) draaien offline. Met het platform `offscreen` kunnen de Qt-tests zonder scherm worden uitgevoerd:

```bash
QT_QPA_PLATFORM=offscreen uv run pytest
```

---

## Technische architectuur

De bedrijfslaag (`core/`) is strikt gescheiden van de gebruikersinterface (`ui/`). `core/` hangt nooit af van Qt of van `ui/`.

```text
asbel/
├── main.py                    # Ingangspunt
├── assets/                    # Ingebedde bronnen
│   ├── fonts/                 # TTF-lettertypen (Andika, Hack) en hun licenties
│   └── icons/lucide/          # Lucide-SVG-pictogrammen en hun licentie
├── core/                      # Bedrijfsmotor, zonder enige GUI-afhankelijkheid
│   ├── calculators/           # Belgische regelgevende rekenmodules (btw, RPB, vrijwilligers, afschrijvingen)
│   ├── managers/              # Bedrijfsmanagers (sessie, container, PCMN, PDF-rapporten...)
│   ├── models/                # Getypeerde gegevensmodellen (Decimal, dataclasses)
│   ├── regulatory/            # Wettelijke PCMN-nomenclatuur (JSON)
│   └── utils/                 # Validators (KBO, IBAN, gestructureerde mededeling), bedragen, bestandsnamen, JSON
├── ui/                        # Grafische interface (PySide6 / PyQt6)
│   ├── components/            # Herbruikbare componenten (tabellen, responsief raster, KPI-kaart)
│   ├── dialogs/               # Invoerdialogen en modale vensters
│   ├── managers/              # Grafische managers (thema, pictogrammen, formulieren...)
│   ├── styles/                # QSS-themamotor (licht, donker, hoge leesbaarheid)
│   ├── utils/                 # Lettertypen, bronnen en achtergrondtaken
│   └── views/                 # De hoofdweergaven
├── tests/                     # Geautomatiseerde tests
│   ├── unit/                  # Gerichte unittests
│   ├── integration/           # Integratietests (containers, interface)
│   └── static/                # AST-controles en verificatie van de bronnen
└── CONVENTIONS.md             # Regels voor architectuur, stijl en bedrijfslogica (in het Frans)
```

Bedragen gebruiken altijd `decimal.Decimal`, afgerond op 2 decimalen (`ROUND_HALF_UP`). De codeerregels staan in detail in [`CONVENTIONS.md`](CONVENTIONS.md) en de architectuur in [`ARCHITECTURE.md`](ARCHITECTURE.md) (beide in het Frans).

### Inhoud van een `.asbel`-container

| Bestand | Inhoud |
| :--- | :--- |
| `meta.json` | Gegevens van de vereniging en informatie over het boekjaar. |
| `journal.json` | Boekingen van het dagboek. |
| `members.json` | Leden en bijdragen. |
| `deadlines.json` | Wettelijke termijnen. |
| `campaigns.json`, `campaign_export.json` | Campagnes en bestellingen. |
| `counter_tickets.json`, `counter_session.json`, `counter_export.json` | Kassatickets, sessie en export. |
| `governance.json` | Akten van de algemene vergadering. |
| `budget.json` | Voorlopige begroting. |
| `import_presets.json` | Sjablonen voor bankimport. |
| `reasons.json` | Redenen en categorieën. |
| `documents_meta.json`, `documents/` | Bewijsstukken en hun metagegevens. |
| `asbel_session.log` | Sessielogboek. |

De voorkeuren van de gebruiker (taal, thema...) worden apart bewaard in `config.json`.

---

## Vermeldingen

ASB€L bevat de volgende bronnen van derden, die hun eigen licentie behouden:

| Bron | Gebruik | Licentie |
| :--- | :--- | :--- |
| [Hack](https://sourcefoundry.org/hack/) | Lettertype met vaste breedte | MIT-licentie, samen met de Bitstream Vera-licentie voor de glyphs waarvan het is afgeleid. Zie [`assets/fonts/LICENSE.md`](assets/fonts/LICENSE.md). |
| [Andika](https://software.sil.org/andika/) | Hoofdlettertype | SIL Open Font License 1.1, copyright SIL Global. Zie [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt). |
| [Lucide](https://lucide.dev/) | Pictogrammen (SVG) | ISC-licentie, en MIT-licentie voor de pictogrammen afgeleid van Feather. Zie [`assets/icons/lucide/LICENSE`](assets/icons/lucide/LICENSE). |

De interface is gebouwd met [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/) en de PDF-documenten met [ReportLab](https://www.reportlab.com/).

---

## Licentie

Dit project wordt verspreid onder de vrije licentie **GNU General Public License v3.0 (GPLv3)**.
*Copyright (C) 2026 Hervé Mathy.*
