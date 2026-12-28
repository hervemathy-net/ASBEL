[English](README.md) | [Français](README.fr.md) | [Nederlands](README.nl.md) | **Deutsch**

# ASB€L — Buchhaltung und vereinfachte Verwaltung für belgische Nano-WBO

**Freie Desktop-Software, 100 % lokal, offline und auf das belgische Gesetzbuch über Gesellschaften und Vereinigungen (GGV) ausgerichtet.**

---

## Vorstellung und Philosophie

**ASB€L** ist eine integrierte Verwaltungssuite, die entwickelt wurde, um die gesetzlichen, buchhalterischen und administrativen Pflichten kleiner und Nano-Vereinigungen ohne Gewinnzweck (WBO, in Belgien „ASBL" oder „VZW") zu erfüllen.

### Warum ASB€L?

Kleinen Vereinigungen (Schulen, Sportvereine, Nachbarschaftskomitees, Kulturkreise) fehlen oft einfache, kostenlose Werkzeuge, die auf die belgischen Vorschriften zugeschnitten sind. ASB€L bietet eine ethische und souveräne Alternative:

* **100 % lokal und vertraulich:** Es ist kein externer Webserver beteiligt. Die Finanzdaten, das Mitgliederverzeichnis und die Belege bleiben ausschließlich unter der Kontrolle der Vorstandsmitglieder.
* **Eigenständiger Geschäftsjahrcontainer (`.asbel`):** Ein vollständiges Geschäftsjahr (Buchhaltung, Kontaktdaten, Mitgliederverzeichnis, Protokolle und angehängte Dateien) wird in einer einzigen Datei gebündelt, mit Integritätsprüfung. Externe Sicherungen werden mit einem Passwort verschlüsselt (AES-256).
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
> Die gesamte Architektur und der Python- / Qt-Code werden iterativ in Zusammenarbeit mit künstlicher Intelligenz entwickelt.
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
| **Dokumente** | Ablage der Belege nach Kategorie, externe Sicherung, mit einem Passwort verschlüsselt (AES-256). |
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

## Benutzerhandbuch

Ein vollständiges Benutzerhandbuch gibt es in den vier Sprachen der Oberfläche, als eigenständige HTML-Datei und als PDF-Datei:

| Sprache | HTML | PDF |
| :--- | :--- | :--- |
| Deutsch | [`user_manual.de.html`](assets/manual/user_manual.de.html) | [`user_manual.de.pdf`](assets/manual/user_manual.de.pdf) |
| Français | [`user_manual.fr.html`](assets/manual/user_manual.fr.html) | [`user_manual.fr.pdf`](assets/manual/user_manual.fr.pdf) |
| Nederlands | [`user_manual.nl.html`](assets/manual/user_manual.nl.html) | [`user_manual.nl.pdf`](assets/manual/user_manual.nl.pdf) |
| English | [`user_manual.en.html`](assets/manual/user_manual.en.html) | [`user_manual.en.pdf`](assets/manual/user_manual.en.pdf) |

Öffnen Sie in der Anwendung die Hilfe (`F1`) und klicken Sie auf **Benutzerhandbuch**: Das Handbuch in der Sprache der Oberfläche öffnet sich in Ihrem Browser. Die Quellen liegen in `docs/manual/src`, die Dateien werden mit `uv run python tools/build_manual.py` erzeugt (siehe [`ARCHITECTURE.md`](ARCHITECTURE.md)).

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

Ausführbare Dateien, die automatisch von GitHub (GitHub Actions) erstellt werden, benötigen keine Python-Installation. Laden Sie das Archiv für Ihr System von der Seite **Releases** des GitHub-Repositorys herunter, entpacken Sie es und starten Sie dann `ASBEL` (`ASBEL.exe` unter Windows):

| System | Archiv |
| :--- | :--- |
| Windows | `ASBEL-<Version>-windows.zip` |
| macOS | `ASBEL-<Version>-macos.tar.gz` |
| Linux | `ASBEL-<Version>-linux.tar.gz` |

Unter Linux benötigt die ausführbare Datei eine Distribution mit glibc 2.35 oder neuer (zum Beispiel Ubuntu 22.04, Debian 12 oder Fedora 36 oder neuer) sowie die XCB-Cursor-Bibliothek (`libxcb-cursor0` unter Debian und Ubuntu, `xcb-util-cursor` unter Fedora). Die macOS-Version ist für Intel-Prozessoren gebaut und läuft dank Rosetta 2 auch auf Apple Silicon.

Unter Linux können Sie auch das Flatpak-Paket derselben Release installieren, mit `flatpak install --user ASBEL-<Version>-linux.flatpak`, und es mit `flatpak run io.github.hervemathy_net.ASBEL` starten. Es läuft auf jeder Distribution mit Flatpak und benötigt keine zusätzliche Bibliothek.

Das macOS-Archiv enthält die Anwendung `ASBEL.app`. Die ausführbaren Dateien sind nicht signiert. Windows (SmartScreen) und macOS (Gatekeeper) können daher beim ersten Start eine Warnung anzeigen: Wählen Sie unter Windows « Weitere Informationen » und dann « Trotzdem ausführen »; führen Sie unter macOS `xattr -dr com.apple.quarantine ASBEL.app` im entpackten Ordner aus.

---

## Automatisierte Tests

Die Tests (Unit-, Integrations- und statische Tests) laufen offline. Mit der Plattform `offscreen` lassen sich die Qt-Tests ohne Bildschirm ausführen:

```bash
QT_QPA_PLATFORM=offscreen uv run pytest
```

---

## Technische Architektur

Die Fachschicht (`core/`) ist strikt von der Benutzeroberfläche (`ui/`) getrennt: `core/` hängt nie von Qt ab. Beträge verwenden immer `decimal.Decimal`, auf 2 Dezimalstellen gerundet (`ROUND_HALF_UP`).

* [`ARCHITECTURE.md`](ARCHITECTURE.md): Ordnerstruktur, Rolle jedes Moduls, Lebenszyklus eines Geschäftsjahres, Schriften.
* [`CONVENTIONS.md`](CONVENTIONS.md): Regeln für Code, Internationalisierung und Fachlogik.

Beide Dokumente sind auf Französisch verfasst.

### Inhalt eines `.asbel`-Containers

| Datei | Inhalt |
| :--- | :--- |
| `meta.json` | Daten der Vereinigung und Angaben zum Geschäftsjahr. |
| `journal.json` | Buchungen des Journals. |
| `members.json` | Mitglieder und Beiträge. |
| `deadlines.json` | Gesetzliche Fristen. |
| `campaigns.json` | Kampagnen und Bestellungen. |
| `counter_tickets.json`, `counter_session.json` | Kassentickets und Sitzung. |
| `governance.json` | Beschlüsse der Generalversammlung. |
| `budget.json` | Haushaltsplan. |
| `fixed_assets.json` | Verzeichnis des Anlagevermögens. |
| `import_presets.json` | Vorlagen für den Bankimport. |
| `reasons.json` | Gründe und Kategorien. |
| `documents_meta.json`, `documents/` | Belege und ihre Metadaten. |
| `asbel_session.log` | Sitzungsprotokoll. |

Die Benutzereinstellungen (Sprache, Design...) werden getrennt in `config.json` gespeichert.

### Nomadendatei (`.pasbel`)

Eine `.pasbel`-Datei ist ein Teilcontainer, der nur die Kampagnen und die Kasse enthält. Sie wird auf ein anderes Gerät mitgenommen und danach in das Geschäftsjahr zusammengeführt. Sie ist nicht verschlüsselt und kann nur in das Geschäftsjahr zusammengeführt werden, aus dem sie stammt. Jede Nomadendatei reserviert ihren eigenen Block von 1000 strukturierten Mitteilungen, damit die auf dem anderen Gerät erzeugten Mitteilungen nie mit denen des Hauptgeräts kollidieren.

---

## Mitwirken: Überprüfungen sind willkommen

ASB€L ist ein junges Projekt, das von einer einzigen Person mit Hilfe künstlicher Intelligenz entwickelt wird. Drei Arten der Überprüfung sind besonders wertvoll:

* **Erfahrene Entwicklerinnen und Entwickler (Python / Qt):** Durchsicht des Codes, der Architektur und der Tests. Ausgangspunkte: [`ARCHITECTURE.md`](ARCHITECTURE.md) und [`CONVENTIONS.md`](CONVENTIONS.md) (beide auf Französisch).
* **Buchhalterinnen, Buchhalter und WBO-Fachleute:** Prüfung der Einhaltung der Vorschriften: Kontenrahmen (PCMN), Anlagen 7 und 8, Rechner (MwSt.-Befreiung, IPM, Freiwillige, Abschreibungen) und gesetzliche Fristen.
* **Muttersprachler (Niederländisch, Deutsch, Englisch):** Prüfung der Übersetzungen der Oberfläche und der buchhalterischen und juristischen Terminologie. Die Texte stehen im Wörterbuch `TRANSLATIONS` in `core/managers/i18n.py`.

Der Abschnitt « Guide de relecture » in [`ARCHITECTURE.md`](ARCHITECTURE.md) zeigt, wo Sie je nach Profil ansetzen können. Um einen Fehler zu melden oder eine Verbesserung vorzuschlagen, eröffnen Sie ein *Issue* oder einen *Pull Request* im Repository des Projekts. Auch eine kurze Anmerkung hilft sehr.

---

## Danksagungen

ASB€L enthält die folgenden Ressourcen Dritter, die ihre eigene Lizenz behalten:

| Ressource | Verwendung | Lizenz |
| :--- | :--- | :--- |
| [Hack](https://sourcefoundry.org/hack/) | Schrift mit fester Zeichenbreite | MIT-Lizenz, zusammen mit der Bitstream-Vera-Lizenz für die Glyphen, von denen sie abgeleitet ist. Siehe [`assets/fonts/LICENSE.md`](assets/fonts/LICENSE.md). |
| [Andika](https://software.sil.org/andika/) | Hauptschrift | SIL Open Font License 1.1, Copyright SIL Global. Siehe [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt). |
| [Lucide](https://lucide.dev/) | Symbole (SVG) | ISC-Lizenz und MIT-Lizenz für die von Feather abgeleiteten Symbole. Siehe [`assets/icons/lucide/LICENSE`](assets/icons/lucide/LICENSE). |

Die Oberfläche basiert auf [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/), die PDF-Dokumente auf [ReportLab](https://www.reportlab.com/) und die Verschlüsselung der Sicherungen auf [cryptography](https://cryptography.io/).

---

## Lizenz

Dieses Projekt wird unter der freien Lizenz **GNU General Public License v3.0 (GPLv3)** verbreitet.
*Copyright (C) 2026 Hervé Mathy.*
