[English](README.md) | [Français](README.fr.md) | [Nederlands](README.nl.md) | **Deutsch**

# ASB€L — Buchhaltung und vereinfachte Verwaltung für belgische Nano-WBO

**Freie Desktop-Software, 100 % lokal, offline und auf das belgische Gesetzbuch über Gesellschaften und Vereinigungen (GGV) ausgerichtet.**

---

## Vorstellung und Philosophie

**ASB€L** ist eine integrierte Verwaltungssuite, die entwickelt wurde, um die gesetzlichen, buchhalterischen und administrativen Pflichten kleiner und Nano-Vereinigungen ohne Gewinnzweck (WBO, in Belgien „ASBL" oder „VZW") zu erfüllen.

### Warum ASB€L?

Kleinen Vereinigungen (Schulen, Sportvereine, Nachbarschaftskomitees, Kulturkreise) fehlen oft einfache, kostenlose Werkzeuge, die auf die belgischen Vorschriften zugeschnitten sind. ASB€L bietet eine ethische und souveräne Alternative:

* **100 % lokal und vertraulich:** Es ist kein externer Webserver beteiligt. Die Finanzdaten, das Mitgliederverzeichnis und die Belege bleiben ausschließlich unter der Kontrolle der Vorstandsmitglieder.
* **Eigenständiger Geschäftsjahrcontainer (`.asbel`):** Ein vollständiges Geschäftsjahr (Buchhaltung, Kontaktdaten, Mitgliederverzeichnis, Protokolle und angehängte Dateien) wird in einer einzigen Datei gebündelt, mit SHA-256-Integritätsprüfung.
* **Auf die belgische Gesetzgebung ausgerichtet:**
  * Vereinfachte Einnahmen- und Ausgabenbuchhaltung, mit Anlage 8 als PDF (A4 quer).
  * Vermögensübersicht zum Abschluss, mit Anlage 7 als PDF (A4 hoch).
  * Überweisungsformulare mit EPC-SEPA-QR-Code gemäß den europäischen Bankstandards.
  * Überwachung der gesetzlichen Schwellenwerte: MwSt.-Befreiung Art. 56bis (25 000 €), Befreiung von der Vermögenssteuer (IPM) (50 000 €), Höchstgrenzen für Aufwandsentschädigungen von Freiwilligen (41,48 € pro Tag).
* **Vier Oberflächensprachen:** Französisch, Niederländisch, Deutsch und Englisch, in den Einstellungen wählbar. Das Kürzel der Vereinigung folgt der Sprache (ASBL, VZW, WBO, NPO).

---

## Ursprung des Projekts und Transparenz

> **Anmerkung des Autors:**
> Diese Software wurde funktional und fachlich von einem belgischen Grundschullehrer entworfen, der Vorstandsmitglied des Vereins seiner Schule ist.
> Die gesamte Architektur und der Python- / Qt-Code werden iterativ in Zusammenarbeit mit künstlicher Intelligenz (Gemini Notebook) entwickelt.
>
> Jedes Modul und jeder Rechner wird durch automatisierte Tests und sorgfältige Prüfungen abgedeckt.

---

## Module und wichtigste Funktionen

Die Anwendung hat zehn Hauptansichten, die über die Seitenleiste erreichbar sind.

| Ansicht | Beschreibung |
| :--- | :--- |
| **Dashboard** | Liquiditätsstände (Bank und Kasse), letzte Buchungen des Journals und Erinnerung an die nächsten gesetzlichen Formalitäten. |
| **Journal** | Chronologische Erfassung von Einnahmen und Ausgaben, Suche nach mehreren Kriterien, Zuordnung der Belege, Import von Kontoauszügen (CSV) mit wiederverwendbaren Importvorlagen, Gründe und Kategorien, Nettoergebnis des Geschäftsjahres. |
| **Kampagnen** | Bestellscheine mit strukturierten Mitteilungen (VCS), Abgleich der Zahlungen mit dem Kontoauszug, Abschluss der Kampagne und Export für unterwegs. |
| **Kasse** | Veranstaltungskasse: Tickets, Kassenbestand, Öffnen und Schließen der Sitzung, Kassenblatt und Export. |
| **Mitglieder und Beiträge** | Mitgliederverzeichnis, Jahresbeiträge, Beitragsaufforderung mit EPC-SEPA-QR-Code, offizielles Verzeichnis als PDF, CSV-Export der Kontakte. |
| **Verwaltung** | Beschlüsse der Generalversammlung, Prüfung der Beschlussfähigkeit, Veröffentlichungspflichten, Protokoll als PDF. |
| **Dokumente** | Ablage der Belege nach Kategorie, SHA-256-Fingerabdrücke, externe Sicherung. |
| **Regulatorische Werkzeuge** | Belgische Rechner: MwSt.-Befreiungsschwelle, Vermögenssteuer (IPM), Aufwandsentschädigungen für Freiwillige und Abschreibung des Anlagevermögens. |
| **Berichte** | PDF-Berichte: Anlage 8 (Jahresabschluss), Anlage 7 (Vermögen), vollständiges Journal und Haushaltsplan, mit einer Anzeige „aktuell" oder „neu zu erzeugen". |
| **Einstellungen** | Sprache, Design (hell, dunkel, hohe Lesbarkeit), Schriftgröße und weitere Präferenzen. |

In der gesamten Anwendung finden Sie außerdem:

* einen **gesetzlichen Kalender** der belgischen Formalitäten und Fristen (GV, Kanzlei, MwSt., IPM, UBO);
* den **PCMN** (normierter Mindestkontenrahmen), mit automatischem Kontovorschlag;
* einen **Haushaltsplan** mit zugehörigem PDF;
* das **Einfrieren** eines Geschäftsjahres, das es schreibgeschützt macht;
* automatische **Sicherheitskopien** (`.bak`) der Arbeitsdateien;
* Tastaturkürzel (Übersicht mit `F1` oder `Strg+H`).

### Assistent zum Anlegen und Übernehmen eines Geschäftsjahres

Beim Wechsel zu einem neuen Jahr können Sie mit dem geführten Assistenten:

1. Den Anfangsbestand (Saldovortrag) der Liquidität zum 01.01. berechnen und übertragen, ohne die Historie des Journals zu verunreinigen.
2. Für ein leeres Geschäftsjahr direkt einen Anfangsbestand für Bank und Kasse erfassen.
3. Von Fall zu Fall auswählen, welche angehängten Dokumente und Kategorien aus dem vorherigen Geschäftsjahr übernommen werden.

---

## Installation und Start

### Voraussetzungen

* **Python 3.10 oder neuer** (die Entwicklung erfolgt mit Python 3.15).
* [uv](https://docs.astral.sh/uv/), das die virtuelle Umgebung erstellt und die Abhängigkeiten installiert (PySide6, ReportLab, pandas...).

### Aus dem Quellcode

Klonen Sie das Repository und führen Sie dann in dessen Hauptordner aus:

```bash
uv sync
uv run python main.py
```

### Fertige ausführbare Dateien

Ausführbare Dateien, die automatisch von GitHub (GitHub Actions) erstellt werden, sind geplant, damit Python nicht mehr installiert werden muss. Sie sind noch nicht verfügbar.

---

## Automatisierte Tests

Die Tests (Unit-, Integrations- und statische Tests) laufen offline. Mit der Plattform `offscreen` lassen sich die Qt-Tests ohne Bildschirm ausführen:

```bash
QT_QPA_PLATFORM=offscreen uv run pytest
```

---

## Technische Architektur

Die Fachschicht (`core/`) ist strikt von der Benutzeroberfläche (`ui/`) getrennt. `core/` hängt nie von Qt oder von `ui/` ab.

```text
asbel/
├── main.py                    # Einstiegspunkt
├── assets/                    # Eingebettete Ressourcen
│   ├── fonts/                 # TTF-Schriften (Andika, Hack) und ihre Lizenzen
│   └── icons/lucide/          # Lucide-SVG-Symbole und ihre Lizenz
├── core/                      # Fachlogik, ohne jede GUI-Abhängigkeit
│   ├── calculators/           # Belgische regulatorische Rechner (MwSt., IPM, Freiwillige, Abschreibungen)
│   ├── managers/              # Fach-Manager (Sitzung, Container, PCMN, PDF-Berichte...)
│   ├── models/                # Typisierte Datenmodelle (Decimal, Dataclasses)
│   ├── regulatory/            # Gesetzliche PCMN-Nomenklatur (JSON)
│   └── utils/                 # Validatoren (ZDU, IBAN, strukturierte Mitteilung), Beträge, Dateinamen, JSON
├── ui/                        # Grafische Oberfläche (PySide6 / PyQt6)
│   ├── components/            # Wiederverwendbare Komponenten (Tabellen, responsives Raster, KPI-Karte)
│   ├── dialogs/               # Eingabedialoge und modale Fenster
│   ├── managers/              # Grafische Manager (Design, Symbole, Formulare...)
│   ├── styles/                # QSS-Designengine (hell, dunkel, hohe Lesbarkeit)
│   ├── utils/                 # Schriften, Ressourcen und Hintergrundaufgaben
│   └── views/                 # Die Hauptansichten
├── tests/                     # Automatisierte Tests
│   ├── unit/                  # Gezielte Unit-Tests
│   ├── integration/           # Integrationstests (Container, Oberfläche)
│   └── static/                # AST-Prüfungen und Ressourcenkontrolle
└── CONVENTIONS.md             # Regeln für Architektur, Stil und Fachlogik (auf Französisch)
```

Beträge verwenden immer `decimal.Decimal`, auf 2 Dezimalstellen gerundet (`ROUND_HALF_UP`). Die Programmierregeln sind in [`CONVENTIONS.md`](CONVENTIONS.md) und die Architektur in [`ARCHITECTURE.md`](ARCHITECTURE.md) ausführlich beschrieben (beide auf Französisch).

### Inhalt eines `.asbel`-Containers

| Datei | Inhalt |
| :--- | :--- |
| `meta.json` | Daten der Vereinigung und Angaben zum Geschäftsjahr. |
| `journal.json` | Buchungen des Journals. |
| `members.json` | Mitglieder und Beiträge. |
| `deadlines.json` | Gesetzliche Fristen. |
| `campaigns.json`, `campaign_export.json` | Kampagnen und Bestellungen. |
| `counter_tickets.json`, `counter_session.json`, `counter_export.json` | Kassentickets, Sitzung und Export. |
| `governance.json` | Beschlüsse der Generalversammlung. |
| `budget.json` | Haushaltsplan. |
| `import_presets.json` | Vorlagen für den Bankimport. |
| `reasons.json` | Gründe und Kategorien. |
| `documents_meta.json`, `documents/` | Belege und ihre Metadaten. |
| `asbel_session.log` | Sitzungsprotokoll. |

Die Benutzereinstellungen (Sprache, Design...) werden getrennt in `config.json` gespeichert.

---

## Danksagungen

ASB€L enthält die folgenden Ressourcen Dritter, die ihre eigene Lizenz behalten:

| Ressource | Verwendung | Lizenz |
| :--- | :--- | :--- |
| [Hack](https://sourcefoundry.org/hack/) | Schrift mit fester Zeichenbreite | MIT-Lizenz, zusammen mit der Bitstream-Vera-Lizenz für die Glyphen, von denen sie abgeleitet ist. Siehe [`assets/fonts/LICENSE.md`](assets/fonts/LICENSE.md). |
| [Andika](https://software.sil.org/andika/) | Hauptschrift | SIL Open Font License 1.1, Copyright SIL Global. Siehe [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt). |
| [Lucide](https://lucide.dev/) | Symbole (SVG) | ISC-Lizenz und MIT-Lizenz für die von Feather abgeleiteten Symbole. Siehe [`assets/icons/lucide/LICENSE`](assets/icons/lucide/LICENSE). |

Die Oberfläche basiert auf [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/) und die PDF-Dokumente auf [ReportLab](https://www.reportlab.com/).

---

## Lizenz

Dieses Projekt wird unter der freien Lizenz **GNU General Public License v3.0 (GPLv3)** verbreitet.
*Copyright (C) 2026 Hervé Mathy.*
