---
title: "ASB€L — Handleiding"
subtitle: "Boekhouding en vereenvoudigd beheer voor Belgische nano-VZW's"
author: "Hervé Mathy"
lang: nl
toc-title: "Inhoud"
---

# Voorstelling

ASB€L is software voor vereenvoudigde boekhouding en beheer voor kleine Belgische verenigingen (nano-VZW's). Het werkt **volledig offline**: uw gegevens blijven op uw computer en er wordt geen externe server gebruikt. Het is vrije software, verspreid onder de GNU GPL-licentie versie 3 of hoger.

## Wat u ermee kunt doen

- het **dagboek** van ontvangsten en uitgaven bijhouden, met hun bewijsstukken;
- uw bankuittreksels importeren en saldoverschillen opsporen;
- het register van de **leden** en de opvolging van de bijdragen beheren;
- **campagnes** voor verkoop organiseren, met bestelbonnen en QR-betaalcode;
- een **kassa** bijhouden tijdens een evenement (bar, markt, stand);
- de algemene vergaderingen voorbereiden: oproepingen, stemregels, notulen;
- uw wettelijke deadlines en fiscale verplichtingen opvolgen;
- de officiële documenten als PDF opmaken: dagboek, bijlagen 7 en 8, begroting.

## Hoe uw gegevens worden bewaard

Elk boekjaar wordt opgeslagen in één enkel bestand met de extensie `.asbel`, een **boekjaar** genoemd. Het bevat de inschrijvingen, de leden, de bewijsstukken, het bestuur, enz. U kunt het kopiëren, archiveren of back-uppen zoals elk ander bestand.

Uw voorkeuren (taal, thema, lettergrootte) gelden voor uw computer en voor alle boekjaren.

Een tweede soort bestand, het **mobiele bestand** (`.pasbel`), is een afgeslankte versie van het boekjaar, beperkt tot de campagnes en de kassa. Het dient om bestellingen of verkopen in te voeren op een ander toestel (zie de hoofdstukken Campagnes en Kassa).

## De talen

ASB€L bestaat in het Frans, Nederlands, Duits en Engels. Het acroniem van de vereniging past zich aan de taal aan: ASBL, VZW, WBO of NPO.

# Aan de slag

## Een nieuw boekjaar aanmaken

Klik op **Nieuw** (Ctrl+Shift+N). Een wizard begeleidt u:

1. **Het jaar** van het nieuwe boekjaar.
2. **De startwijze**: de gegevens van een vorig boekjaar overnemen (aanbevolen) of een volledig leeg boekjaar starten.
3. **De beginsaldi** van de bank en de kas op 1 januari.
4. **De over te dragen elementen**: gegevens van de vereniging, overdracht, ledenregister, sjablonen en notulen van het bestuur, register van de vaste activa, aangepaste sjablonen voor bankimport.
5. **De startlijst van redenen** (overname van het vorige boekjaar, standaardredenen of een van uw sjablonen).
6. **De bijlagen** van het vorige boekjaar die u wilt importeren en een voor een aanvinkt.

Klik daarna op **Boekjaar aanmaken** en kies waar het `.asbel`-bestand wordt opgeslagen.

![De wizard voor het aanmaken van een nieuw boekjaar](images/nl/new_fiscal_year.png)

## Een bestaand boekjaar openen

Klik op **Openen** (Ctrl+O) en kies een `.asbel`-bestand. Is het bestand een versleutelde back-up, dan vraagt ASB€L om het wachtwoord.

![Vraag naar het wachtwoord van een versleutelde back-up](images/nl/password_open.png)

Gebruikt u een functie zonder geopend boekjaar, dan stelt ASB€L voor er een te openen of aan te maken.

## De identiteit van de vereniging invullen

Met de knop **Identiteit** vult u de naam, het ondernemingsnummer (KBO), het IBAN en het doel van de vereniging in. Deze gegevens staan op bijlage 8, op de ontvangstbewijzen en op de officiële documenten van het boekjaar.

![De gegevens van de vereniging](images/nl/identity.png)

## Het hoofdscherm

- **Bovenaan**: het menu **Bestand** (aanmaken, openen, opslaan, exporteren, het boekjaar bevriezen of ontdooien), de knoppen **Identiteit** en **Hulp**, en de status van het boekjaar (jaar, bestand, status).
- **Links**: de zijbalk met de tien modules. U kunt ze met de daarvoor bestemde knop tot pictogrammen verkleinen.
- **In het midden**: de geselecteerde module.

De modules openen ook met het toetsenbord: Ctrl+1 tot Ctrl+0 (zie de lijst van de sneltoetsen achteraan in de handleiding).

De knop **Hulp** (F1) opent de gidsen die in de software zijn ingebouwd. Met de knop **Handleiding** opent u deze handleiding in uw browser, in de taal van de interface.

![Het hulpvenster en zijn gidsen](images/nl/help.png)

## Opslaan, exporteren, bevriezen

- **Opslaan** (Ctrl+S) schrijft het boekjaar weg in zijn `.asbel`-bestand. Het boekjaar wordt ook automatisch opgeslagen wanneer u de applicatie sluit. Voordat een bestand wordt overschreven, bewaart ASB€L de vorige versie in een `.bak`-kopie.
- **Exporteren** slaat het boekjaar onder een andere naam of op een andere locatie op.
- **Bevriezen**: zodra de rekeningen door de algemene vergadering zijn goedgekeurd, kiest u de optie **Boekjaar actief** in het menu **Bestand**: ze wordt **Boekjaar bevroren**. Het boekjaar is dan alleen-lezen: geen enkele onbedoelde wijziging is mogelijk. Om het opnieuw te wijzigen, ontdooit u het met dezelfde optie.

# Dashboard

Het dashboard vat het actieve boekjaar samen:

- de kaarten **Bankrekening**, **Kasgeld** en **Totale Kas/Bank**, met het nettoresultaat van het boekjaar;
- de **Eerstvolgende Deadline**, met het aantal formaliteiten met achterstand;
- de **laatste inschrijvingen** van het dagboek;
- een snelkoppeling om een **bankuittreksel te importeren** (CSV- of TXT-bestand van uw bank).

![Het hoofdscherm en het dashboard](images/nl/dashboard.png)

# Ontvangsten en Uitgaven

Het dagboek is het hart van de vereenvoudigde boekhouding: elke ontvangst of uitgave wordt geregistreerd met haar datum, tegenpartij, reden, subcategorie, bedrag, rekening (bank of kas) en rekening van het rekeningstelsel (PCMN).

![Het dagboek](images/nl/journal.png)

## Een inschrijving invoeren

Klik op **Invoer kas/bank** (Ctrl+N). De gekozen **reden** past de lijst van **subcategorieën** aan en stelt een rekening van het rekeningstelsel voor. U kunt een **bewijsstuk** toevoegen: factuur, ontvangstbewijs, uittreksel...

![Het invoerformulier van een inschrijving](images/nl/journal_entry.png)

Om een inschrijving te wijzigen of te verwijderen, selecteert u haar rij in de tabel en klikt u op **Boeking bewerken** of **Boeking verwijderen**. Had de verwijderde inschrijving een bewijsstuk dat geen enkele andere inschrijving gebruikt, dan wordt dat stuk samen met haar verwijderd (ASB€L meldt het u vooraf).

## Een bewijsstuk toevoegen

Elke inschrijving moet overeenstemmen met een stuk. Sleep een bestand op de rij van de inschrijving, of gebruik **Bestaand stuk** in het formulier om een reeds in het boekjaar gearchiveerd stuk te koppelen. Het menu **Controles** en zijn optie **Ontbrekende stukken** tonen de inschrijvingen zonder stuk.

![De lijst van de inschrijvingen zonder bewijsstuk](images/nl/missing_documents.png)

## Een bankuittreksel importeren

Klik op **Import uittreksel** en kies het CSV-bestand dat u bij uw bank hebt gedownload. Voor de gangbare banken (Beobank, Belfius, BNP Paribas Fortis, KBC/CBC, ING, Argenta) herkent ASB€L het bestand en stelt het voor het rechtstreeks te importeren of eerst de koppeling van de kolommen te controleren. Voor een andere bank maakt u uw eigen sjabloon in de editor van de importsjablonen (menu **Hulpmiddelen**): het voorbeeld wordt in real time bijgewerkt.

- **Dubbels** worden opgespoord: een verrichting die al identiek aanwezig is, wordt niet twee keer geïmporteerd.
- De **saldi** van het uittreksel worden gecontroleerd. Sluit een rij niet aan op de vorige, of komt het saldo van het uittreksel niet overeen met dat van het dagboek, dan waarschuwt ASB€L u: waarschijnlijk ontbreekt een verrichting of staat er een dubbel.

De betrokken inschrijvingen worden in het dagboek **rood** gemarkeerd. Gebruik **Te controleren** (menu **Controles**) om naar de volgende te gaan en daarna **Als gecontroleerd** om de markering te verwijderen zodra het verschil is verklaard.

![De editor van de importsjablonen voor banken](images/nl/import_presets.png)

## Zoeken en filteren

Met **Zoeken en Filters** (Ctrl+F) zoekt u op trefwoord, periode, soort inschrijving, bedrag, reden of subcategorie. Het resultaat kan als PDF worden geëxporteerd.

![Zoeken en filters in het dagboek](images/nl/journal_search.png)

## De hulpmiddelen van het dagboek

Het menu **Hulpmiddelen** bundelt:

- de **importsjablonen** voor banken;
- de **redenen en categorieën**: uw eigen lijsten, die u als herbruikbare sjablonen in alle boekjaren kunt opslaan;
- de chronologische **hernummering**, die de volgnummers in de volgorde van de data zet (de stukken volgen mee);
- het **beginsaldo** van de bank en de kas op 1 januari. Deze wijziging is gevoelig: het saldo voedt bijlagen 7 en 8 en de controle van de geïmporteerde uittreksels.

![Het beheer van de redenen en categorieën](images/nl/reasons_categories.png)

# Leden en Bijdragen

Deze module houdt het officiële register van de leden bij.

![Het ledenregister](images/nl/members.png)

- **Lid Toevoegen**, **Lid Bewerken**, **Lid Verwijderen**: de fiche bevat de naam, de hoedanigheid (werkend lid, bestuurder, voorzitter, penningmeester, secretaris, toegetreden lid of erelid), de contactgegevens, de datum van toelating, het bedrag en de status van de bijdrage.
- **Bijdrageverzoek**: opent in uw e-mailprogramma een vooraf ingevulde e-mail voor het geselecteerde lid, met het bedrag, het IBAN en een **gestructureerde mededeling** die eigen is aan dat lid. Betaalt het lid met die mededeling, dan wordt zijn betaling bij de import van het bankuittreksel automatisch herkend. Het bedrag van de bijdrage moet hoger zijn dan 0 € en het lid moet een e-mailadres hebben.
- **Ledenregister**: genereert het officiële register als PDF.
- **Contacten Exporteren**: exporteert de lijst in CSV-formaat.

![De fiche van een lid](images/nl/member_form.png)

Wanneer u een bestuurder of een werkend lid verwijdert, stelt ASB€L voor een herinnering aan de kalender toe te voegen: de publicatie in het Belgisch Staatsblad en de bijwerking van het UBO-register zijn immers verplicht.

# Campagnes

Een campagne organiseert een verkoop met **bestelbonnen**, betaling per overschrijving en automatische afstemming.

![De module Campagnes](images/nl/campaigns.png)

## Een campagne starten

Klik op **Campagne starten** en volg de wizard:

1. de naam van de campagne en haar boekhoudkundige subcategorie;
2. het CSV-bestand van de deelnemers;
3. de catalogus van de producten en hun prijzen;
4. de opmaak van de bon (drie sjablonen, met een verklarend schema);
5. uw PDF-achtergrond, door uzelf gemaakt.

ASB€L genereert een PDF met een bon per deelnemer. Elke bon draagt een unieke **gestructureerde mededeling** en een **SEPA-QR-betaalcode**.

![De wizard voor het starten van een campagne](images/nl/campaign_wizard.png)

![Model 1: twee bonnen per A4-pagina liggend](images/nl/layout_model_1.png)

![Model 2: een linker- en een rechterzone](images/nl/layout_model_2.png)

![Model 3: een bon per A4-pagina](images/nl/layout_model_3.png)

## De bestellingen opvolgen

- De filter toont de actieve, afgesloten of alle campagnes.
- Dubbelklik op een bestelling om ze te wijzigen: bon terugbezorgd of niet, hoeveelheden, status van de betaling.
- **Bon toevoegen** maakt een extra bon aan in een lopende campagne, bijvoorbeeld voor een vergetelheid. Zonder hoeveelheden krijgt u een lege bon om af te drukken. Met een bestelling wordt de QR-code voor de betaling getoond en kunt u een betalingsfiche als PDF opslaan.
- **Betalingen Afstemmen** koppelt de in het dagboek geïmporteerde overschrijvingen aan de bestellingen, dankzij de gestructureerde mededeling. Een betaling waarvan het bedrag verschilt van de bestelling krijgt de status **Bedrag te controleren**.
- **Besteloverzicht** telt de te bestellen hoeveelheden op en geeft de lijst van de betaalde bonnen.
- **Campagne Afsluiten** genereert een balans als PDF, als bewijsstuk gekoppeld aan de betrokken inschrijvingen. Zijn er bestellingen niet vereffend, dan waarschuwt ASB€L u.
- **Campagne verwijderen** verwijdert een bestelling of een hele campagne.

![De wijziging van een bestelling](images/nl/order_edit.png)

![De QR-code voor de betaling van een bestelling](images/nl/payment_qr.png)

## Invoeren op een ander toestel

**Mobiele Export** maakt een `.pasbel`-bestand aan met de lopende campagnes en de kassasessie. Open het met **Openen** op een ander toestel: alleen de campagnes en de kassa zijn daar beschikbaar. Bij terugkeer voegt **Mobiele Import** het bestand samen met het boekjaar. Het moet hetzelfde boekjaar betreffen. De betaalreferenties die op het andere toestel worden gegenereerd, kunnen niet in conflict komen met die van het hoofdboekjaar.

# Kassa

De kassa dient om de verkopen van een evenement te innen en daarna de kas af te sluiten.

![De module Kassa](images/nl/counter.png)

## De kassa openen

Klik op **Kassa Openen**, geef het evenement en het beginkasgeld op en kies dan een formule:

- **Formule A, tickets en drankstand**: tot drie ticketwaarden, bepaald bij de opening. U geeft het aantal verkochte tickets op, het bedrag wordt vanzelf berekend. Betaling in cash of met SEPA-QR-code.
- **Formule B, producten en markt**: een catalogus van producten (naam en prijs) die u zelf samenstelt, een winkelmandje en een automatisch berekend totaal. Betaling in cash, met SEPA-QR-code of met kaart.

Om de configuratie van een geopende sessie te wijzigen, gaat u terug naar **Kassa Openen** en dan **Sessie wijzigen**.

![De configuratie van de kassa](images/nl/counter_config.png)

## Innen

**Directe Ontvangst** opent het verkoopscherm van de gekozen formule. Bij een betaling met QR scant de klant de code en bevestigt u met **Betaling ontvangen**.

![De verkoop met tickets (formule A)](images/nl/counter_sale_tickets.png)

![De verkoop van producten (formule B)](images/nl/counter_sale_products.png)

## De kas afsluiten

**Kassa Afsluiten**: voer de telling van de biljetten en munten in. ASB€L berekent de netto ontvangst in cash en de elektronische ontvangst en genereert dan een **kasblad** als PDF, dat als bewijsstuk dient. De afsluiting gebeurt niet in een mobiel bestand: voeg het eerst samen met het hoofdboekjaar.

![De telling van de kas bij de afsluiting](images/nl/counter_close.png)

## Afstemmen met het dagboek

De afsluiting gebeurt op de dag van het evenement. Later, zodra de bankverrichtingen in het dagboek zijn geïmporteerd, koppelt **Betalingen Afstemmen**:

- de QR-betalingen, via hun gestructureerde mededeling;
- de storting van het cash geld en van de kaarten, via hun exacte bedrag.

Het kasblad wordt toegevoegd aan de inschrijvingen die geen stuk hadden. Hebben meerdere inschrijvingen hetzelfde bedrag, dan wordt er niet afgestemd: voeg het blad dan met de hand toe aan de juiste inschrijving.

**Verwijderen** verwijdert een verkooprij of herstelt de hele sessie.

# Fiscaliteit en Calculators

Deze module bundelt hulpmiddelen voor de wettelijke controle:

- **Btw-vrijstelling**: controleert of de omzet van het boekjaar onder de drempel van 25 000 € van de vrijstellingsregeling voor kleine ondernemingen blijft.
- **Vermogenstaks**: simuleert de jaarlijkse taks op het vermogen (RPB) op basis van het nettovermogen van de vereniging.
- **Vaste activa**: houdt het register van de afschrijfbare goederen bij. Elk goed wordt lineair afgeschreven, pro rata per maand; de restwaarde op 31 december voedt bijlage 7. De aankoop van het goed moet ook als uitgave in het dagboek worden ingevoerd.

De gidsknoppen van elke calculator leggen de toepasselijke regel uit.

![De module Fiscaliteit en Calculators](images/nl/regulatory_tools.png)

![De calculator van de btw-vrijstelling](images/nl/vat_calculator.png)

![Het register van de vaste activa](images/nl/fixed_assets.png)

# Bestuur en AV

Deze module bereidt uw vergaderingen voor en bewaart hun notulen.

![De module Bestuur en AV](images/nl/governance.png)

- **Oproeping AV**: kies de aard van de zitting (gewone of buitengewone algemene vergadering, raad van bestuur, bureau), de datum, het uur, de plaats en de agenda. In uw e-mailprogramma wordt een oproepingse-mail voorbereid voor alle leden die een e-mailadres hebben, in blinde kopie, en de oproeping wordt opgeslagen. ASB€L waarschuwt u als de oproepingstermijn te kort is.
- **Stemregels**: meerderheid en quorum voor elk soort punt (goedkeuring van de rekeningen, kwijting, begroting, benoemingen, statuten, doel, ontbinding...). De voorgestelde waarden zijn indicatief: pas ze aan uw statuten aan.
- **AV-notulen opstellen**: vanuit een opgeslagen oproeping. U geeft de aanwezigheden (met volmachthouders), de stemmen over elk punt (voor, tegen, onthoudingen), de afsluiting en de bijlagen op. Het resultaat van elk punt wordt berekend volgens de stemregels. ASB€L genereert de notulen als PDF en archiveert ze met de akte.
- **Wettelijke kalender**: de kalender van de formaliteiten (vergadering, neerlegging van de rekeningen, btw, RPB, UBO). Dubbelklik op een rij om haar status te wijzigen (uit te voeren, uitgevoerd, vrijgesteld), of voeg uw eigen deadlines toe.

![De oproeping van een vergadering](images/nl/convocation.png)

![De stem- en quorumregels](images/nl/voting_rules.png)

![Het opstellen van notulen](images/nl/minutes.png)

![De kalender van de wettelijke deadlines](images/nl/deadlines.png)

De procedure voor de publicatie in het Belgisch Staatsblad (JustAct) en de jaarlijkse bevestiging van het UBO-register worden beschreven in de gidsen van de hulp (knop **Hulp**).

# Documenten en Archief

Deze module bewaart in het boekjaar de stukken en de officiële documenten, ingedeeld per categorie.

![De module Documenten en Archief](images/nl/documents.png)

- **Document Toevoegen**: kies een bestand (of sleep het in de tabel), zijn categorie en een nota.
- **Categorieën Beheren**: de standaardcategorieën zijn de bewijsstukken, de statuten en het Staatsblad, de bankuittreksels, de leden en bijdragen, de rapporten en bijlagen, en de diverse documenten. U kunt er eigen categorieën aan toevoegen, ze hernoemen of verwijderen (een categorie die documenten bevat, kan niet worden verwijderd).
- **Vervangen**: vervangt de inhoud van een document met behoud van zijn naam en zijn koppelingen met het dagboek. Het nieuwe bestand moet dezelfde extensie hebben.
- **Verwijderen**: verwijdert een document definitief. Een document dat aan een inschrijving van het dagboek is gekoppeld, kan niet worden verwijderd: vervang het.
- **Boekjaar Opslaan**: slaat het boekjaar op in zijn `.asbel`-bestand.
- **Cloud Back-up**: maakt een externe kopie van het boekjaar, **versleuteld met een wachtwoord** naar keuze, die u op het medium van uw keuze kunt plaatsen. **Bewaar dit wachtwoord**: zonder is de back-up definitief onherstelbaar. Om ze te herstellen, opent u ze met **Openen**.

![De indeling van een document in een categorie](images/nl/document_classify.png)

![Het beheer van de documentcategorieën](images/nl/document_categories.png)

## Herinnering aan de bankuittreksels

Bankuittreksels zijn verplicht in de boekhouding. ASB€L herinnert u aan de maanden waarvan de uittreksels nog niet zijn bevestigd. Archiveer de ontbrekende uittreksels en klik dan op **Alles in orde** om de periode te bevestigen.

![De herinnering aan de bankuittreksels](images/nl/statements_reminder.png)

# PDF Rapporten

Deze module maakt de documenten op die aan de algemene vergadering worden voorgelegd en bij de griffie worden neergelegd:

- **Volledig Boek PDF**: de hele chronologie van het boekjaar, in A4 liggend;
- **Bijlage 8 PDF**: de resultatenrekening, met de ontvangsten en uitgaven per rekening;
- **Bijlage 7 PDF**: de staat van het vermogen, met de tegoeden op bank en in kas, de vorderingen, de schulden en de overdracht;
- **Begroting PDF**: de begroting, nadat u ze met **Begroting invoeren** hebt ingevoerd.

De kolom **Afdrukstatus** geeft aan of een rapport actueel is of **Opnieuw genereren** moet worden na een wijziging van het dagboek. De inhoud van de PDF's volgt de taal die in de instellingen is gekozen.

![De module PDF Rapporten](images/nl/reports.png)

![De invoer van de begroting](images/nl/budget.png)

# Instellingen

Deze voorkeuren gelden voor uw computer.

- **Taal**: Frans, Nederlands, Duits of Engels. De daarna aangemaakte standaardteksten volgen de gekozen taal.
- **Visueel Thema**: licht, donker of hoge leesbaarheid (versterkt contrast).
- **Lettergrootte**: normaal, groot of zeer groot.
- **Weergavedichtheid**: comfortabel of compact.
- **Deadlineherinneringen**: toont bij het openen van een boekjaar de wettelijke formaliteiten met achterstand.
- **Sneltoetsen (F1)**: toont de lijst van de sneltoetsen.

![De instellingen en het thema](images/nl/settings.png)

# Goede praktijken

- **Sla vaak op** (Ctrl+S) en maak regelmatig een **Cloud Back-up**, op een ander medium dan uw computer.
- **Voeg een bewijsstuk toe** aan elke inschrijving, bij de invoer of met slepen en neerzetten.
- **Importeer uw bankuittreksels elke maand** en controleer de gemelde saldoverschillen.
- **Bevries het boekjaar** zodra de rekeningen zijn goedgekeurd.
- **Noteer uw wachtwoord** van de back-up op een veilige plaats.

# Problemen oplossen

**Een bericht meldt dat een boekjaar vereist is.**
De actie vraagt een geopend boekjaar. Klik op **Openen** of **Nieuw**.

**Een bericht meldt dat het boekjaar bevroren is.**
Het boekjaar is alleen-lezen. Ontdooi het met de optie **Boekjaar bevroren** van het menu **Bestand**, voer uw wijziging door en bevries het daarna opnieuw.

**Een bestand opent niet, of ASB€L meldt beschadigde bestanden.**
ASB€L opent geen verdachte container, om niets te verliezen. Staat er naast het bestand een `.bak`-bestand, hernoem het dan naar `.asbel` en open het.

**Een bestand gebruikt een onbekende formaatversie.**
Het is aangemaakt met een recentere versie van ASB€L. Installeer de laatste versie.

**Het wachtwoord van een back-up wordt geweigerd.**
Controleer de hoofdletters en de cijfers. Het bericht is hetzelfde als het bestand beschadigd is. Zonder het juiste wachtwoord kan de back-up niet worden hersteld.

**De e-mail met het bijdrageverzoek of de oproeping opent niet.**
ASB€L gebruikt uw standaard e-mailprogramma. Het moet zijn ingesteld. Een oproeping wordt alleen opgeslagen als de e-mail kon worden geopend.

**Een betaling wordt niet automatisch herkend.**
De overschrijving moet de gestructureerde mededeling van de bon of van het bijdrageverzoek dragen en in het dagboek zijn geïmporteerd. Verschilt het bedrag, dan krijgt de bestelling de status **Bedrag te controleren**: controleer ze met de hand.

**Er staan inschrijvingen in het rood in het dagboek.**
Het saldo van het bankuittreksel sluit niet aan op dat van het dagboek. Zoek een ontbrekende of dubbele verrichting en gebruik daarna **Als gecontroleerd**.

**Een module is niet beschikbaar.**
U hebt een mobiel `.pasbel`-bestand geopend: alleen de campagnes en de kassa zijn daar beschikbaar. Open het volledige boekjaar voor de andere modules.

# Sneltoetsen

| Sneltoets | Actie |
|---|---|
| Ctrl+N | Een nieuw element aanmaken of invoeren in de actieve module |
| Ctrl+F | Zoeken en filteren in het dagboek |
| Ctrl+S | Het boekjaar opslaan |
| Ctrl+O | Een boekjaar openen |
| Ctrl+Shift+N | Een nieuw boekjaar aanmaken |
| F1 of Ctrl+H | De hulp openen |
| Ctrl+1 tot Ctrl+0 | Rechtstreeks naar een van de tien modules gaan |

![De lijst van de sneltoetsen](images/nl/shortcuts.png)
