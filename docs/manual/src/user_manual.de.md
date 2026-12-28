---
title: "ASB€L — Benutzerhandbuch"
subtitle: "Buchhaltung und vereinfachte Verwaltung für belgische Nano-WBO"
author: "Hervé Mathy"
lang: de
toc-title: "Inhaltsverzeichnis"
---

# Vorstellung

ASB€L ist eine Software für vereinfachte Buchhaltung und Verwaltung für kleine belgische Vereinigungen (Nano-WBO). Sie arbeitet **vollständig offline**: Ihre Daten bleiben auf Ihrem Computer und es wird kein externer Server verwendet. Es ist freie Software unter der GNU GPL Version 3 oder höher.

## Was Sie damit tun können

- das **Journal** der Einnahmen und Ausgaben mit den zugehörigen Belegen führen;
- Ihre Kontoauszüge importieren und Saldoabweichungen aufspüren;
- das Register der **Mitglieder** und die Verfolgung der Beiträge verwalten;
- Verkaufs-**Aktionen** mit Bestellscheinen und QR-Zahlungscode organisieren;
- bei einer Veranstaltung (Bar, Markt, Stand) eine **Kasse** führen;
- die Generalversammlungen vorbereiten: Einladungen, Stimmregeln, Protokolle;
- Ihre gesetzlichen Fristen und steuerlichen Pflichten verfolgen;
- die offiziellen Dokumente als PDF erstellen: Journal, Anlagen 7 und 8, Haushaltsplan.

## Wie Ihre Daten abgelegt werden

Jedes Buchhaltungsjahr wird in einer einzigen Datei mit der Endung `.asbel` gespeichert, dem **Geschäftsjahr**. Sie enthält die Einträge, die Mitglieder, die Belege, die Governance usw. Sie können sie wie jede andere Datei kopieren, archivieren oder sichern.

Ihre Einstellungen (Sprache, Thema, Schriftgröße) gelten für Ihren Computer und für alle Geschäftsjahre.

Ein zweiter Dateityp, die **mobile Datei** (`.pasbel`), ist eine abgespeckte Version des Geschäftsjahres, beschränkt auf Aktionen und Kasse. Sie dient dazu, Bestellungen oder Verkäufe auf einem anderen Gerät zu erfassen (siehe die Kapitel Aktionen und Kasse).

## Die Sprachen

ASB€L gibt es auf Französisch, Niederländisch, Deutsch und Englisch. Das Akronym der Vereinigung passt sich der Sprache an: ASBL, VZW, WBO oder NPO.

# Erste Schritte

## Ein neues Geschäftsjahr anlegen

Klicken Sie auf **Neu** (Strg+Umschalt+N). Ein Assistent führt Sie:

1. **Das Jahr** des neuen Geschäftsjahres.
2. **Der Startmodus**: die Daten eines vorherigen Geschäftsjahres übernehmen (empfohlen) oder ein völlig leeres Geschäftsjahr starten.
3. **Die Anfangssalden** von Bank und Kasse zum 1. Januar.
4. **Die zu übernehmenden Elemente**: Angaben der Vereinigung, Vortrag, Mitgliederregister, Vorlagen und Protokolle der Governance, Anlagenregister, benutzerdefinierte Vorlagen für den Bankimport.
5. **Die Startliste der Motive** (Übernahme des vorherigen Geschäftsjahres, Standardmotive oder eine Ihrer Vorlagen).
6. **Die Anlagen** des vorherigen Geschäftsjahres, die Sie importieren möchten und einzeln ankreuzen.

Klicken Sie anschließend auf **Jahr erstellen** und wählen Sie, wo die `.asbel`-Datei gespeichert wird.

![Der Assistent zur Erstellung eines neuen Geschäftsjahres](images/de/new_fiscal_year.png)

## Ein vorhandenes Geschäftsjahr öffnen

Klicken Sie auf **Öffnen** (Strg+O) und wählen Sie eine `.asbel`-Datei. Ist die Datei eine verschlüsselte Sicherung, fragt ASB€L nach ihrem Passwort.

![Abfrage des Passworts einer verschlüsselten Sicherung](images/de/password_open.png)

Verwenden Sie eine Funktion ohne geöffnetes Geschäftsjahr, schlägt ASB€L vor, eines zu öffnen oder anzulegen.

## Die Identität der Vereinigung eintragen

Mit der Schaltfläche **Identität** tragen Sie den Namen, die Unternehmensnummer (ZDU), die IBAN und den Zweck der Vereinigung ein. Diese Angaben erscheinen auf Anlage 8, auf den Quittungen und auf den offiziellen Dokumenten des Geschäftsjahres.

![Die Angaben der Vereinigung](images/de/identity.png)

## Das Hauptfenster

- **Oben**: das Menü **Datei** (anlegen, öffnen, speichern, exportieren, das Geschäftsjahr einfrieren oder auftauen), die Schaltflächen **Identität** und **Hilfe** sowie der Status des Geschäftsjahres (Jahr, Datei, Status).
- **Links**: die Seitenleiste mit den zehn Modulen. Mit der dafür vorgesehenen Schaltfläche können Sie sie auf Symbole verkleinern.
- **In der Mitte**: das ausgewählte Modul.

Die Module lassen sich auch per Tastatur öffnen: Strg+1 bis Strg+0 (siehe die Liste der Tastaturkürzel am Ende des Handbuchs).

Die Schaltfläche **Hilfe** (F1) öffnet die in die Software integrierten Leitfäden. Mit ihrer Schaltfläche **Benutzerhandbuch** öffnen Sie dieses Handbuch in Ihrem Browser, in der Sprache der Oberfläche.

![Das Hilfefenster und seine Leitfäden](images/de/help.png)

## Speichern, exportieren, einfrieren

- **Speichern** (Strg+S) schreibt das Geschäftsjahr in seine `.asbel`-Datei. Das Geschäftsjahr wird beim Schließen der Anwendung außerdem automatisch gespeichert. Bevor eine Datei überschrieben wird, bewahrt ASB€L die vorherige Version in einer `.bak`-Kopie auf.
- **Exportieren** speichert das Geschäftsjahr unter einem anderen Namen oder an einem anderen Ort.
- **Einfrieren**: Sobald die Konten von der Generalversammlung genehmigt sind, wählen Sie den Eintrag **Jahr aktiv** im Menü **Datei**: Er wird zu **Jahr eingefroren**. Das Geschäftsjahr ist dann schreibgeschützt: Keine versehentliche Änderung ist möglich. Um es wieder zu ändern, tauen Sie es mit demselben Eintrag auf.

# Dashboard

Das Dashboard fasst das aktive Geschäftsjahr zusammen:

- die Karten **Bankkonto**, **Barkasse** und **Gesamte Finanzmittel**, mit dem Nettoergebnis des Geschäftsjahres;
- die **Nächste Fälligkeit**, mit der Anzahl der überfälligen Formalitäten;
- die **letzten Einträge** des Journals;
- eine Verknüpfung, um einen **Kontoauszug zu importieren** (CSV- oder TXT-Datei Ihrer Bank).

![Das Hauptfenster und das Dashboard](images/de/dashboard.png)

# Journal

Das Journal ist das Herzstück der vereinfachten Buchhaltung: Jede Einnahme oder Ausgabe wird mit Datum, Partei, Motiv, Unterkategorie, Betrag, Konto (Bank oder Kasse) und Konto des Kontenplans (PCMN) erfasst.

![Das Journal](images/de/journal.png)

## Einen Eintrag erfassen

Klicken Sie auf **Kasse/Bank erfassen** (Strg+N). Das gewählte **Motiv** passt die Liste der **Unterkategorien** an und schlägt ein Konto des Kontenplans vor. Sie können einen **Beleg** anhängen: Rechnung, Quittung, Auszug...

![Das Erfassungsformular eines Eintrags](images/de/journal_entry.png)

Um einen Eintrag zu ändern oder zu löschen, wählen Sie seine Zeile in der Tabelle aus und klicken auf **Eintrag bearbeiten** oder **Eintrag löschen**. Hatte der gelöschte Eintrag einen Beleg, den kein anderer Eintrag verwendet, wird dieser Beleg mit gelöscht (ASB€L weist Sie vorher darauf hin).

## Einen Beleg anhängen

Jeder Eintrag muss einem Beleg entsprechen. Ziehen Sie eine Datei auf die Zeile des Eintrags oder verwenden Sie **Vorh. Beleg** im Formular, um einen bereits im Geschäftsjahr archivierten Beleg zuzuordnen. Das Menü **Prüfungen** und sein Eintrag **Fehlende Belege** listen die Einträge ohne Beleg auf.

![Die Liste der Einträge ohne Beleg](images/de/missing_documents.png)

## Einen Kontoauszug importieren

Klicken Sie auf **Auszug importieren** und wählen Sie die bei Ihrer Bank heruntergeladene CSV-Datei. Bei den gängigen Banken (Beobank, Belfius, BNP Paribas Fortis, KBC/CBC, ING, Argenta) erkennt ASB€L die Datei und schlägt vor, sie direkt zu importieren oder zuerst die Zuordnung der Spalten zu prüfen. Für eine andere Bank erstellen Sie Ihre eigene Vorlage im Editor der Importvorlagen (Menü **Werkzeuge**): Die Vorschau wird in Echtzeit aktualisiert.

- **Duplikate** werden erkannt: Ein bereits identisch vorhandener Vorgang wird nicht zweimal importiert.
- Die **Salden** des Auszugs werden geprüft. Passt eine Zeile nicht zur vorherigen oder stimmt der Saldo des Auszugs nicht mit dem des Journals überein, warnt ASB€L Sie: Wahrscheinlich fehlt ein Vorgang oder er ist doppelt vorhanden.

Die betroffenen Einträge werden im Journal **rot** markiert. Verwenden Sie **Zu prüfen** (Menü **Prüfungen**), um zum nächsten zu springen, und dann **Als geprüft**, um die Markierung zu entfernen, sobald die Abweichung geklärt ist.

![Der Editor der Importvorlagen für Banken](images/de/import_presets.png)

## Suchen und filtern

Mit **Suche und Filter** (Strg+F) suchen Sie nach Stichwort, Zeitraum, Art des Eintrags, Betrag, Motiv oder Unterkategorie. Das Ergebnis kann als PDF exportiert werden.

![Suche und Filter im Journal](images/de/journal_search.png)

## Die Werkzeuge des Journals

Das Menü **Werkzeuge** bündelt:

- die **Importvorlagen** für Banken;
- die **Motive und Kategorien**: Ihre eigenen Listen, die Sie als in allen Geschäftsjahren wiederverwendbare Vorlagen speichern können;
- die chronologische **Neunummerierung**, die die laufenden Nummern in die Reihenfolge der Daten bringt (die Belege folgen);
- den **Anfangssaldo** von Bank und Kasse zum 1. Januar. Diese Änderung ist heikel: Der Saldo fließt in die Anlagen 7 und 8 und in die Prüfung der importierten Auszüge ein.

![Die Verwaltung der Motive und Kategorien](images/de/reasons_categories.png)

# Mitglieder und Beiträge

Dieses Modul führt das offizielle Register der Mitglieder.

![Das Mitgliederregister](images/de/members.png)

- **Mitglied Hinzufügen**, **Mitglied Bearbeiten**, **Mitglied Löschen**: Die Karte enthält den Namen, die Eigenschaft (ordentliches Mitglied, Verwalter, Vorsitzender, Schatzmeister, Schriftführer, beitretendes Mitglied oder Ehrenmitglied), die Kontaktdaten, das Aufnahmedatum, den Betrag und den Status des Beitrags.
- **Beitragsaufruf**: öffnet in Ihrem E-Mail-Programm eine vorausgefüllte E-Mail für das ausgewählte Mitglied, mit dem Betrag, der IBAN und einer **strukturierten Mitteilung**, die diesem Mitglied eigen ist. Zahlt das Mitglied mit dieser Mitteilung, wird seine Zahlung beim Import des Kontoauszugs automatisch erkannt. Der Betrag des Beitrags muss über 0 € liegen und das Mitglied muss eine E-Mail-Adresse haben.
- **Mitgliederregister**: erstellt das offizielle Register als PDF.
- **Kontakte Exportieren**: exportiert die Liste im CSV-Format.

![Die Karte eines Mitglieds](images/de/member_form.png)

Wenn Sie einen Verwalter oder ein ordentliches Mitglied löschen, schlägt ASB€L vor, eine Erinnerung im Fristenkalender hinzuzufügen: Die Veröffentlichung im Belgischen Staatsblatt und die Aktualisierung des UBO-Registers sind nämlich verpflichtend.

# Aktionen

Eine Aktion organisiert einen Verkauf mit **Bestellscheinen**, Zahlung per Überweisung und automatischem Abgleich.

![Das Modul Aktionen](images/de/campaigns.png)

## Eine Aktion starten

Klicken Sie auf **Aktion starten** und folgen Sie dem Assistenten:

1. der Name der Aktion und ihre buchhalterische Unterkategorie;
2. die CSV-Datei der Teilnehmer;
3. der Katalog der Produkte und ihre Preise;
4. das Layout des Scheins (drei Vorlagen, mit einem erläuternden Schema);
5. Ihr PDF-Hintergrund, von Ihnen erstellt.

ASB€L erstellt ein PDF mit einem Schein pro Teilnehmer. Jeder Schein trägt eine eindeutige **strukturierte Mitteilung** und einen **SEPA-QR-Zahlungscode**.

![Der Assistent zum Starten einer Aktion](images/de/campaign_wizard.png)

![Modell 1: zwei Scheine pro A4-Seite im Querformat](images/de/layout_model_1.png)

![Modell 2: ein linker und ein rechter Bereich](images/de/layout_model_2.png)

![Modell 3: ein Schein pro A4-Seite](images/de/layout_model_3.png)

## Die Bestellungen verfolgen

- Der Filter zeigt die aktiven, abgeschlossenen oder alle Aktionen.
- Doppelklicken Sie auf eine Bestellung, um sie zu ändern: Schein zurückgegeben oder nicht, Mengen, Zahlungsstatus.
- **Schein hinzufügen** legt einen zusätzlichen Schein in einer laufenden Aktion an, zum Beispiel bei einem Versäumnis. Ohne Mengen erhalten Sie einen leeren Schein zum Drucken. Mit einer Bestellung wird der QR-Code für die Zahlung angezeigt und Sie können ein Zahlungsblatt als PDF speichern.
- **Zahlungen Abgleichen** verknüpft die ins Journal importierten Überweisungen dank der strukturierten Mitteilung mit den Bestellungen. Eine Zahlung, deren Betrag von der Bestellung abweicht, erhält den Status **Betrag zu prüfen**.
- **Lieferantenübersicht** summiert die zu bestellenden Mengen und listet die bezahlten Scheine auf.
- **Aktion Abschließen** erstellt eine Bilanz als PDF, die als Beleg den betroffenen Einträgen zugeordnet wird. Sind Bestellungen nicht beglichen, warnt ASB€L Sie.
- **Aktion löschen** löscht eine Bestellung oder eine ganze Aktion.

![Die Änderung einer Bestellung](images/de/order_edit.png)

![Der QR-Code für die Zahlung einer Bestellung](images/de/payment_qr.png)

## Auf einem anderen Gerät erfassen

**Mobiler Export** erstellt eine `.pasbel`-Datei mit den laufenden Aktionen und der Kassensitzung. Öffnen Sie sie mit **Öffnen** auf einem anderen Gerät: Dort sind nur die Aktionen und die Kasse verfügbar. Bei der Rückkehr führt **Mobiler Import** die Datei mit dem Geschäftsjahr zusammen. Sie muss dasselbe Geschäftsjahr betreffen. Die auf dem anderen Gerät erzeugten Zahlungsreferenzen können nicht mit denen des Haupt-Geschäftsjahres kollidieren.

# Kasse

Die Kasse dient dazu, die Verkäufe einer Veranstaltung zu kassieren und danach die Kasse abzuschließen.

![Das Modul Kasse](images/de/counter.png)

## Die Kasse öffnen

Klicken Sie auf **Kasse Öffnen**, geben Sie die Veranstaltung und den Anfangsbestand an und wählen Sie dann eine Formel:

- **Formel A, Tickets und Getränkestand**: bis zu drei bei der Eröffnung festgelegte Ticketwerte. Sie geben die Anzahl der verkauften Tickets an, der Betrag wird automatisch berechnet. Zahlung bar oder per SEPA-QR-Code.
- **Formel B, Produkte und Markt**: ein Katalog von Produkten (Name und Preis), den Sie selbst zusammenstellen, ein Warenkorb und eine automatisch berechnete Summe. Zahlung bar, per SEPA-QR-Code oder mit Karte.

Um die Konfiguration einer geöffneten Sitzung zu ändern, gehen Sie zurück zu **Kasse Öffnen** und dann **Sitzung ändern**.

![Die Konfiguration der Kasse](images/de/counter_config.png)

## Kassieren

**Direkteinzahlung** öffnet den Verkaufsbildschirm der gewählten Formel. Bei einer Zahlung per QR scannt der Kunde den Code und Sie bestätigen mit **Zahlung erhalten**.

![Der Verkauf mit Tickets (Formel A)](images/de/counter_sale_tickets.png)

![Der Verkauf von Produkten (Formel B)](images/de/counter_sale_products.png)

## Die Kasse abschließen

**Kassenabschluss**: Erfassen Sie die Zählung der Scheine und Münzen. ASB€L berechnet die Netto-Bareinnahme und die elektronische Einnahme und erstellt dann ein **Kassenblatt** als PDF, das als Beleg dient. Der Abschluss erfolgt nicht in einer mobilen Datei: Führen Sie sie zuerst mit dem Haupt-Geschäftsjahr zusammen.

![Die Kassenzählung beim Abschluss](images/de/counter_close.png)

## Mit dem Journal abgleichen

Der Abschluss erfolgt am Tag der Veranstaltung. Später, sobald die Bankvorgänge ins Journal importiert sind, verknüpft **Zahlungen Abgleichen**:

- die QR-Zahlungen, über ihre strukturierte Mitteilung;
- die Einzahlung des Bargelds und der Kartenzahlungen, über ihren genauen Betrag.

Das Kassenblatt wird den Einträgen beigefügt, die keinen Beleg hatten. Haben mehrere Einträge denselben Betrag, erfolgt kein Abgleich: Fügen Sie das Blatt dann von Hand dem richtigen Eintrag bei.

**Löschen** entfernt eine Verkaufszeile oder setzt die gesamte Sitzung zurück.

# Steuern und Rechner

Dieses Modul bündelt Werkzeuge für die gesetzliche Kontrolle:

- **MwSt.-Befreiung**: prüft, ob der Umsatz des Geschäftsjahres unter der Schwelle von 25 000 € der Befreiungsregelung für Kleinunternehmen bleibt.
- **Vermögenssteuer**: simuliert die jährliche Steuer auf das Vermögen (IPM) auf Grundlage des Nettovermögens der Vereinigung.
- **Anlagevermögen**: führt das Register der abschreibbaren Güter. Jedes Gut wird linear und monatsanteilig abgeschrieben; der Restwert zum 31. Dezember fließt in Anlage 7 ein. Der Kauf des Guts muss auch als Ausgabe im Journal erfasst werden.

Die Leitfaden-Schaltflächen jedes Rechners erklären die anwendbare Regel.

![Das Modul Steuern und Rechner](images/de/regulatory_tools.png)

![Der Rechner der MwSt.-Befreiung](images/de/vat_calculator.png)

![Das Anlagenregister](images/de/fixed_assets.png)

# Governance und GV

Dieses Modul bereitet Ihre Versammlungen vor und bewahrt ihre Protokolle auf.

![Das Modul Governance und GV](images/de/governance.png)

- **Einladung GV**: Wählen Sie die Art der Sitzung (ordentliche oder außerordentliche Generalversammlung, Verwaltungsrat, Büro), das Datum, die Uhrzeit, den Ort und die Tagesordnung. In Ihrem E-Mail-Programm wird eine Einladungs-E-Mail für alle Mitglieder mit E-Mail-Adresse vorbereitet, als Blindkopie, und die Einladung wird gespeichert. ASB€L warnt Sie, wenn die Einladungsfrist zu kurz ist.
- **Stimmregeln**: Mehrheit und Quorum für jede Art von Punkt (Genehmigung der Konten, Entlastung, Haushaltsplan, Ernennungen, Satzung, Zweck, Auflösung...). Die vorgeschlagenen Werte sind unverbindlich: Passen Sie sie an Ihre Satzung an.
- **GV-Protokoll**: ausgehend von einer gespeicherten Einladung. Sie erfassen die Anwesenheit (mit Bevollmächtigten), die Stimmen zu jedem Punkt (dafür, dagegen, Enthaltungen), den Schluss und die Anlagen. Das Ergebnis jedes Punkts wird nach den Stimmregeln berechnet. ASB€L erstellt das Protokoll als PDF und archiviert es mit dem Akt.
- **Gesetzl. Kalender**: der Kalender der Formalitäten (Versammlung, Hinterlegung der Konten, MwSt., IPM, UBO). Doppelklicken Sie auf eine Zeile, um ihren Status zu ändern (zu erledigen, erledigt, befreit), oder fügen Sie eigene Fristen hinzu.

![Die Einladung zu einer Versammlung](images/de/convocation.png)

![Die Stimm- und Quorumregeln](images/de/voting_rules.png)

![Das Verfassen eines Protokolls](images/de/minutes.png)

![Der Kalender der gesetzlichen Fristen](images/de/deadlines.png)

Das Verfahren zur Veröffentlichung im Belgischen Staatsblatt (JustAct) und die jährliche Bestätigung des UBO-Registers sind in den Leitfäden der Hilfe beschrieben (Schaltfläche **Hilfe**).

# Dokumente und Archiv

Dieses Modul bewahrt im Geschäftsjahr die Belege und die offiziellen Dokumente auf, nach Kategorien geordnet.

![Das Modul Dokumente und Archiv](images/de/documents.png)

- **Dokument Anhängen**: Wählen Sie eine Datei (oder ziehen Sie sie in die Tabelle), ihre Kategorie und eine Notiz.
- **Kategorien Verwalten**: Die Standardkategorien sind die Belege, die Satzung und das Staatsblatt, die Kontoauszüge, die Mitglieder und Beiträge, die Berichte und Anlagen sowie die sonstigen Dokumente. Sie können eigene hinzufügen, umbenennen oder löschen (eine Kategorie, die Dokumente enthält, kann nicht gelöscht werden).
- **Ersetzen**: ersetzt den Inhalt eines Dokuments unter Beibehaltung seines Namens und seiner Verknüpfungen mit dem Journal. Die neue Datei muss dieselbe Endung haben.
- **Löschen**: entfernt ein Dokument endgültig. Ein Dokument, das einem Journaleintrag zugeordnet ist, kann nicht gelöscht werden: Ersetzen Sie es.
- **Jahr speichern**: speichert das Geschäftsjahr in seiner `.asbel`-Datei.
- **Cloud-Sicherung**: erstellt eine externe Kopie des Geschäftsjahres, **mit einem Passwort verschlüsselt** Ihrer Wahl, die Sie auf einem Datenträger Ihrer Wahl ablegen können. **Bewahren Sie dieses Passwort auf**: Ohne es ist die Sicherung endgültig nicht wiederherstellbar. Zum Wiederherstellen öffnen Sie sie mit **Öffnen**.

![Die Ablage eines Dokuments in einer Kategorie](images/de/document_classify.png)

![Die Verwaltung der Dokumentkategorien](images/de/document_categories.png)

## Erinnerung an die Kontoauszüge

Kontoauszüge sind in der Buchhaltung verpflichtend. ASB€L erinnert Sie an die Monate, deren Auszüge noch nicht bestätigt sind. Archivieren Sie die fehlenden Auszüge und klicken Sie dann auf **Alles in Ordnung**, um den Zeitraum zu bestätigen.

![Die Erinnerung an die Kontoauszüge](images/de/statements_reminder.png)

# PDF Berichte

Dieses Modul erstellt die Dokumente, die der Generalversammlung vorzulegen und bei der Kanzlei zu hinterlegen sind:

- **Journal PDF**: die gesamte Chronologie des Geschäftsjahres, im A4-Querformat;
- **Anlage 8 PDF**: die Erfolgsrechnung, mit den Einnahmen und Ausgaben je Konto;
- **Anlage 7 PDF**: die Vermögensaufstellung, mit den Guthaben bei Bank und in der Kasse, den Forderungen, den Verbindlichkeiten und dem Vortrag;
- **Haushalt PDF**: der Haushaltsplan, nachdem Sie ihn mit **Haushalt erfassen** eingegeben haben.

Die Spalte **Druckstatus** zeigt an, ob ein Bericht aktuell ist oder nach einer Änderung des Journals **Neu erstellen** werden muss. Der Inhalt der PDFs folgt der in den Einstellungen gewählten Sprache.

![Das Modul PDF Berichte](images/de/reports.png)

![Die Erfassung des Haushaltsplans](images/de/budget.png)

# Einstellungen

Diese Einstellungen gelten für Ihren Computer.

- **Sprache**: Französisch, Niederländisch, Deutsch oder Englisch. Danach erstellte Standardtexte folgen der gewählten Sprache.
- **Visuelles Thema**: hell, dunkel oder hohe Lesbarkeit (verstärkter Kontrast).
- **Schriftgröße**: normal, groß oder sehr groß.
- **Anzeigedichte**: komfortabel oder kompakt.
- **Fristerinnerungen**: zeigt beim Öffnen eines Geschäftsjahres die überfälligen gesetzlichen Formalitäten an.
- **Tastenkürzel (F1)**: zeigt die Liste der Tastaturkürzel an.

![Die Einstellungen und das Thema](images/de/settings.png)

# Bewährte Vorgehensweisen

- **Speichern Sie oft** (Strg+S) und erstellen Sie regelmäßig eine **Cloud-Sicherung**, auf einem anderen Datenträger als Ihrem Computer.
- **Fügen Sie jedem Eintrag einen Beleg bei**, bei der Erfassung oder per Drag and Drop.
- **Importieren Sie Ihre Kontoauszüge jeden Monat** und prüfen Sie die gemeldeten Saldoabweichungen.
- **Frieren Sie das Geschäftsjahr ein**, sobald die Konten genehmigt sind.
- **Notieren Sie das Passwort** der Sicherung an einem sicheren Ort.

# Fehlerbehebung

**Eine Meldung weist darauf hin, dass ein Geschäftsjahr erforderlich ist.**
Die Aktion erfordert ein geöffnetes Geschäftsjahr. Klicken Sie auf **Öffnen** oder **Neu**.

**Eine Meldung weist darauf hin, dass das Geschäftsjahr eingefroren ist.**
Das Geschäftsjahr ist schreibgeschützt. Tauen Sie es mit dem Eintrag **Jahr eingefroren** im Menü **Datei** auf, nehmen Sie Ihre Änderung vor und frieren Sie es danach wieder ein.

**Eine Datei lässt sich nicht öffnen, oder ASB€L meldet beschädigte Dateien.**
ASB€L öffnet keinen zweifelhaften Container, um nichts zu verlieren. Gibt es neben der Datei eine `.bak`-Datei, benennen Sie sie in `.asbel` um und öffnen Sie sie.

**Eine Datei verwendet eine unbekannte Formatversion.**
Sie wurde mit einer neueren Version von ASB€L erstellt. Installieren Sie die neueste Version.

**Das Passwort einer Sicherung wird abgelehnt.**
Prüfen Sie Groß- und Kleinschreibung sowie die Ziffern. Die Meldung ist dieselbe, wenn die Datei beschädigt ist. Ohne das richtige Passwort kann die Sicherung nicht wiederhergestellt werden.

**Die E-Mail mit dem Beitragsaufruf oder der Einladung öffnet sich nicht.**
ASB€L verwendet Ihr Standard-E-Mail-Programm. Es muss eingerichtet sein. Eine Einladung wird nur gespeichert, wenn die E-Mail geöffnet werden konnte.

**Eine Zahlung wird nicht automatisch erkannt.**
Die Überweisung muss die strukturierte Mitteilung des Scheins oder des Beitragsaufrufs tragen und ins Journal importiert sein. Weicht der Betrag ab, erhält die Bestellung den Status **Betrag zu prüfen**: Prüfen Sie sie von Hand.

**Im Journal stehen Einträge in Rot.**
Der Saldo des Kontoauszugs passt nicht zu dem des Journals. Suchen Sie einen fehlenden oder doppelten Vorgang und verwenden Sie dann **Als geprüft**.

**Ein Modul ist nicht verfügbar.**
Sie haben eine mobile `.pasbel`-Datei geöffnet: Dort sind nur die Aktionen und die Kasse verfügbar. Öffnen Sie das vollständige Geschäftsjahr für die anderen Module.

# Tastaturkürzel

| Kürzel | Aktion |
|---|---|
| Strg+N | Ein neues Element im aktiven Modul anlegen oder erfassen |
| Strg+F | Im Journal suchen und filtern |
| Strg+S | Das Geschäftsjahr speichern |
| Strg+O | Ein Geschäftsjahr öffnen |
| Strg+Umschalt+N | Ein neues Geschäftsjahr anlegen |
| F1 oder Strg+H | Die Hilfe öffnen |
| Strg+1 bis Strg+0 | Direkt zu einem der zehn Module wechseln |

![Die Liste der Tastaturkürzel](images/de/shortcuts.png)
