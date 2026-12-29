"""
I18nManager — Centralized translation and internationalization manager (FR / NL / DE / EN)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.config import ConfigManager

SUPPORTED_LANGUAGES: dict[str, str] = {
    "fr": "Français (Belgique)",
    "nl": "Nederlands (België / VZW)",
    "de": "Deutsch (Belgien / WBO)",
    "en": "English (UK / International)",
}

ENTITY_ACRONYMS: dict[str, str] = {"fr": "ASBL", "nl": "VZW", "de": "WBO", "en": "NPO"}

ENTITY_FULL_NAMES: dict[str, str] = {
    "fr": "Association sans but lucratif",
    "nl": "Vereniging zonder winstoogmerk",
    "de": "Vereinigung ohne Gewinnzweck",
    "en": "Non-profit Organization",
}

TRANSLATIONS: dict[str, dict[str, str]] = {
    # Navigation Sidebar Concise Labels (Fits cleanly in 240px sidebar)
    "nav_dashboard": {"fr": "Tableau de Bord", "nl": "Dashboard", "de": "Dashboard", "en": "Dashboard"},
    "nav_journal": {"fr": "Livre-Journal", "nl": "Ontvangsten en Uitgaven", "de": "Journal", "en": "Journal"},
    "nav_campaigns": {"fr": "Campagnes", "nl": "Campagnes", "de": "Aktionen", "en": "Campaigns"},
    "nav_counter": {"fr": "Comptoir", "nl": "Kassa", "de": "Kasse", "en": "Counter"},
    "nav_members": {"fr": "Membres et Cotisations", "nl": "Leden en Bijdragen", "de": "Mitglieder und Beiträge", "en": "Members and Dues"},
    "nav_satellites": {"fr": "Fiscalité et Calculs", "nl": "Fiscaliteit en Calculators", "de": "Steuern und Rechner", "en": "Taxation and Calculators"},
    "nav_governance": {"fr": "Gouvernance et AG", "nl": "Bestuur en AV", "de": "Governance und GV", "en": "Governance and AG"},
    "nav_documents": {"fr": "Documents et Archives", "nl": "Documenten en Archief", "de": "Dokumente und Archiv", "en": "Documents and Archive"},
    "nav_reports": {"fr": "Rapports PDF", "nl": "PDF Rapporten", "de": "PDF Berichte", "en": "PDF Reports"},
    "nav_settings": {"fr": "Paramètres et Thème", "nl": "Instellingen", "de": "Einstellungen", "en": "Settings"},
    "modules": {"fr": "MODULES", "nl": "MODULES", "de": "MODULE", "en": "MODULES"},
    "expand_sidebar": {
        "fr": "Développer la barre latérale (avec libellés)",
        "nl": "Zijbalk uitvouwen",
        "de": "Seitenleiste ausklappen",
        "en": "Expand sidebar",
    },
    "collapse_sidebar": {
        "fr": "Réduire la barre latérale (icônes uniquement)",
        "nl": "Zijbalk invouwen",
        "de": "Seitenleiste einklappen",
        "en": "Collapse sidebar",
    },
    # Navigation & Views Titles
    "dashboard": {"fr": "Tableau de Bord Général", "nl": "Algemeen Dashboard", "de": "Gesamtdashboard", "en": "General Dashboard"},
    "journal": {
        "fr": "Livre-Journal des Recettes et Dépenses",
        "nl": "Ontvangsten- en Uitgavenboek",
        "de": "Einnahmen- und Ausgabenbuch",
        "en": "Income and Expense Journal",
    },
    "members": {
        "fr": "Membres et Registre des Cotisations",
        "nl": "Leden en Bijdragenregister",
        "de": "Mitglieder und Beitragsregister",
        "en": "Members and Dues Register",
    },
    "reports": {
        "fr": "Générateur de Rapports et Annexes PDF",
        "nl": "Rapporten- en Bijlagen-generator",
        "de": "Berichte- und Anlagen-Generator",
        "en": "PDF Reports and Annex Generator",
    },
    "governance": {
        "fr": "Gouvernance, AG et Formalités Légales",
        "nl": "Bestuur, AV en Wettelijke Formaliteiten",
        "de": "Governance, GV und Gesetzliche Formalitäten",
        "en": "Governance, AG and Legal Formalities",
    },
    "campaigns": {
        "fr": "Campagnes de Vente et Précommandes",
        "nl": "Verkoopcampagnes en Voorbestellingen",
        "de": "Verkaufsaktionen und Vorbestellungen",
        "en": "Sales Campaigns and Pre-orders",
    },
    "counter": {
        "fr": "Comptoir Caisse et Ventes Directes",
        "nl": "Kassa en Directe Verkoop",
        "de": "Kasse und Direktverkauf",
        "en": "Cash Counter and Direct Sales",
    },
    "documents": {
        "fr": "Archivage et Documents Officiels",
        "nl": "Archivering en Officiële Documenten",
        "de": "Archivierung und Offizielle Dokumente",
        "en": "Archiving and Official Documents",
    },
    "satellites": {"fr": "Calculateurs Réglementaires", "nl": "Wettelijke Calculators", "de": "Rechtliche Rechner", "en": "Regulatory Calculators"},
    "settings": {
        "fr": "Paramètres et Apparence Visuelle Globales",
        "nl": "Instellingen en Visuele Weergave",
        "de": "Einstellungen und Visuelle Erscheinung",
        "en": "Settings and Visual Appearance",
    },
    # Common Actions & Buttons
    "new": {"fr": "Nouveau", "nl": "Nieuw", "de": "Neu", "en": "New"},
    "open": {"fr": "Ouvrir", "nl": "Openen", "de": "Öffnen", "en": "Open"},
    "identity": {"fr": "Identité", "nl": "Identiteit", "de": "Identität", "en": "Identity"},
    "calendar": {"fr": "Échéancier", "nl": "Kalender", "de": "Kalender", "en": "Calendar"},
    "help": {"fr": "Aide", "nl": "Hulp", "de": "Hilfe", "en": "Help"},
    "save": {"fr": "Enregistrer", "nl": "Opslaan", "de": "Speichern", "en": "Save"},
    "cancel": {"fr": "Annuler", "nl": "Annuleren", "de": "Abbrechen", "en": "Cancel"},
    "close": {"fr": "Fermer", "nl": "Sluiten", "de": "Schließen", "en": "Close"},
    "delete": {"fr": "Supprimer", "nl": "Verwijderen", "de": "Löschen", "en": "Delete"},
    "edit": {"fr": "Modifier", "nl": "Bewerken", "de": "Bearbeiten", "en": "Edit"},
    "import": {"fr": "Importer", "nl": "Importeren", "de": "Importieren", "en": "Import"},
    "export": {"fr": "Exporter", "nl": "Exporteren", "de": "Exportieren", "en": "Export"},
    "apply": {"fr": "Appliquer", "nl": "Toepassen", "de": "Anwenden", "en": "Apply"},
    "search": {"fr": "Rechercher", "nl": "Zoeken", "de": "Suchen", "en": "Search"},
    "preview": {"fr": "Aperçu", "nl": "Voorbeeld", "de": "Vorschau", "en": "Preview"},
    "ok": {"fr": "OK", "nl": "OK", "de": "OK", "en": "OK"},
    "yes": {"fr": "Oui", "nl": "Ja", "de": "Ja", "en": "Yes"},
    "no": {"fr": "Non", "nl": "Nee", "de": "Nein", "en": "No"},
    "confirm": {"fr": "Confirmer", "nl": "Bevestigen", "de": "Bestätigen", "en": "Confirm"},
    "refresh": {"fr": "Rafraîchir", "nl": "Vernieuwen", "de": "Aktualisieren", "en": "Refresh"},
    "validate": {"fr": "Valider", "nl": "Valideren", "de": "Bestätigen", "en": "Validate"},
    # File picker (QFileDialog)
    "file_dialog_folder": {"fr": "Dossier :", "nl": "Map:", "de": "Ordner:", "en": "Folder:"},
    "file_dialog_name": {"fr": "Nom du fichier :", "nl": "Bestandsnaam:", "de": "Dateiname:", "en": "File name:"},
    "file_dialog_type": {"fr": "Type de fichier :", "nl": "Bestandstype:", "de": "Dateityp:", "en": "File type:"},
    "file_dialog_back": {"fr": "Dossier précédent", "nl": "Vorige map", "de": "Vorheriger Ordner", "en": "Previous folder"},
    "file_dialog_forward": {"fr": "Dossier suivant", "nl": "Volgende map", "de": "Nächster Ordner", "en": "Next folder"},
    "file_dialog_up": {
        "fr": "Dossier parent (remonter)",
        "nl": "Bovenliggende map",
        "de": "Übergeordneter Ordner",
        "en": "Parent folder",
    },
    "file_dialog_new_folder": {
        "fr": "Créer un nouveau dossier",
        "nl": "Nieuwe map maken",
        "de": "Neuen Ordner erstellen",
        "en": "Create new folder",
    },
    "file_dialog_list": {"fr": "Affichage en liste", "nl": "Lijstweergave", "de": "Listenansicht", "en": "List view"},
    "file_dialog_details": {"fr": "Affichage détaillé", "nl": "Gedetailleerde weergave", "de": "Detailansicht", "en": "Detailed view"},
    # Section Headers & Actions in Views
    "quick_actions": {"fr": "Actions Rapides :", "nl": "Snelle Acties:", "de": "Schnellaktionen:", "en": "Quick Actions:"},
    "bank_account": {"fr": "Compte Bancaire", "nl": "Bankrekening", "de": "Bankkonto", "en": "Bank Account"},
    "cash_account": {"fr": "Caisse Espèces", "nl": "Kasgeld", "de": "Barkasse", "en": "Cash Account"},
    "total_treasury": {"fr": "Trésorerie Totale", "nl": "Totale Kas/Bank", "de": "Gesamte Finanzmittel", "en": "Total Treasury"},
    "next_deadline": {"fr": "Prochaine Échéance", "nl": "Eerstvolgende Deadline", "de": "Nächste Fälligkeit", "en": "Next Deadline"},
    "recent_transactions": {
        "fr": "Dernières Écritures du Livre-Journal :",
        "nl": "Laatste Inschrijvingen in het Boek:",
        "de": "Letzte Journaleinträge:",
        "en": "Recent Journal Entries:",
    },
    "journal_operations": {
        "fr": "Encodage et Opérations du Journal :",
        "nl": "Invoer en Boekverwerking:",
        "de": "Erfassung und Journaloperationen:",
        "en": "Journal Operations and Entry:",
    },
    "entry_cash_bank": {"fr": "Saisie caisse/banque", "nl": "Invoer kas/bank", "de": "Kasse/Bank erfassen", "en": "Cash/bank entry"},
    "import_statement": {
        "fr": "Importer extrait",
        "nl": "Import uittreksel",
        "de": "Auszug importieren",
        "en": "Import statement",
    },
    "import_presets": {"fr": "Modèles d'import", "nl": "Importsjablonen", "de": "Importvorlagen", "en": "Import presets"},
    "motifs_and_categories": {
        "fr": "Motifs/catégories",
        "nl": "Redenen/categorieën",
        "de": "Motive/Kategorien",
        "en": "Reasons/categories",
    },
    "search_and_filters": {"fr": "Recherche et Filtres", "nl": "Zoeken en Filters", "de": "Suche und Filter", "en": "Search and Filters"},
    "missing_vouchers": {
        "fr": "Pièces manquantes",
        "nl": "Ontbrekende stukken",
        "de": "Fehlende Belege",
        "en": "Missing vouchers",
    },
    "renumber_journal": {"fr": "Renuméroter", "nl": "Hernummeren", "de": "Umnummerieren", "en": "Renumber"},
    "edit_transaction": {"fr": "Modifier écriture", "nl": "Boeking bewerken", "de": "Eintrag bearbeiten", "en": "Edit transaction"},
    "delete_transaction": {"fr": "Supprimer écriture", "nl": "Boeking verwijderen", "de": "Eintrag löschen", "en": "Delete transaction"},
    "quick_search_placeholder": {
        "fr": "Filtrer rapidement le journal par tiers, motif, montant, note...",
        "nl": "Snel filteren op tegenpartij, reden, bedrag, nota...",
        "de": "Schnellfiltern nach Partei, Motiv, Betrag, Notiz...",
        "en": "Quick filter by party, reason, amount, note...",
    },
    # Specific Action Buttons across Views
    "add_member": {"fr": "Ajouter un Membre", "nl": "Lid Toevoegen", "de": "Mitglied Hinzufügen", "en": "Add Member"},
    "edit_member": {"fr": "Modifier un Membre", "nl": "Lid Bewerken", "de": "Mitglied Bearbeiten", "en": "Edit Member"},
    "delete_member": {"fr": "Supprimer un Membre", "nl": "Lid Verwijderen", "de": "Mitglied Löschen", "en": "Delete Member"},
    "print_dues_call": {"fr": "Appel cotisation", "nl": "Bijdrageverzoek", "de": "Beitragsaufruf", "en": "Dues call"},
    "generate_member_register": {
        "fr": "Registre membres",
        "nl": "Ledenregister",
        "de": "Mitgliederregister",
        "en": "Member register",
    },
    "export_contacts": {"fr": "Export Contacts", "nl": "Contacten Exporteren", "de": "Kontakte Exportieren", "en": "Export Contacts"},
    "launch_campaign": {"fr": "Lancer campagne", "nl": "Campagne starten", "de": "Aktion starten", "en": "Launch campaign"},
    "reconcile_payments": {"fr": "Rapprocher Paiements", "nl": "Betalingen Afstemmen", "de": "Zahlungen Abgleichen", "en": "Reconcile Payments"},
    "supplier_summary": {"fr": "Synthèse fournisseur", "nl": "Besteloverzicht", "de": "Lieferantenübersicht", "en": "Supplier summary"},
    "close_campaign": {"fr": "Clôturer Campagne", "nl": "Campagne Afsluiten", "de": "Aktion Abschließen", "en": "Close Campaign"},
    "delete_campaign": {"fr": "Supprimer campagne", "nl": "Campagne verwijderen", "de": "Aktion löschen", "en": "Delete campaign"},
    "nomad_export": {"fr": "Export Nomade", "nl": "Mobiele Export", "de": "Mobiler Export", "en": "Nomad Export"},
    "nomad_merge": {"fr": "Import Nomade", "nl": "Mobiele Import", "de": "Mobiler Import", "en": "Nomad Import"},
    "open_counter": {"fr": "Ouvrir Comptoir", "nl": "Kassa Openen", "de": "Kasse Öffnen", "en": "Open Counter"},
    "direct_sale": {"fr": "Encaissement Direct", "nl": "Directe Ontvangst", "de": "Direkteinzahlung", "en": "Direct Sale"},
    "counter_close": {"fr": "Clôture et comptage", "nl": "Kassa Afsluiten", "de": "Kassenabschluss", "en": "Close Counter"},
    "attach_doc": {"fr": "Joindre un Document", "nl": "Document Toevoegen", "de": "Dokument Anhängen", "en": "Attach Document"},
    "manage_categories": {"fr": "Gérer les Catégories", "nl": "Categorieën Beheren", "de": "Kategorien Verwalten", "en": "Manage Categories"},
    "save_exercise": {"fr": "Sauvegarder Exercice", "nl": "Boekjaar Opslaan", "de": "Jahr speichern", "en": "Save Fiscal Year"},
    "cloud_backup": {"fr": "Sauvegarde Cloud", "nl": "Cloud Back-up", "de": "Cloud-Sicherung", "en": "Cloud Backup"},
    # Governance
    "draft_ag_minutes": {"fr": "Rédaction PV d'AG", "nl": "AV-notulen opstellen", "de": "GV-Protokoll", "en": "Draft AG minutes"},
    "legal_calendar": {"fr": "Échéances légales", "nl": "Wettelijke kalender", "de": "Gesetzl. Kalender", "en": "Legal calendar"},
    # Satellites
    "vat_franchise_calc": {"fr": "Franchise TVA", "nl": "Btw-vrijstelling", "de": "MwSt.-Befreiung", "en": "VAT franchise"},
    "patrimony_tax_calc": {"fr": "Taxe patrimoine", "nl": "Vermogenstaks", "de": "Vermögenssteuer", "en": "Patrimony tax"},
    # Reports
    "full_journal_pdf": {"fr": "Livre-Journal PDF", "nl": "Volledig Boek PDF", "de": "Journal PDF", "en": "Full Journal PDF"},
    "annex_8_pdf": {
        "fr": "Annexe 8 PDF",
        "nl": "Bijlage 8 PDF",
        "de": "Anlage 8 PDF",
        "en": "Annex 8 PDF",
    },
    "annex_7_pdf": {
        "fr": "Annexe 7 PDF",
        "nl": "Bijlage 7 PDF",
        "de": "Anlage 7 PDF",
        "en": "Annex 7 PDF",
    },
    # Financial & Legal Terms
    "income": {"fr": "Recette", "nl": "Ontvangst", "de": "Einnahme", "en": "Income / Revenue"},
    "expense": {"fr": "Dépense", "nl": "Uitgave", "de": "Ausgabe", "en": "Expense"},
    "balance": {"fr": "Solde", "nl": "Saldo", "de": "Saldo", "en": "Balance"},
    "net_result": {"fr": "Résultat Net", "nl": "Netto Resultaat", "de": "Nettoergebnis", "en": "Net Result"},
    "bank": {"fr": "Banque", "nl": "Bank", "de": "Bank", "en": "Bank"},
    "cash": {"fr": "Caisse", "nl": "Kas", "de": "Kasse", "en": "Cash"},
    "annex_8": {
        "fr": "Compte de Résultats (Annexe 8)",
        "nl": "Resultatenrekening (Bijlage 8)",
        "de": "Erfolgsrechnung (Anlage 8)",
        "en": "Income Statement (Annex 8)",
    },
    "annex_7": {
        "fr": "État du Patrimoine (Annexe 7)",
        "nl": "Staat van het Vermogen (Bijlage 7)",
        "de": "Vermögensaufstellung (Anlage 7)",
        "en": "Statement of Assets (Annex 7)",
    },
    "official_gazette": {"fr": "Moniteur Belge", "nl": "Belgisch Staatsblad", "de": "Belgisches Staatsblatt", "en": "Belgian Official Gazette"},
    "ubo_register": {"fr": "Registre UBO", "nl": "UBO-register", "de": "UBO-Register", "en": "UBO Register"},
    "general_assembly": {"fr": "Assemblée Générale", "nl": "Algemene Vergadering", "de": "Hauptversammlung", "en": "General Assembly"},
    "minutes": {"fr": "Procès-Verbal", "nl": "Proces-Verbaal", "de": "Protokoll", "en": "Minutes of Meeting"},
    # Settings & Theme
    "visual_theme": {
        "fr": "Thème Visuel de l'Application",
        "nl": "Visueel Thema van de Applicatie",
        "de": "Visuelles Thema der Anwendung",
        "en": "Application Visual Theme",
    },
    "interface_language": {
        "fr": "Langue de l'Interface et Localisation",
        "nl": "Interfacetaal en Lokalisatie",
        "de": "Schnittstellensprache und Lokalisierung",
        "en": "Interface Language and Localization",
    },
    "display_options": {
        "fr": "Options d'Affichage et Personnalisation Globales",
        "nl": "Weergaveopties en Algemene Aanpassingen",
        "de": "Anzeigeoptionen und Globale Anpassungen",
        "en": "Display Options and Global Customization",
    },
    "help_and_shortcuts": {
        "fr": "Aide et Raccourcis Clavier (Navigation Rapide)",
        "nl": "Hulp en Sneltoetsen (Snelle Navigatie)",
        "de": "Hilfe und Tastaturkürzel (Schnellnavigation)",
        "en": "Help and Keyboard Shortcuts (Quick Navigation)",
    },
    "active_exercise": {"fr": "Exercice Actif", "nl": "Actief Boekjaar", "de": "Aktives Geschäftsjahr", "en": "Active Fiscal Year"},
    "frozen_exercise": {"fr": "Exercice Gelé", "nl": "Bevroren Boekjaar", "de": "Eingefrorenes Geschäftsjahr", "en": "Frozen Fiscal Year"},
    # Settings screen
    "language": {"fr": "Langue", "nl": "Taal", "de": "Sprache", "en": "Language"},
    "language_saved": {"fr": "Langue enregistrée", "nl": "Taal opgeslagen", "de": "Sprache gespeichert", "en": "Language saved"},
    "theme": {"fr": "Thème Visuel", "nl": "Visueel Thema", "de": "Visuelles Thema", "en": "Visual Theme"},
    "theme_applied": {
        "fr": "Thème <b>'{theme}'</b> enregistré et appliqué avec succès !",
        "nl": "Thema <b>'{theme}'</b> opgeslagen en succesvol toegepast!",
        "de": "Thema <b>'{theme}'</b> erfolgreich gespeichert und angewendet!",
        "en": "Theme <b>'{theme}'</b> saved and applied successfully!",
    },
    "theme_light": {"fr": "Clair (Slate Material)", "nl": "Licht (Slate Material)", "de": "Hell (Slate Material)", "en": "Light (Slate Material)"},
    "theme_dark": {"fr": "Sombre (Dark Mode)", "nl": "Donker (Dark Mode)", "de": "Dunkel (Dark Mode)", "en": "Dark (Dark Mode)"},
    "theme_contrast": {
        "fr": "Haute Lisibilité (Contrast)",
        "nl": "Hoge Leesbaarheid (Contrast)",
        "de": "Hohe Lesbarkeit (Kontrast)",
        "en": "High Legibility (Contrast)",
    },
    "interface_style": {"fr": "Style d'interface :", "nl": "Interfacestijl:", "de": "Oberflächenstil:", "en": "Interface style:"},
    "language_choice": {"fr": "Langue choisie :", "nl": "Gekozen taal:", "de": "Gewählte Sprache:", "en": "Chosen language:"},
    "save_language": {"fr": "Enregistrer langue", "nl": "Taal Opslaan", "de": "Sprache Speichern", "en": "Save Language"},
    "legal_name": {"fr": "Dénomination légale :", "nl": "Wettelijke benaming:", "de": "Gesetzliche Bezeichnung:", "en": "Legal name:"},
    "font_scale_label": {"fr": "Échelle des polices :", "nl": "Lettergrootte:", "de": "Schriftgröße:", "en": "Font scale:"},
    "font_normal": {"fr": "Normale", "nl": "Normaal", "de": "Normal", "en": "Normal"},
    "font_large": {"fr": "Grande", "nl": "Groot", "de": "Groß", "en": "Large"},
    "font_xlarge": {"fr": "Très grande", "nl": "Zeer groot", "de": "Sehr groß", "en": "Extra large"},
    "density_label": {"fr": "Densité d'affichage :", "nl": "Weergavedichtheid:", "de": "Anzeigedichte:", "en": "Display density:"},
    "density_comfortable": {
        "fr": "Confortable (espacement standard)",
        "nl": "Comfortabel (standaardruimte)",
        "de": "Komfortabel (Standardabstand)",
        "en": "Comfortable (standard spacing)",
    },
    "density_compact": {
        "fr": "Compacte (gain de place vertical)",
        "nl": "Compact (minder verticale ruimte)",
        "de": "Kompakt (weniger vertikaler Platz)",
        "en": "Compact (saves vertical space)",
    },
    "reminders_label": {"fr": "Rappels d'échéance :", "nl": "Deadlineherinneringen:", "de": "Fristerinnerungen:", "en": "Deadline reminders:"},
    "reminders_check": {
        "fr": "Afficher un rappel des échéances",
        "nl": "Een herinnering aan de deadlines tonen",
        "de": "Eine Erinnerung an die Fristen anzeigen",
        "en": "Show a reminder of the deadlines",
    },
    "display_saved_title": {"fr": "Préférences d'Affichage", "nl": "Weergavevoorkeuren", "de": "Anzeigeeinstellungen", "en": "Display Preferences"},
    "display_saved": {
        "fr": "<b>Vos préférences d'affichage et d'ergonomie ont été enregistrées sur le disque !</b>",
        "nl": "<b>Uw weergave- en ergonomievoorkeuren zijn op schijf opgeslagen!</b>",
        "de": "<b>Ihre Anzeige- und Ergonomieeinstellungen wurden auf der Festplatte gespeichert!</b>",
        "en": "<b>Your display and ergonomics preferences have been saved to disk!</b>",
    },
    "shortcuts_info": {
        "fr": "<b>Aide mémoire des raccourcis clavier :</b><br>Accédez à tout moment au récapitulatif des raccourcis clavier (F1 ou Ctrl+H) pour accélérer la saisie.",
        "nl": "<b>Geheugensteun voor sneltoetsen:</b><br>Raadpleeg op elk moment het overzicht van de sneltoetsen (F1 of Ctrl+H) om sneller te werken.",
        "de": "<b>Merkblatt der Tastaturkürzel:</b><br>Rufen Sie jederzeit die Übersicht der Tastaturkürzel auf (F1 oder Strg+H), um die Eingabe zu beschleunigen.",
        "en": "<b>Keyboard shortcuts cheat sheet:</b><br>Open the shortcut summary at any time (F1 or Ctrl+H) to speed up data entry.",
    },
    "show_shortcuts": {
        "fr": "Raccourcis (F1)",
        "nl": "Sneltoetsen (F1)",
        "de": "Tastenkürzel (F1)",
        "en": "Shortcuts (F1)",
    },
    "save_language_tooltip": {
        "fr": "Enregistrer la langue de l'interface",
        "nl": "De taal van de interface opslaan",
        "de": "Die Sprache der Oberfläche speichern",
        "en": "Save the interface language",
    },
    "shortcuts_tooltip": {
        "fr": "Afficher la liste des raccourcis clavier enregistrés",
        "nl": "De lijst van de geregistreerde sneltoetsen tonen",
        "de": "Die Liste der registrierten Tastaturkürzel anzeigen",
        "en": "Show the list of the registered keyboard shortcuts",
    },
    # Common table column headers
    "col_date": {"fr": "Date", "nl": "Datum", "de": "Datum", "en": "Date"},
    "col_counterparty": {
        "fr": "Tiers / Contact",
        "nl": "Tegenpartij / Contact",
        "de": "Partei / Kontakt",
        "en": "Counterparty / Contact",
    },
    "col_reason": {"fr": "Motif", "nl": "Reden", "de": "Motiv", "en": "Reason"},
    "col_subcategory": {"fr": "Sous-catégorie", "nl": "Subcategorie", "de": "Unterkategorie", "en": "Subcategory"},
    "col_amount": {"fr": "Montant (€)", "nl": "Bedrag (€)", "de": "Betrag (€)", "en": "Amount (€)"},
    "col_note": {"fr": "Note", "nl": "Nota", "de": "Notiz", "en": "Note"},
    "col_doc_status": {"fr": "Statut PJ", "nl": "Status bewijsstuk", "de": "Belegstatus", "en": "Voucher status"},
    # Dashboard screen
    "dash_no_year_loaded": {
        "fr": "Aucun exercice chargé",
        "nl": "Geen boekjaar geladen",
        "de": "Kein Geschäftsjahr geladen",
        "en": "No fiscal year loaded",
    },
    "dash_no_year_open": {
        "fr": "Aucun exercice ouvert",
        "nl": "Geen boekjaar geopend",
        "de": "Kein Geschäftsjahr geöffnet",
        "en": "No fiscal year open",
    },
    "dash_initial_count": {"fr": "Comptage initial", "nl": "Begintelling", "de": "Anfangszählung", "en": "Initial count"},
    "dash_year_balance": {
        "fr": "Solde d'exercice",
        "nl": "Saldo boekjaar",
        "de": "Saldo des Geschäftsjahres",
        "en": "Fiscal year balance",
    },
    "dash_bank_detail": {
        "fr": "Initial : {initial} | {count} ops",
        "nl": "Begin: {initial} | {count} verr.",
        "de": "Anfang: {initial} | {count} Vorg.",
        "en": "Initial: {initial} | {count} ops",
    },
    "dash_cash_detail": {
        "fr": "Initial : {initial}",
        "nl": "Begin: {initial}",
        "de": "Anfang: {initial}",
        "en": "Initial: {initial}",
    },
    "dash_net_result": {
        "fr": "Résultat net exercice : {result}",
        "nl": "Nettoresultaat boekjaar: {result}",
        "de": "Nettoergebnis Geschäftsjahr: {result}",
        "en": "Net result for the year: {result}",
    },
    "dash_overdue": {
        "fr": "{title} — {count} en retard",
        "nl": "{title} — {count} achterstallig",
        "de": "{title} — {count} überfällig",
        "en": "{title} — {count} overdue",
    },
    "dash_empty_open": {
        "fr": "Exercice ouvert, aucune écriture enregistrée pour le moment.",
        "nl": "Boekjaar geopend, nog geen inschrijvingen geregistreerd.",
        "de": "Geschäftsjahr geöffnet, bisher keine Einträge erfasst.",
        "en": "Fiscal year open, no entry recorded yet.",
    },
    "dash_empty_closed": {
        "fr": "Aucune écriture enregistrée dans cet exercice. Ouvrez un exercice .asbel ou créez-en un nouveau.",
        "nl": "Geen inschrijvingen in dit boekjaar. Open een .asbel-boekjaar of maak een nieuw aan.",
        "de": "Keine Einträge in diesem Geschäftsjahr. Öffnen Sie ein .asbel-Geschäftsjahr oder legen Sie ein neues an.",
        "en": "No entry recorded in this fiscal year. Open an .asbel fiscal year or create a new one.",
    },
    "dash_import_title": {
        "fr": "Import d'extrait bancaire",
        "nl": "Import van bankuittreksel",
        "de": "Import von Kontoauszügen",
        "en": "Bank statement import",
    },
    "dash_import_tooltip": {
        "fr": "Importer un extrait bancaire (CSV ou TXT)",
        "nl": "Een bankuittreksel importeren (CSV of TXT)",
        "de": "Einen Kontoauszug importieren (CSV oder TXT)",
        "en": "Import a bank statement (CSV or TXT)",
    },
    "dash_import_dialog": {
        "fr": "Importer Extrait Bancaire (CSV)",
        "nl": "Bankuittreksel Importeren (CSV)",
        "de": "Kontoauszug Importieren (CSV)",
        "en": "Import Bank Statement (CSV)",
    },
    "dash_import_filter": {
        "fr": "Extraits Bancaires (*.csv *.txt)",
        "nl": "Bankuittreksels (*.csv *.txt)",
        "de": "Kontoauszüge (*.csv *.txt)",
        "en": "Bank statements (*.csv *.txt)",
    },
    "dash_import_done": {
        "fr": "<b>{count} opération(s) importée(s)</b> dans le Livre-Journal !",
        "nl": "<b>{count} verrichting(en) geïmporteerd</b> in het Dagboek!",
        "de": "<b>{count} Vorgang/Vorgänge</b> in das Journal importiert!",
        "en": "<b>{count} transaction(s) imported</b> into the Journal!",
    },
    "dash_import_unsupported": {
        "fr": "Format non pris en charge : seuls les fichiers CSV et TXT peuvent être importés.",
        "nl": "Formaat niet ondersteund: alleen CSV- en TXT-bestanden kunnen worden geïmporteerd.",
        "de": "Format nicht unterstützt: Nur CSV- und TXT-Dateien können importiert werden.",
        "en": "Unsupported format: only CSV and TXT files can be imported.",
    },
    # Journal screen
    "col_number": {"fr": "N° d'ordre", "nl": "Volgnr.", "de": "Lfd. Nr.", "en": "No."},
    "col_income": {"fr": "Recette (€)", "nl": "Ontvangst (€)", "de": "Einnahme (€)", "en": "Income (€)"},
    "col_expense": {"fr": "Dépense (€)", "nl": "Uitgave (€)", "de": "Ausgabe (€)", "en": "Expense (€)"},
    "col_account": {"fr": "Compte", "nl": "Rekening", "de": "Konto", "en": "Account"},
    "jr_missing_tooltip": {
        "fr": "Suivi des pièces justificatives manquantes",
        "nl": "Ontbrekende bewijsstukken opvolgen",
        "de": "Fehlende Belege nachverfolgen",
        "en": "Follow up the missing supporting documents",
    },
    "jr_renumber_tooltip": {
        "fr": "Renuméroter le journal par ordre chronologique",
        "nl": "Het dagboek chronologisch hernummeren",
        "de": "Das Journal chronologisch neu nummerieren",
        "en": "Renumber the journal in chronological order",
    },
    "jr_edit_tooltip": {
        "fr": "Modifier l'écriture sélectionnée",
        "nl": "De geselecteerde inschrijving bewerken",
        "de": "Den ausgewählten Eintrag bearbeiten",
        "en": "Edit the selected entry",
    },
    "jr_delete_tooltip": {
        "fr": "Supprimer l'écriture sélectionnée",
        "nl": "De geselecteerde inschrijving verwijderen",
        "de": "Den ausgewählten Eintrag löschen",
        "en": "Delete the selected entry",
    },
    "jr_edit_title": {"fr": "Modification", "nl": "Wijziging", "de": "Änderung", "en": "Edit"},
    "jr_none_to_edit": {
        "fr": "Aucune écriture à modifier dans le journal.",
        "nl": "Er is geen inschrijving om te wijzigen in het dagboek.",
        "de": "Keine Einträge zum Bearbeiten im Journal.",
        "en": "No entry to edit in the journal.",
    },
    "jr_select_title": {
        "fr": "Sélection requise",
        "nl": "Selectie vereist",
        "de": "Auswahl erforderlich",
        "en": "Selection required",
    },
    "jr_select_to_edit": {
        "fr": "Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de modifier.",
        "nl": "Klik op een rij van de tabel om ze te selecteren vóór het wijzigen.",
        "de": "Klicken Sie vor dem Bearbeiten auf eine Zeile der Tabelle, um sie auszuwählen.",
        "en": "Click a table row to select it before editing.",
    },
    "jr_select_to_delete": {
        "fr": "Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de supprimer.",
        "nl": "Klik op een rij van de tabel om ze te selecteren vóór het verwijderen.",
        "de": "Klicken Sie vor dem Löschen auf eine Zeile der Tabelle, um sie auszuwählen.",
        "en": "Click a table row to select it before deleting.",
    },
    "jr_delete_title": {"fr": "Suppression", "nl": "Verwijdering", "de": "Löschen", "en": "Deletion"},
    "jr_none_to_delete": {
        "fr": "Aucune écriture à supprimer dans le journal.",
        "nl": "Er is geen inschrijving om te verwijderen in het dagboek.",
        "de": "Keine Einträge zum Löschen im Journal.",
        "en": "No entry to delete in the journal.",
    },
    "jr_delete_confirm_title": {
        "fr": "Supprimer l'écriture",
        "nl": "Inschrijving verwijderen",
        "de": "Eintrag löschen",
        "en": "Delete the entry",
    },
    "jr_delete_confirm": {
        "fr": "Voulez-vous vraiment supprimer l'écriture '{counterparty} - {reason}' du {date} ?",
        "nl": "Wilt u de inschrijving '{counterparty} - {reason}' van {date} echt verwijderen?",
        "de": "Möchten Sie den Eintrag '{counterparty} - {reason}' vom {date} wirklich löschen?",
        "en": "Do you really want to delete the entry '{counterparty} - {reason}' dated {date}?",
    },
    "jr_deleted": {
        "fr": "L'écriture a été supprimée du Livre-Journal.",
        "nl": "De inschrijving is uit het Dagboek verwijderd.",
        "de": "Der Eintrag wurde aus dem Journal gelöscht.",
        "en": "The entry has been deleted from the Journal.",
    },
    "jr_delete_doc_removed": {
        "fr": "<b>Attention :</b> la pièce justificative <b>{name}</b> sera aussi supprimée définitivement.",
        "nl": "<b>Opgelet:</b> het bewijsstuk <b>{name}</b> wordt ook definitief verwijderd.",
        "de": "<b>Achtung:</b> Der Beleg <b>{name}</b> wird ebenfalls endgültig gelöscht.",
        "en": "<b>Warning:</b> the supporting document <b>{name}</b> will also be permanently deleted.",
    },
    "jr_delete_doc_shared": {
        "fr": "La pièce justificative <b>{name}</b> est utilisée par une autre écriture : elle sera conservée.",
        "nl": "Het bewijsstuk <b>{name}</b> wordt door een andere inschrijving gebruikt: het blijft bewaard.",
        "de": "Der Beleg <b>{name}</b> wird von einem anderen Eintrag verwendet: Er bleibt erhalten.",
        "en": "The supporting document <b>{name}</b> is used by another entry: it will be kept.",
    },
    "jr_delete_doc_failed": {
        "fr": "L'écriture a été supprimée, mais la pièce justificative <b>{name}</b> n'a pas pu être supprimée de l'exercice.",
        "nl": "De inschrijving is verwijderd, maar het bewijsstuk <b>{name}</b> kon niet uit het boekjaar worden verwijderd.",
        "de": "Der Eintrag wurde gelöscht, aber der Beleg <b>{name}</b> konnte nicht aus dem Geschäftsjahr gelöscht werden.",
        "en": "The entry has been deleted, but the supporting document <b>{name}</b> could not be deleted from the fiscal year.",
    },
    "jr_presets_title": {
        "fr": "Édition des modèles d'importation",
        "nl": "Bewerken van de importsjablonen",
        "de": "Bearbeiten der Importvorlagen",
        "en": "Editing the import presets",
    },
    "jr_import_ok_title": {"fr": "Import Réussi", "nl": "Import Geslaagd", "de": "Import Erfolgreich", "en": "Import Successful"},
    "jr_presets_done": {
        "fr": "<b>{count} écriture(s) importée(s)</b> dans le Livre-Journal !",
        "nl": "<b>{count} inschrijving(en) geïmporteerd</b> in het Dagboek!",
        "de": "<b>{count} Eintrag/Einträge</b> in das Journal importiert!",
        "en": "<b>{count} entry/entries imported</b> into the Journal!",
    },
    "jr_reasons_title": {
        "fr": "Gestion des motifs et catégories",
        "nl": "Beheer van redenen en categorieën",
        "de": "Verwaltung von Motiven und Kategorien",
        "en": "Management of reasons and categories",
    },
    "jr_search_title": {
        "fr": "Recherche et filtres dans le journal",
        "nl": "Zoeken en filteren in het dagboek",
        "de": "Suche und Filter im Journal",
        "en": "Search and filters in the journal",
    },
    "jr_entry_title": {
        "fr": "Encodage du Livre-Journal",
        "nl": "Invoer in het Dagboek",
        "de": "Erfassung im Journal",
        "en": "Journal entry",
    },
    "jr_vouchers_title": {
        "fr": "Pièces Justificatives",
        "nl": "Bewijsstukken",
        "de": "Belege",
        "en": "Supporting Documents",
    },
    "jr_vouchers_all": {
        "fr": "<b>Toutes les écritures du journal possèdent une pièce justificative rattachée !</b>",
        "nl": "<b>Alle inschrijvingen van het dagboek hebben een gekoppeld bewijsstuk!</b>",
        "de": "<b>Alle Journaleinträge haben einen zugeordneten Beleg!</b>",
        "en": "<b>All the journal entries have a supporting document attached!</b>",
    },
    "jr_vouchers_missing": {
        "fr": "<b>{count} écriture(s) sans pièce justificative rattachée :</b>",
        "nl": "<b>{count} inschrijving(en) zonder gekoppeld bewijsstuk:</b>",
        "de": "<b>{count} Eintrag/Einträge ohne zugeordneten Beleg:</b>",
        "en": "<b>{count} entry/entries without an attached supporting document:</b>",
    },
    "jr_vouchers_more": {
        "fr": "... et {count} autre(s) écriture(s).",
        "nl": "... en nog {count} andere inschrijving(en).",
        "de": "... und {count} weitere(r) Eintrag/Einträge.",
        "en": "... and {count} other entry/entries.",
    },
    "jr_renumber_title": {"fr": "Renumérotation", "nl": "Hernummering", "de": "Neunummerierung", "en": "Renumbering"},
    "jr_journal_empty": {
        "fr": "Le Livre-Journal est vide.",
        "nl": "Het Dagboek is leeg.",
        "de": "Das Journal ist leer.",
        "en": "The Journal is empty.",
    },
    "jr_renumber_done_title": {
        "fr": "Renumérotation Chronologique",
        "nl": "Chronologische Hernummering",
        "de": "Chronologische Neunummerierung",
        "en": "Chronological Renumbering",
    },
    "jr_renumber_done": {
        "fr": "<b>{count} écriture(s) renumérotée(s)</b> par ordre chronologique pour l'exercice {year} !",
        "nl": "<b>{count} inschrijving(en) hernummerd</b> in chronologische volgorde voor boekjaar {year}!",
        "de": "<b>{count} Eintrag/Einträge neu nummeriert</b> in chronologischer Reihenfolge für das Geschäftsjahr {year}!",
        "en": "<b>{count} entry/entries renumbered</b> in chronological order for fiscal year {year}!",
    },
    "jr_empty_table": {
        "fr": "Aucune écriture enregistrée dans cet exercice.",
        "nl": "Geen inschrijvingen in dit boekjaar.",
        "de": "Keine Einträge in diesem Geschäftsjahr.",
        "en": "No entry recorded in this fiscal year.",
    },
    "jr_opening_title": {
        "fr": "Solde de Départ au 01/01/{year} :",
        "nl": "Beginsaldo op 01/01/{year}:",
        "de": "Anfangssaldo am 01/01/{year}:",
        "en": "Opening Balance on 01/01/{year}:",
    },
    "jr_opening_total": {
        "fr": "Trésorerie Initiale Totale",
        "nl": "Totale Begintreasury",
        "de": "Gesamte Anfangsfinanzmittel",
        "en": "Total Opening Treasury",
    },
    "jr_sum_entries": {"fr": "Écritures :", "nl": "Inschrijvingen:", "de": "Einträge:", "en": "Entries:"},
    "jr_sum_income": {"fr": "Recettes :", "nl": "Ontvangsten:", "de": "Einnahmen:", "en": "Income:"},
    "jr_sum_expense": {"fr": "Dépenses :", "nl": "Uitgaven:", "de": "Ausgaben:", "en": "Expenses:"},
    "jr_sum_result": {"fr": "Résultat Net :", "nl": "Nettoresultaat:", "de": "Nettoergebnis:", "en": "Net Result:"},
    "jr_sum_final": {
        "fr": "Trésorerie Finale au 31/12 :",
        "nl": "Eindtreasury op 31/12:",
        "de": "Endbestand Finanzmittel am 31/12:",
        "en": "Final Treasury on 31/12:",
    },
    "jr_drop_title": {
        "fr": "Ajout de pièce par glisser-déposer",
        "nl": "Bewijsstuk toevoegen via slepen en neerzetten",
        "de": "Beleg per Drag and Drop hinzufügen",
        "en": "Adding a document by drag and drop",
    },
    "jr_attach_fail_title": {
        "fr": "Pièce non attachée",
        "nl": "Bewijsstuk niet gekoppeld",
        "de": "Beleg nicht angehängt",
        "en": "Document not attached",
    },
    "jr_attach_fail": {
        "fr": "La pièce justificative n'a pas pu être copiée : {error}",
        "nl": "Het bewijsstuk kon niet worden gekopieerd: {error}",
        "de": "Der Beleg konnte nicht kopiert werden: {error}",
        "en": "The supporting document could not be copied: {error}",
    },
    "jr_attached_title": {
        "fr": "Pièce Attachée",
        "nl": "Bewijsstuk Gekoppeld",
        "de": "Beleg Angehängt",
        "en": "Document Attached",
    },
    "jr_attached": {
        "fr": "Pièce justificative <b>{name}</b> rattachée à l'écriture !",
        "nl": "Bewijsstuk <b>{name}</b> gekoppeld aan de inschrijving!",
        "de": "Beleg <b>{name}</b> dem Eintrag zugeordnet!",
        "en": "Supporting document <b>{name}</b> attached to the entry!",
    },
    # Missing supporting documents dialog
    "md_header": {
        "fr": "<b>Écritures sans pièce justificative</b>",
        "nl": "<b>Inschrijvingen zonder bewijsstuk</b>",
        "de": "<b>Einträge ohne Beleg</b>",
        "en": "<b>Entries without a supporting document</b>",
    },
    "md_hint": {
        "fr": "<i>Sélectionnez une écriture puis joignez sa pièce, ou glissez un fichier sur sa ligne. "
        "Un double-clic sur une ligne ouvre aussi le choix du fichier.</i>",
        "nl": "<i>Selecteer een inschrijving en voeg het bewijsstuk toe, of sleep een bestand op de rij. "
        "Dubbelklikken op een rij opent ook de bestandskeuze.</i>",
        "de": "<i>Wählen Sie einen Eintrag aus und fügen Sie den Beleg hinzu, oder ziehen Sie eine Datei auf die Zeile. "
        "Ein Doppelklick auf eine Zeile öffnet ebenfalls die Dateiauswahl.</i>",
        "en": "<i>Select an entry then attach its document, or drag a file onto its row. "
        "Double-clicking a row also opens the file picker.</i>",
    },
    "md_attach": {
        "fr": "Joindre la pièce",
        "nl": "Stuk koppelen",
        "de": "Beleg anhängen",
        "en": "Attach document",
    },
    "md_attach_tooltip": {
        "fr": "Joindre une pièce justificative à l'écriture sélectionnée",
        "nl": "Een bewijsstuk koppelen aan de geselecteerde inschrijving",
        "de": "Der ausgewählten Buchung einen Beleg zuordnen",
        "en": "Attach a supporting document to the selected entry",
    },
    "md_select": {
        "fr": "Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de joindre une pièce.",
        "nl": "Klik op een rij van de tabel om ze te selecteren vóór het koppelen van een bewijsstuk.",
        "de": "Klicken Sie auf eine Zeile der Tabelle, um sie auszuwählen, bevor Sie einen Beleg anhängen.",
        "en": "Click a table row to select it before attaching a document.",
    },
    "md_action": {
        "fr": "ajout d'une pièce justificative",
        "nl": "toevoeging van een bewijsstuk",
        "de": "Hinzufügen eines Belegs",
        "en": "adding a supporting document",
    },
    # Picker of an already archived supporting document
    "pd_button": {
        "fr": "Pièce existante",
        "nl": "Bestaand stuk",
        "de": "Vorh. Beleg",
        "en": "Existing document",
    },
    "pd_button_tooltip": {
        "fr": "Rattacher une pièce déjà archivée dans l'exercice, sans la copier à nouveau",
        "nl": "Een reeds in het boekjaar gearchiveerd stuk koppelen, zonder het opnieuw te kopiëren",
        "de": "Einen bereits im Geschäftsjahr archivierten Beleg zuordnen, ohne ihn erneut zu kopieren",
        "en": "Attach a document already archived in the fiscal year, without copying it again",
    },
    "pd_dialog": {
        "fr": "Pièce déjà archivée",
        "nl": "Reeds gearchiveerd stuk",
        "de": "Bereits archivierter Beleg",
        "en": "Already archived document",
    },
    "pd_header": {
        "fr": "<b>Choisir une pièce justificative déjà archivée</b>",
        "nl": "<b>Een reeds gearchiveerd bewijsstuk kiezen</b>",
        "de": "<b>Einen bereits archivierten Beleg auswählen</b>",
        "en": "<b>Choose an already archived supporting document</b>",
    },
    "pd_filter_hint": {
        "fr": "Filtrer par numéro de pièce (ex. 12) ou par nom...",
        "nl": "Filteren op stuknummer (bv. 12) of op naam...",
        "de": "Nach Belegnummer (z. B. 12) oder Name filtern...",
        "en": "Filter by document number (e.g. 12) or by name...",
    },
    "pd_col_number": {"fr": "N° pièce", "nl": "Stuknr.", "de": "Beleg-Nr.", "en": "Doc. no."},
    "pd_choose": {"fr": "Choisir", "nl": "Kiezen", "de": "Auswählen", "en": "Choose"},
    "pd_choose_tooltip": {
        "fr": "Rattacher la pièce sélectionnée",
        "nl": "Het geselecteerde stuk koppelen",
        "de": "Den ausgewählten Beleg zuordnen",
        "en": "Attach the selected document",
    },
    "pd_none": {
        "fr": "Aucune pièce n'est archivée dans cet exercice.",
        "nl": "Er is geen stuk gearchiveerd in dit boekjaar.",
        "de": "In diesem Geschäftsjahr ist kein Beleg archiviert.",
        "en": "No document is archived in this fiscal year.",
    },
    "pd_no_match": {
        "fr": "Aucune pièce ne correspond au filtre.",
        "nl": "Geen stuk komt overeen met de filter.",
        "de": "Kein Beleg entspricht dem Filter.",
        "en": "No document matches the filter.",
    },
    # Journal entry dialog
    "jr_form_dialog": {
        "fr": "Saisie d'Écriture Comptable",
        "nl": "Invoer van een Boeking",
        "de": "Erfassung eines Buchungseintrags",
        "en": "Accounting Entry",
    },
    "jr_form_title_edit": {
        "fr": "ASB€L — Modifier une Écriture",
        "nl": "ASB€L — Een Inschrijving Wijzigen",
        "de": "ASB€L — Einen Eintrag Ändern",
        "en": "ASB€L — Edit an Entry",
    },
    "jr_form_title_new": {
        "fr": "ASB€L — Encodage d'une Nouvelle Écriture",
        "nl": "ASB€L — Invoer van een Nieuwe Inschrijving",
        "de": "ASB€L — Erfassung eines Neuen Eintrags",
        "en": "ASB€L — New Entry",
    },
    "jr_form_header_edit": {
        "fr": "<b>Modification d'une Écriture Comptable</b>",
        "nl": "<b>Wijziging van een Boekhoudkundige Inschrijving</b>",
        "de": "<b>Änderung eines Buchungseintrags</b>",
        "en": "<b>Editing an Accounting Entry</b>",
    },
    "jr_form_header_new": {
        "fr": "<b>Saisie d'une Nouvelle Écriture au Livre-Journal</b>",
        "nl": "<b>Invoer van een Nieuwe Inschrijving in het Dagboek</b>",
        "de": "<b>Erfassung eines Neuen Eintrags im Journal</b>",
        "en": "<b>Entering a New Entry in the Journal</b>",
    },
    "jr_form_counterparty_hint": {
        "fr": "ex. Proximus / SPF Finances / Famille Martin",
        "nl": "bv. Proximus / FOD Financiën / Familie Martin",
        "de": "z. B. Proximus / FÖD Finanzen / Familie Martin",
        "en": "e.g. Proximus / FPS Finance / Martin family",
    },
    "jr_form_pick_doc": {
        "fr": "Sélectionner la pièce justificative",
        "nl": "Het bewijsstuk selecteren",
        "de": "Den Beleg auswählen",
        "en": "Select the supporting document",
    },
    "jr_form_doc_filter": {
        "fr": "Documents (*.pdf *.png *.jpg *.jpeg *.csv *.txt)",
        "nl": "Documenten (*.pdf *.png *.jpg *.jpeg *.csv *.txt)",
        "de": "Dokumente (*.pdf *.png *.jpg *.jpeg *.csv *.txt)",
        "en": "Documents (*.pdf *.png *.jpg *.jpeg *.csv *.txt)",
    },
    "jr_form_date": {
        "fr": "Date (AAAA-MM-JJ) :",
        "nl": "Datum (JJJJ-MM-DD):",
        "de": "Datum (JJJJ-MM-TT):",
        "en": "Date (YYYY-MM-DD):",
    },
    "jr_form_counterparty": {
        "fr": "Tiers / Contact :",
        "nl": "Tegenpartij / Contact:",
        "de": "Partei / Kontakt:",
        "en": "Counterparty / Contact:",
    },
    "jr_form_reason": {
        "fr": "Motif / Libellé :",
        "nl": "Reden / Omschrijving:",
        "de": "Motiv / Bezeichnung:",
        "en": "Reason / Label:",
    },
    "jr_form_category": {"fr": "Sous-catégorie :", "nl": "Subcategorie:", "de": "Unterkategorie:", "en": "Subcategory:"},
    "jr_form_type": {
        "fr": "Type d'opération :",
        "nl": "Soort verrichting:",
        "de": "Art des Vorgangs:",
        "en": "Transaction type:",
    },
    "jr_form_amount": {"fr": "Montant (€) :", "nl": "Bedrag (€):", "de": "Betrag (€):", "en": "Amount (€):"},
    "jr_form_pcmn": {
        "fr": "Compte PCMN (AR/CSA) :",
        "nl": "PCMN-rekening (KB/WVV):",
        "de": "PCMN-Konto (KE/GVG):",
        "en": "PCMN account (Royal Decree/CSA):",
    },
    "jr_form_account": {"fr": "Compte :", "nl": "Rekening:", "de": "Konto:", "en": "Account:"},
    "jr_form_note": {
        "fr": "Note / Remarque :",
        "nl": "Nota / Opmerking:",
        "de": "Notiz / Bemerkung:",
        "en": "Note / Remark:",
    },
    "jr_form_doc": {
        "fr": "Pièce Justificative :",
        "nl": "Bewijsstuk:",
        "de": "Beleg:",
        "en": "Supporting Document:",
    },
    "jr_form_saved_title": {
        "fr": "Écriture Enregistrée",
        "nl": "Inschrijving Opgeslagen",
        "de": "Eintrag Gespeichert",
        "en": "Entry Saved",
    },
    "jr_form_saved": {
        "fr": "<b>Écriture de {amount} € enregistrée avec succès !</b>",
        "nl": "<b>Inschrijving van {amount} € succesvol opgeslagen!</b>",
        "de": "<b>Eintrag über {amount} € erfolgreich gespeichert!</b>",
        "en": "<b>Entry of {amount} € saved successfully!</b>",
    },
    "jr_default_counterparty": {"fr": "Divers", "nl": "Diversen", "de": "Verschiedenes", "en": "Miscellaneous"},
    "jr_default_reason": {
        "fr": "Opération comptable",
        "nl": "Boekhoudkundige verrichting",
        "de": "Buchhaltungsvorgang",
        "en": "Accounting transaction",
    },
    "jr_default_category": {"fr": "Général", "nl": "Algemeen", "de": "Allgemein", "en": "General"},
    "jr_import_reason": {"fr": "Import CSV", "nl": "CSV-import", "de": "CSV-Import", "en": "CSV import"},
    "jr_import_note": {
        "fr": "Import {preset}",
        "nl": "Import {preset}",
        "de": "Import {preset}",
        "en": "Import {preset}",
    },
    # Generic labels shared by the journal dialogs
    "add": {"fr": "Ajouter", "nl": "Toevoegen", "de": "Hinzufügen", "en": "Add"},
    "rename": {"fr": "Renommer", "nl": "Hernoemen", "de": "Umbenennen", "en": "Rename"},
    "col_balance": {"fr": "Solde (€)", "nl": "Saldo (€)", "de": "Saldo (€)", "en": "Balance (€)"},
    # Import preset dialog
    "ip_dialog": {
        "fr": "Modèle et Importation d'Extrait Bancaire (CSV)",
        "nl": "Sjabloon en Import van Bankuittreksel (CSV)",
        "de": "Vorlage und Import von Kontoauszügen (CSV)",
        "en": "Bank Statement Import and Preset (CSV)",
    },
    "ip_header": {
        "fr": "<b>Modèle d'Importation et Correspondance des Colonnes (CSV)</b>",
        "nl": "<b>Importsjabloon en Koppeling van de Kolommen (CSV)</b>",
        "de": "<b>Importvorlage und Zuordnung der Spalten (CSV)</b>",
        "en": "<b>Import Preset and Column Mapping (CSV)</b>",
    },
    "ip_subtitle": {
        "fr": "<i>Choisissez votre banque ou ajustez directement la correspondance des colonnes ci-dessous. L'aperçu du tableau se rafraîchit en temps réel.</i>",
        "nl": "<i>Kies uw bank of pas hieronder rechtstreeks de koppeling van de kolommen aan. Het voorbeeld van de tabel wordt in real time vernieuwd.</i>",
        "de": "<i>Wählen Sie Ihre Bank oder passen Sie unten direkt die Zuordnung der Spalten an. Die Tabellenvorschau wird in Echtzeit aktualisiert.</i>",
        "en": "<i>Choose your bank or adjust the column mapping below directly. The table preview refreshes in real time.</i>",
    },
    "ip_preset": {"fr": "Préréglage Banque :", "nl": "Banksjabloon:", "de": "Bankvorlage:", "en": "Bank preset:"},
    "ip_encoding": {"fr": "Encodage Fichier :", "nl": "Bestandscodering:", "de": "Dateicodierung:", "en": "File encoding:"},
    "ip_enc_latin1": {
        "fr": "ISO-8859-1 / Latin-1 (Banques belges)",
        "nl": "ISO-8859-1 / Latin-1 (Belgische banken)",
        "de": "ISO-8859-1 / Latin-1 (Belgische Banken)",
        "en": "ISO-8859-1 / Latin-1 (Belgian banks)",
    },
    "ip_file": {"fr": "Fichier CSV :", "nl": "CSV-bestand:", "de": "CSV-Datei:", "en": "CSV file:"},
    "ip_no_file_hint": {
        "fr": "Aucun fichier CSV sélectionné...",
        "nl": "Geen CSV-bestand geselecteerd...",
        "de": "Keine CSV-Datei ausgewählt...",
        "en": "No CSV file selected...",
    },
    "ip_browse": {"fr": "Parcourir...", "nl": "Bladeren...", "de": "Durchsuchen...", "en": "Browse..."},
    "ip_browse_tooltip": {
        "fr": "Parcourir / Changer de fichier",
        "nl": "Bladeren / Van bestand wisselen",
        "de": "Durchsuchen / Datei wechseln",
        "en": "Browse / Change file",
    },
    "ip_group_columns": {
        "fr": "Correspondance des Colonnes du Fichier (Mise à jour en direct)",
        "nl": "Koppeling van de Kolommen van het Bestand (Live bijgewerkt)",
        "de": "Zuordnung der Spalten der Datei (Live-Aktualisierung)",
        "en": "File Column Mapping (Live update)",
    },
    "ip_delim_semicolon": {"fr": "; (Point-virgule)", "nl": "; (Puntkomma)", "de": "; (Semikolon)", "en": "; (Semicolon)"},
    "ip_delim_comma": {"fr": ", (Virgule)", "nl": ", (Komma)", "de": ", (Komma)", "en": ", (Comma)"},
    "ip_delim_tab": {"fr": "\\t (Tabulation)", "nl": "\\t (Tab)", "de": "\\t (Tabulator)", "en": "\\t (Tab)"},
    "ip_fmt_dmy_slash": {"fr": "JJ/MM/AAAA", "nl": "DD/MM/JJJJ", "de": "TT/MM/JJJJ", "en": "DD/MM/YYYY"},
    "ip_fmt_ymd_dash": {"fr": "AAAA-MM-JJ", "nl": "JJJJ-MM-DD", "de": "JJJJ-MM-TT", "en": "YYYY-MM-DD"},
    "ip_fmt_dmy_dash": {"fr": "JJ-MM-AAAA", "nl": "DD-MM-JJJJ", "de": "TT-MM-JJJJ", "en": "DD-MM-YYYY"},
    "ip_preset_beobank": {"fr": "Beobank CSV", "nl": "Beobank CSV", "de": "Beobank CSV", "en": "Beobank CSV"},
    "ip_preset_belfius": {"fr": "Belfius CSV", "nl": "Belfius CSV", "de": "Belfius CSV", "en": "Belfius CSV"},
    "ip_preset_bnp_paribas_fortis": {
        "fr": "BNP Paribas Fortis CSV",
        "nl": "BNP Paribas Fortis CSV",
        "de": "BNP Paribas Fortis CSV",
        "en": "BNP Paribas Fortis CSV",
    },
    "ip_preset_kbc_cbc": {"fr": "KBC / CBC CSV", "nl": "KBC / CBC CSV", "de": "KBC / CBC CSV", "en": "KBC / CBC CSV"},
    "ip_preset_ing_belgium": {
        "fr": "ING Belgique CSV",
        "nl": "ING België CSV",
        "de": "ING Belgien CSV",
        "en": "ING Belgium CSV",
    },
    "ip_preset_argenta": {"fr": "Argenta CSV", "nl": "Argenta CSV", "de": "Argenta CSV", "en": "Argenta CSV"},
    "ip_preset_custom": {
        "fr": "Modèle personnalisé",
        "nl": "Aangepast sjabloon",
        "de": "Benutzerdefinierte Vorlage",
        "en": "Custom preset",
    },
    "ip_mode_double": {
        "fr": "Deux colonnes (Débit / Crédit)",
        "nl": "Twee kolommen (Debet / Credit)",
        "de": "Zwei Spalten (Soll / Haben)",
        "en": "Two columns (Debit / Credit)",
    },
    "ip_mode_single": {
        "fr": "Colonne unique (Montant signé +/-)",
        "nl": "Eén kolom (Bedrag met teken +/-)",
        "de": "Eine Spalte (Vorzeichenbehafteter Betrag +/-)",
        "en": "Single column (Signed amount +/-)",
    },
    "ip_delimiter": {"fr": "Délimiteur CSV :", "nl": "CSV-scheidingsteken:", "de": "CSV-Trennzeichen:", "en": "CSV delimiter:"},
    "ip_start_line": {"fr": "Ligne départ données :", "nl": "Eerste gegevensrij:", "de": "Erste Datenzeile:", "en": "First data row:"},
    "ip_date_format": {"fr": "Format Date :", "nl": "Datumformaat:", "de": "Datumsformat:", "en": "Date format:"},
    "ip_amount_mode": {"fr": "Structure Montant :", "nl": "Structuur Bedrag:", "de": "Betragsstruktur:", "en": "Amount structure:"},
    "ip_col_date": {"fr": "N° Colonne Date :", "nl": "Kolomnr. Datum:", "de": "Spalten-Nr. Datum:", "en": "Date column no.:"},
    "ip_col_counterparty": {
        "fr": "N° Colonne Tiers / Nom :",
        "nl": "Kolomnr. Tegenpartij / Naam:",
        "de": "Spalten-Nr. Partei / Name:",
        "en": "Counterparty / Name column no.:",
    },
    "ip_col_reason": {
        "fr": "N° Colonne Motif / Comm. :",
        "nl": "Kolomnr. Reden / Mededeling:",
        "de": "Spalten-Nr. Motiv / Mitteilung:",
        "en": "Reason / Message column no.:",
    },
    "ip_col_debit": {"fr": "N° Débit (€) :", "nl": "Kolomnr. Debet (€):", "de": "Spalten-Nr. Soll (€):", "en": "Debit column no. (€):"},
    "ip_col_credit": {"fr": "N° Crédit (€) :", "nl": "Kolomnr. Credit (€):", "de": "Spalten-Nr. Haben (€):", "en": "Credit column no. (€):"},
    "ip_col_amount": {
        "fr": "N° Montant Unique (€) :",
        "nl": "Kolomnr. Enkel Bedrag (€):",
        "de": "Spalten-Nr. Einzelbetrag (€):",
        "en": "Single amount column no. (€):",
    },
    "ip_col_balance": {
        "fr": "N° Solde (€) [0 = Ignoré] :",
        "nl": "Kolomnr. Saldo (€) [0 = Genegeerd]:",
        "de": "Spalten-Nr. Saldo (€) [0 = Ignoriert]:",
        "en": "Balance column no. (€) [0 = Ignored]:",
    },
    "ip_preview_title": {
        "fr": "<b>Aperçu dynamique du test d'importation :</b>",
        "nl": "<b>Dynamisch voorbeeld van de importtest:</b>",
        "de": "<b>Dynamische Vorschau des Importtests:</b>",
        "en": "<b>Live preview of the import test:</b>",
    },
    "ip_no_file_row": {
        "fr": "Aucun fichier CSV sélectionné. Cliquez sur « {button} ».",
        "nl": "Geen CSV-bestand geselecteerd. Klik op «{button}».",
        "de": "Keine CSV-Datei ausgewählt. Klicken Sie auf „{button}“.",
        "en": 'No CSV file selected. Click "{button}".',
    },
    "ip_no_file_status": {
        "fr": "<i>Aucun fichier d'extrait chargé actuellement.</i>",
        "nl": "<i>Momenteel is er geen uittrekselbestand geladen.</i>",
        "de": "<i>Derzeit ist keine Auszugsdatei geladen.</i>",
        "en": "<i>No statement file is currently loaded.</i>",
    },
    "ip_preview_done": {
        "fr": "<b>Aperçu dynamique : <font color='{color}'>{count} opération(s) extraite(s)</font></b> de <code>{file}</code>",
        "nl": "<b>Dynamisch voorbeeld: <font color='{color}'>{count} verrichting(en) opgehaald</font></b> uit <code>{file}</code>",
        "de": "<b>Dynamische Vorschau: <font color='{color}'>{count} Vorgang/Vorgänge extrahiert</font></b> aus <code>{file}</code>",
        "en": "<b>Live preview: <font color='{color}'>{count} transaction(s) extracted</font></b> from <code>{file}</code>",
    },
    "ip_no_valid_rows": {
        "fr": "Aucune ligne valide extraite. Vérifiez les numéros de colonnes.",
        "nl": "Geen geldige rij opgehaald. Controleer de kolomnummers.",
        "de": "Keine gültige Zeile extrahiert. Prüfen Sie die Spaltennummern.",
        "en": "No valid row extracted. Check the column numbers.",
    },
    "ip_no_data": {
        "fr": "<font color='{color}'>Aucune donnée extraite avec les colonnes actuelles.</font>",
        "nl": "<font color='{color}'>Geen gegevens opgehaald met de huidige kolommen.</font>",
        "de": "<font color='{color}'>Keine Daten mit den aktuellen Spalten extrahiert.</font>",
        "en": "<font color='{color}'>No data extracted with the current columns.</font>",
    },
    "ip_read_error": {
        "fr": "<font color='{color}'>Erreur de lecture : {error}</font>",
        "nl": "<font color='{color}'>Leesfout: {error}</font>",
        "de": "<font color='{color}'>Lesefehler: {error}</font>",
        "en": "<font color='{color}'>Read error: {error}</font>",
    },
    "ip_pick_csv": {
        "fr": "Sélectionner un fichier CSV de test",
        "nl": "Een CSV-testbestand selecteren",
        "de": "Eine CSV-Testdatei auswählen",
        "en": "Select a test CSV file",
    },
    "ip_csv_filter": {
        "fr": "Fichiers CSV (*.csv *.txt)",
        "nl": "CSV-bestanden (*.csv *.txt)",
        "de": "CSV-Dateien (*.csv *.txt)",
        "en": "CSV files (*.csv *.txt)",
    },
    "ip_saved_title": {"fr": "Modèle Enregistré", "nl": "Sjabloon Opgeslagen", "de": "Vorlage Gespeichert", "en": "Preset Saved"},
    "ip_saved": {
        "fr": "Configuration sauvegardée pour <b>'{name}'</b> !",
        "nl": "Configuratie opgeslagen voor <b>'{name}'</b>!",
        "de": "Konfiguration gespeichert für <b>'{name}'</b>!",
        "en": "Configuration saved for <b>'{name}'</b>!",
    },
    "ip_save_preset": {"fr": "Enregistrer modèle", "nl": "Sjabloon opslaan", "de": "Vorlage speichern", "en": "Save preset"},
    "ip_save_preset_tooltip": {
        "fr": "Enregistrer ce modèle d'importation",
        "nl": "Dit importsjabloon opslaan",
        "de": "Diese Importvorlage speichern",
        "en": "Save this import preset",
    },
    "ip_import_tooltip": {
        "fr": "Valider et importer les données",
        "nl": "Valideren en de gegevens importeren",
        "de": "Bestätigen und die Daten importieren",
        "en": "Validate and import the data",
    },
    "ip_import_title": {"fr": "Importation", "nl": "Import", "de": "Import", "en": "Import"},
    "ip_import_empty": {
        "fr": "Aucune donnée extraite. Veuillez vérifier le fichier et la configuration des colonnes.",
        "nl": "Geen gegevens opgehaald. Controleer het bestand en de configuratie van de kolommen.",
        "de": "Keine Daten extrahiert. Bitte prüfen Sie die Datei und die Konfiguration der Spalten.",
        "en": "No data extracted. Please check the file and the column configuration.",
    },
    "ip_confirm_title": {
        "fr": "Modèle bancaire reconnu",
        "nl": "Banksjabloon herkend",
        "de": "Bankvorlage erkannt",
        "en": "Bank preset recognised",
    },
    "ip_confirm_text": {
        "fr": "Le fichier <b>{file}</b> correspond au modèle <b>{preset}</b>.<br><br>"
        "<b>{count} opération(s)</b> peuvent être importées.<br><br>"
        "Voulez-vous les importer directement ou vérifier la correspondance des colonnes dans l'éditeur de modèles ?",
        "nl": "Het bestand <b>{file}</b> komt overeen met het sjabloon <b>{preset}</b>.<br><br>"
        "<b>{count} verrichting(en)</b> kunnen worden geïmporteerd.<br><br>"
        "Wilt u ze rechtstreeks importeren of de koppeling van de kolommen controleren in de sjabloneditor?",
        "de": "Die Datei <b>{file}</b> entspricht der Vorlage <b>{preset}</b>.<br><br>"
        "<b>{count} Vorgang/Vorgänge</b> können importiert werden.<br><br>"
        "Möchten Sie sie direkt importieren oder die Zuordnung der Spalten im Vorlageneditor prüfen?",
        "en": "The file <b>{file}</b> matches the preset <b>{preset}</b>.<br><br>"
        "<b>{count} transaction(s)</b> can be imported.<br><br>"
        "Do you want to import them right away or check the column mapping in the preset editor?",
    },
    "ip_confirm_import_tooltip": {
        "fr": "Importer directement les opérations détectées, sans vérification",
        "nl": "De gedetecteerde verrichtingen rechtstreeks importeren, zonder controle",
        "de": "Die erkannten Vorgänge direkt und ohne Prüfung importieren",
        "en": "Import the detected transactions right away, without checking",
    },
    "ip_confirm_check": {"fr": "Vérifier", "nl": "Controleren", "de": "Prüfen", "en": "Check"},
    "ip_confirm_check_tooltip": {
        "fr": "Ouvrir l'éditeur de modèles pour vérifier la correspondance des colonnes",
        "nl": "De sjabloneditor openen om de koppeling van de kolommen te controleren",
        "de": "Den Vorlageneditor öffnen, um die Zuordnung der Spalten zu prüfen",
        "en": "Open the preset editor to check the column mapping",
    },
    "ip_new_preset": {"fr": "Nouveau modèle", "nl": "Nieuw sjabloon", "de": "Neue Vorlage", "en": "New preset"},
    "ip_new_preset_tooltip": {
        "fr": "Enregistrer les réglages affichés sous un nouveau nom. Le modèle sera reconnu automatiquement "
        "si un fichier CSV est chargé.",
        "nl": "De getoonde instellingen onder een nieuwe naam opslaan. Het sjabloon wordt automatisch herkend "
        "als een CSV-bestand is geladen.",
        "de": "Die angezeigten Einstellungen unter einem neuen Namen speichern. Die Vorlage wird automatisch erkannt, "
        "wenn eine CSV-Datei geladen ist.",
        "en": "Save the displayed settings under a new name. The preset will be recognised automatically "
        "when a CSV file is loaded.",
    },
    "ip_delete_preset": {"fr": "Supprimer modèle", "nl": "Sjabloon wissen", "de": "Vorlage löschen", "en": "Delete preset"},
    "ip_delete_preset_tooltip": {
        "fr": "Supprimer le modèle sélectionné (les modèles de banque ne peuvent pas être supprimés)",
        "nl": "Het geselecteerde sjabloon verwijderen (banksjablonen kunnen niet worden verwijderd)",
        "de": "Die ausgewählte Vorlage löschen (Bankvorlagen können nicht gelöscht werden)",
        "en": "Delete the selected preset (bank presets cannot be deleted)",
    },
    "ip_new_title": {
        "fr": "Nouveau modèle d'importation",
        "nl": "Nieuw importsjabloon",
        "de": "Neue Importvorlage",
        "en": "New import preset",
    },
    "ip_new_prompt": {
        "fr": "Nom du nouveau modèle (ex. Compte de la section jeunesse) :",
        "nl": "Naam van het nieuwe sjabloon (bv. Rekening van de jeugdafdeling):",
        "de": "Name der neuen Vorlage (z. B. Konto der Jugendabteilung):",
        "en": "Name of the new preset (e.g. Youth section account):",
    },
    "ip_name_invalid_title": {"fr": "Nom invalide", "nl": "Ongeldige naam", "de": "Ungültiger Name", "en": "Invalid name"},
    "ip_name_empty": {
        "fr": "Le nom du modèle est obligatoire.",
        "nl": "De naam van het sjabloon is verplicht.",
        "de": "Der Name der Vorlage ist erforderlich.",
        "en": "The preset name is required.",
    },
    "ip_name_exists": {
        "fr": "Un modèle porte déjà ce nom.",
        "nl": "Er bestaat al een sjabloon met deze naam.",
        "de": "Eine Vorlage mit diesem Namen existiert bereits.",
        "en": "A preset with this name already exists.",
    },
    "ip_name_reserved": {
        "fr": "Ce nom est réservé à un modèle de banque.",
        "nl": "Deze naam is voorbehouden aan een banksjabloon.",
        "de": "Dieser Name ist einer Bankvorlage vorbehalten.",
        "en": "This name is reserved for a bank preset.",
    },
    "ip_delete_title": {
        "fr": "Suppression du modèle",
        "nl": "Verwijdering van het sjabloon",
        "de": "Löschen der Vorlage",
        "en": "Preset deletion",
    },
    "ip_delete_confirm": {
        "fr": "Voulez-vous supprimer le modèle '{name}' ?",
        "nl": "Wilt u het sjabloon '{name}' verwijderen?",
        "de": "Möchten Sie die Vorlage '{name}' löschen?",
        "en": "Do you want to delete the preset '{name}'?",
    },
    # Balance check of the imported bank statements
    "ip_gap_title": {
        "fr": "Écarts de solde détectés",
        "nl": "Saldoverschillen vastgesteld",
        "de": "Saldoabweichungen erkannt",
        "en": "Balance gaps detected",
    },
    "ip_gap_text": {
        "fr": "<b>{count} ligne(s) de l'extrait ont un solde qui ne suit pas la ligne précédente :</b><br><br>{lines}<br><br>"
        "Une opération manque probablement, ou est en double, dans le fichier. Voulez-vous importer quand même ? "
        "Les lignes concernées seront marquées en rouge dans le journal, pour que vous puissiez les vérifier.",
        "nl": "<b>{count} rij(en) van het uittreksel hebben een saldo dat niet aansluit op de vorige rij:</b><br><br>{lines}<br><br>"
        "Waarschijnlijk ontbreekt een verrichting of staat er een dubbel in het bestand. Wilt u toch importeren? "
        "De betrokken rijen worden in het dagboek rood gemarkeerd zodat u ze kunt controleren.",
        "de": "<b>{count} Zeile(n) des Auszugs haben einen Saldo, der nicht zur vorherigen Zeile passt:</b><br><br>{lines}<br><br>"
        "Wahrscheinlich fehlt ein Vorgang oder er ist in der Datei doppelt vorhanden. Möchten Sie trotzdem importieren? "
        "Die betroffenen Zeilen werden im Journal rot markiert, damit Sie sie prüfen können.",
        "en": "<b>{count} line(s) of the statement have a balance that does not follow the previous line:</b><br><br>{lines}<br><br>"
        "A transaction is probably missing, or duplicated, in the file. Do you want to import anyway? "
        "The lines concerned will be marked in red in the journal so that you can check them.",
    },
    "ip_gap_line": {
        "fr": "• {date} — {counterparty} : écart de {gap}",
        "nl": "• {date} — {counterparty}: verschil van {gap}",
        "de": "• {date} — {counterparty}: Abweichung von {gap}",
        "en": "• {date} — {counterparty}: gap of {gap}",
    },
    "ip_gap_more": {
        "fr": "... et {count} autre(s) ligne(s).",
        "nl": "... en nog {count} andere rij(en).",
        "de": "... und {count} weitere Zeile(n).",
        "en": "... and {count} other line(s).",
    },
    "ip_balance_title": {
        "fr": "Solde bancaire à vérifier",
        "nl": "Banksaldo te controleren",
        "de": "Banksaldo zu prüfen",
        "en": "Bank balance to check",
    },
    "ip_balance_text": {
        "fr": "Le solde de l'extrait au <b>{date}</b> est de <b>{statement}</b>, alors que le solde bancaire calculé "
        "par le journal à cette date est de <b>{computed}</b> (écart : {gap}).<br><br>"
        "Vérifiez le solde d'ouverture de l'exercice et la présence de toutes les opérations bancaires "
        "(opérations manquantes, en double ou saisies à tort).<br><br>"
        "La première ligne de l'extrait sera marquée en rouge dans le journal.",
        "nl": "Het saldo van het uittreksel op <b>{date}</b> bedraagt <b>{statement}</b>, terwijl het door het dagboek "
        "berekende banksaldo op die datum <b>{computed}</b> bedraagt (verschil: {gap}).<br><br>"
        "Controleer het beginsaldo van het boekjaar en of alle bankverrichtingen aanwezig zijn "
        "(ontbrekende, dubbele of ten onrechte ingevoerde verrichtingen).<br><br>"
        "De eerste rij van het uittreksel wordt in het dagboek rood gemarkeerd.",
        "de": "Der Saldo des Auszugs am <b>{date}</b> beträgt <b>{statement}</b>, während der vom Journal berechnete "
        "Banksaldo zu diesem Datum <b>{computed}</b> beträgt (Abweichung: {gap}).<br><br>"
        "Prüfen Sie den Anfangssaldo des Geschäftsjahres und ob alle Bankvorgänge vorhanden sind "
        "(fehlende, doppelte oder zu Unrecht erfasste Vorgänge).<br><br>"
        "Die erste Zeile des Auszugs wird im Journal rot markiert.",
        "en": "The statement balance on <b>{date}</b> is <b>{statement}</b>, whereas the bank balance computed by the "
        "journal on that date is <b>{computed}</b> (gap: {gap}).<br><br>"
        "Check the opening balance of the fiscal year and that all the bank transactions are present "
        "(missing, duplicated or wrongly entered transactions).<br><br>"
        "The first line of the statement will be marked in red in the journal.",
    },
    "jr_gap_tooltip": {
        "fr": "Écart de {gap} avec le solde attendu (ligne précédente de l'extrait bancaire, ou solde du journal pour la première ligne) : "
        "une opération manque probablement ou est en double.",
        "nl": "Verschil van {gap} met het verwachte saldo (vorige rij van het bankuittreksel, of saldo van het dagboek voor de eerste rij): "
        "waarschijnlijk ontbreekt een verrichting of staat er een dubbel.",
        "de": "Abweichung von {gap} zum erwarteten Saldo (vorherige Zeile des Kontoauszugs, bzw. Saldo des Journals bei der ersten Zeile): "
        "wahrscheinlich fehlt ein Vorgang oder er ist doppelt vorhanden.",
        "en": "Gap of {gap} with the expected balance (previous line of the bank statement, or balance of the journal for the first line): "
        "a transaction is probably missing or duplicated.",
    },
    "jr_next_gap": {"fr": "À vérifier", "nl": "Te controleren", "de": "Zu prüfen", "en": "To review"},
    "jr_next_gap_tooltip": {
        "fr": "Sélectionner la prochaine écriture marquée en rouge (écart de solde à vérifier)",
        "nl": "De volgende rood gemarkeerde inschrijving selecteren (saldoverschil om te controleren)",
        "de": "Den nächsten rot markierten Eintrag auswählen (zu prüfende Saldoabweichung)",
        "en": "Select the next entry marked in red (balance gap to check)",
    },
    "jr_gap_none": {
        "fr": "Aucune écriture n'est marquée pour un écart de solde.",
        "nl": "Geen enkele inschrijving is gemarkeerd voor een saldoverschil.",
        "de": "Kein Eintrag ist wegen einer Saldoabweichung markiert.",
        "en": "No entry is marked for a balance gap.",
    },
    "jr_review": {"fr": "Marquer vérifié", "nl": "Als gecontroleerd", "de": "Als geprüft", "en": "Mark as reviewed"},
    "jr_review_tooltip": {
        "fr": "Retirer la marque rouge de l'écriture sélectionnée une fois l'écart vérifié",
        "nl": "De rode markering van de geselecteerde inschrijving verwijderen zodra het verschil is gecontroleerd",
        "de": "Die rote Markierung des ausgewählten Eintrags entfernen, sobald die Abweichung geprüft ist",
        "en": "Remove the red mark from the selected entry once the gap has been checked",
    },
    "jr_review_action": {
        "fr": "marquage d'une écriture comme vérifiée",
        "nl": "markering van een inschrijving als gecontroleerd",
        "de": "Markieren eines Eintrags als geprüft",
        "en": "marking an entry as reviewed",
    },
    "jr_select_to_review": {
        "fr": "Veuillez cliquer sur une ligne du tableau pour la sélectionner avant de la marquer comme vérifiée.",
        "nl": "Klik op een rij van de tabel om ze te selecteren voordat u ze als gecontroleerd markeert.",
        "de": "Klicken Sie auf eine Zeile der Tabelle, um sie auszuwählen, bevor Sie sie als geprüft markieren.",
        "en": "Click a table row to select it before marking it as reviewed.",
    },
    "jr_review_none": {
        "fr": "Cette écriture n'est pas marquée pour un écart de solde.",
        "nl": "Deze inschrijving is niet gemarkeerd voor een saldoverschil.",
        "de": "Dieser Eintrag ist nicht wegen einer Saldoabweichung markiert.",
        "en": "This entry is not marked for a balance gap.",
    },
    # Menus of the journal toolbar
    "jr_menu_checks": {"fr": "Contrôles", "nl": "Controles", "de": "Prüfungen", "en": "Checks"},
    "jr_menu_checks_tooltip": {
        "fr": "Vérifier les écarts de solde et les pièces manquantes",
        "nl": "Saldoverschillen en ontbrekende stukken controleren",
        "de": "Saldoabweichungen und fehlende Belege prüfen",
        "en": "Check the balance gaps and the missing documents",
    },
    "jr_menu_tools": {"fr": "Outils", "nl": "Hulpmiddelen", "de": "Werkzeuge", "en": "Tools"},
    "jr_menu_tools_tooltip": {
        "fr": "Modèles d'import, motifs, renumérotation et solde d'ouverture",
        "nl": "Importsjablonen, redenen, hernummering en beginsaldo",
        "de": "Importvorlagen, Motive, Neunummerierung und Anfangssaldo",
        "en": "Import presets, reasons, renumbering and opening balance",
    },
    # Opening balance of the fiscal year
    "jr_opening_edit": {"fr": "Solde d'ouverture", "nl": "Beginsaldo", "de": "Anfangssaldo", "en": "Opening balance"},
    "jr_opening_edit_tooltip": {
        "fr": "Modifier les soldes de la banque et de la caisse au 01/01",
        "nl": "De saldi van de bank en de kas op 01/01 wijzigen",
        "de": "Die Salden von Bank und Kasse zum 01/01 ändern",
        "en": "Edit the bank and cash balances on 01/01",
    },
    "jr_opening_action": {
        "fr": "modification du solde d'ouverture",
        "nl": "wijziging van het beginsaldo",
        "de": "Änderung des Anfangssaldos",
        "en": "editing the opening balance",
    },
    "jr_opening_edit_title": {
        "fr": "Solde d'ouverture de l'exercice",
        "nl": "Beginsaldo van het boekjaar",
        "de": "Anfangssaldo des Geschäftsjahres",
        "en": "Opening balance of the fiscal year",
    },
    "jr_opening_warning": {
        "fr": "<b>Attention : modifier le solde d'ouverture est une opération sensible.</b><br><br>"
        "Ce solde alimente l'Annexe 7, l'Annexe 8, le bilan et le contrôle des extraits bancaires importés.<br><br>"
        "Voulez-vous continuer ?",
        "nl": "<b>Opgelet: het beginsaldo wijzigen is een gevoelige handeling.</b><br><br>"
        "Dit saldo voedt Bijlage 7, Bijlage 8, de balans en de controle van de geïmporteerde bankuittreksels.<br><br>"
        "Wilt u doorgaan?",
        "de": "<b>Achtung: Die Änderung des Anfangssaldos ist ein sensibler Vorgang.</b><br><br>"
        "Dieser Saldo fließt in Anlage 7, Anlage 8, die Bilanz und die Prüfung der importierten Kontoauszüge ein.<br><br>"
        "Möchten Sie fortfahren?",
        "en": "<b>Warning: editing the opening balance is a sensitive operation.</b><br><br>"
        "This balance feeds Annex 7, Annex 8, the balance sheet and the check of the imported bank statements.<br><br>"
        "Do you want to continue?",
    },
    "jr_opening_saved": {
        "fr": "Soldes d'ouverture enregistrés. Les marques rouges existantes ne sont pas recalculées : "
        "retirez-les avec « Marquer vérifié ».",
        "nl": "Beginsaldi opgeslagen. De bestaande rode markeringen worden niet herberekend: "
        "verwijder ze met «Als gecontroleerd».",
        "de": "Anfangssalden gespeichert. Die vorhandenen roten Markierungen werden nicht neu berechnet: "
        "entfernen Sie sie mit „Als geprüft“.",
        "en": "Opening balances saved. The existing red marks are not recalculated: remove them with 'Mark as reviewed'.",
    },
    "jr_opening_failed": {
        "fr": "Impossible d'enregistrer les soldes d'ouverture.",
        "nl": "De beginsaldi konden niet worden opgeslagen.",
        "de": "Die Anfangssalden konnten nicht gespeichert werden.",
        "en": "Unable to save the opening balances.",
    },
    # Journal search dialog
    "sr_window": {
        "fr": "ASB€L — Recherche Globale et Filtres Avancés (Livre-Journal)",
        "nl": "ASB€L — Globaal Zoeken en Geavanceerde Filters (Dagboek)",
        "de": "ASB€L — Globale Suche und Erweiterte Filter (Journal)",
        "en": "ASB€L — Global Search and Advanced Filters (Journal)",
    },
    "sr_header": {
        "fr": "<b>Consultation et Recherche Avancée dans le Livre-Journal</b>",
        "nl": "<b>Raadpleging en Geavanceerd Zoeken in het Dagboek</b>",
        "de": "<b>Einsicht und Erweiterte Suche im Journal</b>",
        "en": "<b>Browsing and Advanced Search in the Journal</b>",
    },
    "sr_keyword": {"fr": "<b>Mot-clé :</b>", "nl": "<b>Trefwoord:</b>", "de": "<b>Stichwort:</b>", "en": "<b>Keyword:</b>"},
    "sr_keyword_hint": {
        "fr": "Chercher dans libellé, tiers, motif, catégorie, note, N° pièce...",
        "nl": "Zoeken in omschrijving, tegenpartij, reden, categorie, nota, stuknr...",
        "de": "Suchen in Bezeichnung, Partei, Motiv, Kategorie, Notiz, Beleg-Nr...",
        "en": "Search in label, counterparty, reason, category, note, document no...",
    },
    "sr_type": {
        "fr": "<b>Type d'écriture :</b>",
        "nl": "<b>Soort inschrijving:</b>",
        "de": "<b>Art des Eintrags:</b>",
        "en": "<b>Entry type:</b>",
    },
    "sr_type_all": {"fr": "Toutes les écritures", "nl": "Alle inschrijvingen", "de": "Alle Einträge", "en": "All entries"},
    "sr_type_income": {"fr": "Recettes uniquement", "nl": "Alleen ontvangsten", "de": "Nur Einnahmen", "en": "Income only"},
    "sr_type_expense": {"fr": "Dépenses uniquement", "nl": "Alleen uitgaven", "de": "Nur Ausgaben", "en": "Expenses only"},
    "sr_from": {"fr": "<b>Période (Du) :</b>", "nl": "<b>Periode (Van):</b>", "de": "<b>Zeitraum (Von):</b>", "en": "<b>Period (From):</b>"},
    "sr_to": {"fr": "<b>(Au) :</b>", "nl": "<b>(Tot):</b>", "de": "<b>(Bis):</b>", "en": "<b>(To):</b>"},
    "sr_date_hint": {"fr": "AAAA-MM-JJ", "nl": "JJJJ-MM-DD", "de": "JJJJ-MM-TT", "en": "YYYY-MM-DD"},
    "sr_q1": {"fr": "Q1 (Jan-Mar)", "nl": "K1 (jan-mrt)", "de": "Q1 (Jan-Mär)", "en": "Q1 (Jan-Mar)"},
    "sr_q2": {"fr": "Q2 (Avr-Juin)", "nl": "K2 (apr-jun)", "de": "Q2 (Apr-Jun)", "en": "Q2 (Apr-Jun)"},
    "sr_q3": {"fr": "Q3 (Juil-Sept)", "nl": "K3 (jul-sep)", "de": "Q3 (Jul-Sep)", "en": "Q3 (Jul-Sep)"},
    "sr_q4": {"fr": "Q4 (Oct-Déc)", "nl": "K4 (okt-dec)", "de": "Q4 (Okt-Dez)", "en": "Q4 (Oct-Dec)"},
    "sr_all_year": {"fr": "Tout l'exercice", "nl": "Heel boekjaar", "de": "Ganzes Jahr", "en": "Whole year"},
    "sr_amount_between": {
        "fr": "<b>Montant (€) entre :</b>",
        "nl": "<b>Bedrag (€) tussen:</b>",
        "de": "<b>Betrag (€) zwischen:</b>",
        "en": "<b>Amount (€) between:</b>",
    },
    "sr_min": {"fr": "Min €", "nl": "Min €", "de": "Min €", "en": "Min €"},
    "sr_max": {"fr": "Max €", "nl": "Max €", "de": "Max €", "en": "Max €"},
    "sr_and": {"fr": "<b>et :</b>", "nl": "<b>en:</b>", "de": "<b>und:</b>", "en": "<b>and:</b>"},
    "sr_reason": {"fr": "<b>Motif :</b>", "nl": "<b>Reden:</b>", "de": "<b>Motiv:</b>", "en": "<b>Reason:</b>"},
    "sr_all_reasons": {"fr": "Tous les motifs", "nl": "Alle redenen", "de": "Alle Motive", "en": "All reasons"},
    "sr_category": {
        "fr": "<b>Sous-catégorie :</b>",
        "nl": "<b>Subcategorie:</b>",
        "de": "<b>Unterkategorie:</b>",
        "en": "<b>Subcategory:</b>",
    },
    "sr_all_categories": {
        "fr": "Toutes les sous-catégories",
        "nl": "Alle subcategorieën",
        "de": "Alle Unterkategorien",
        "en": "All subcategories",
    },
    "sr_apply_tooltip": {
        "fr": "Appliquer les filtres",
        "nl": "De filters toepassen",
        "de": "Die Filter anwenden",
        "en": "Apply the filters",
    },
    "sr_reset": {"fr": "Réinitialiser", "nl": "Herstellen", "de": "Zurücksetzen", "en": "Reset"},
    "sr_reset_tooltip": {
        "fr": "Réinitialiser les filtres",
        "nl": "De filters opnieuw instellen",
        "de": "Die Filter zurücksetzen",
        "en": "Reset the filters",
    },
    "sr_summary_init": {
        "fr": "<b>Résultats :</b> Initialisation...",
        "nl": "<b>Resultaten:</b> Initialisatie...",
        "de": "<b>Ergebnisse:</b> Initialisierung...",
        "en": "<b>Results:</b> Initializing...",
    },
    "sr_empty": {
        "fr": "Aucune écriture ne correspond aux critères de recherche actuels.",
        "nl": "Geen enkele inschrijving beantwoordt aan de huidige zoekcriteria.",
        "de": "Kein Eintrag entspricht den aktuellen Suchkriterien.",
        "en": "No entry matches the current search criteria.",
    },
    "sr_summary": {
        "fr": "<b>Résultats de la recherche :</b> {count} écriture(s) trouvée(s) | Recettes : <b>{income}</b> | "
        "Dépenses : <b>{expense}</b> | Solde Sélection : <b><font color='{color}'>{net}</font></b>",
        "nl": "<b>Zoekresultaten:</b> {count} inschrijving(en) gevonden | Ontvangsten: <b>{income}</b> | "
        "Uitgaven: <b>{expense}</b> | Saldo selectie: <b><font color='{color}'>{net}</font></b>",
        "de": "<b>Suchergebnisse:</b> {count} Eintrag/Einträge gefunden | Einnahmen: <b>{income}</b> | "
        "Ausgaben: <b>{expense}</b> | Saldo Auswahl: <b><font color='{color}'>{net}</font></b>",
        "en": "<b>Search results:</b> {count} entry/entries found | Income: <b>{income}</b> | "
        "Expenses: <b>{expense}</b> | Selection balance: <b><font color='{color}'>{net}</font></b>",
    },
    "sr_export_pdf": {"fr": "Exporter en PDF", "nl": "Exporteren naar PDF", "de": "Als PDF exportieren", "en": "Export to PDF"},
    "sr_export_selection": {
        "fr": "Exporter la sélection en PDF",
        "nl": "De selectie exporteren naar PDF",
        "de": "Die Auswahl als PDF exportieren",
        "en": "Export the selection to PDF",
    },
    "sr_export_title": {"fr": "Export PDF", "nl": "PDF-export", "de": "PDF-Export", "en": "PDF Export"},
    "sr_export_empty": {
        "fr": "Aucune écriture dans les résultats actuels à exporter.",
        "nl": "Geen inschrijving in de huidige resultaten om te exporteren.",
        "de": "Kein Eintrag in den aktuellen Ergebnissen zum Exportieren.",
        "en": "No entry in the current results to export.",
    },
    "sr_pdf_done_title": {
        "fr": "Rapport PDF Généré",
        "nl": "PDF-rapport Gegenereerd",
        "de": "PDF-Bericht Erstellt",
        "en": "PDF Report Generated",
    },
    "sr_pdf_done": {
        "fr": "<b>Rapport PDF enregistré avec succès !</b><br><br><b>Fichier :</b> {path}",
        "nl": "<b>PDF-rapport succesvol opgeslagen!</b><br><br><b>Bestand:</b> {path}",
        "de": "<b>PDF-Bericht erfolgreich gespeichert!</b><br><br><b>Datei:</b> {path}",
        "en": "<b>PDF report saved successfully!</b><br><br><b>File:</b> {path}",
    },
    "sr_delete_confirm": {
        "fr": "Voulez-vous supprimer l'écriture N° {number} ?",
        "nl": "Wilt u inschrijving nr. {number} verwijderen?",
        "de": "Möchten Sie den Eintrag Nr. {number} löschen?",
        "en": "Do you want to delete entry No. {number}?",
    },
    # Reasons and subcategories dialog
    "rs_dialog": {
        "fr": "Gestionnaire des Motifs et Sous-catégories",
        "nl": "Beheer van Redenen en Subcategorieën",
        "de": "Verwaltung von Motiven und Unterkategorien",
        "en": "Reasons and Subcategories Manager",
    },
    "rs_header": {
        "fr": "<b>Gestionnaire des Motifs et Sous-catégories d'Opérations</b>",
        "nl": "<b>Beheer van Redenen en Subcategorieën van Verrichtingen</b>",
        "de": "<b>Verwaltung von Motiven und Unterkategorien der Vorgänge</b>",
        "en": "<b>Manager of Transaction Reasons and Subcategories</b>",
    },
    "rs_subtitle": {
        "fr": "<i>Définissez les motifs principaux (natures d'opérations) et associez-y leurs sous-catégories. "
        "Lors de la saisie d'une écriture, le choix du motif adaptera automatiquement la liste des sous-catégories.</i>",
        "nl": "<i>Bepaal de hoofdredenen (aard van de verrichtingen) en koppel er hun subcategorieën aan. "
        "Bij het invoeren van een inschrijving past de keuze van de reden automatisch de lijst van subcategorieën aan.</i>",
        "de": "<i>Legen Sie die Hauptmotive (Arten der Vorgänge) fest und ordnen Sie ihnen ihre Unterkategorien zu. "
        "Bei der Erfassung eines Eintrags passt die Wahl des Motivs die Liste der Unterkategorien automatisch an.</i>",
        "en": "<i>Define the main reasons (natures of transactions) and link their subcategories to them. "
        "When entering an entry, the choice of the reason automatically adapts the list of subcategories.</i>",
    },
    "rs_group": {
        "fr": "Motifs et Sous-catégories associées",
        "nl": "Redenen en Gekoppelde Subcategorieën",
        "de": "Motive und Zugeordnete Unterkategorien",
        "en": "Reasons and Linked Subcategories",
    },
    "rs_reasons_label": {
        "fr": "<b>Motifs d'opérations (Natures) :</b>",
        "nl": "<b>Redenen van verrichtingen (Aard):</b>",
        "de": "<b>Motive der Vorgänge (Arten):</b>",
        "en": "<b>Transaction reasons (Natures):</b>",
    },
    "rs_categories_label": {
        "fr": "<b>Sous-catégories rattachées :</b>",
        "nl": "<b>Gekoppelde subcategorieën:</b>",
        "de": "<b>Zugeordnete Unterkategorien:</b>",
        "en": "<b>Linked subcategories:</b>",
    },
    "rs_load_preset": {"fr": "Charger un modèle...", "nl": "Sjabloon laden...", "de": "Vorlage laden...", "en": "Load a preset..."},
    "rs_load_preset_tooltip": {
        "fr": "Charger un modèle d'activité prédéfini",
        "nl": "Een vooraf gedefinieerd activiteitensjabloon laden",
        "de": "Eine vordefinierte Aktivitätsvorlage laden",
        "en": "Load a predefined activity preset",
    },
    "rs_new_reason": {"fr": "Nouveau Motif", "nl": "Nieuwe Reden", "de": "Neues Motiv", "en": "New Reason"},
    "rs_new_reason_prompt": {
        "fr": "Intitulé du motif principal (ex. Événements et Fêtes) :",
        "nl": "Naam van de hoofdreden (bv. Evenementen en Feesten):",
        "de": "Bezeichnung des Hauptmotivs (z. B. Veranstaltungen und Feste):",
        "en": "Name of the main reason (e.g. Events and Parties):",
    },
    "rs_rename_reason": {"fr": "Renommer Motif", "nl": "Reden Hernoemen", "de": "Motiv Umbenennen", "en": "Rename Reason"},
    "rs_new_name": {
        "fr": "Nouveau nom pour '{name}' :",
        "nl": "Nieuwe naam voor '{name}':",
        "de": "Neuer Name für '{name}':",
        "en": "New name for '{name}':",
    },
    "rs_delete_reason": {"fr": "Suppression Motif", "nl": "Reden Verwijderen", "de": "Motiv Löschen", "en": "Delete Reason"},
    "rs_delete_reason_confirm": {
        "fr": "Supprimer le motif '{reason}' et ses sous-catégories ?",
        "nl": "De reden '{reason}' en haar subcategorieën verwijderen?",
        "de": "Das Motiv '{reason}' und seine Unterkategorien löschen?",
        "en": "Delete the reason '{reason}' and its subcategories?",
    },
    "rs_select_reason": {
        "fr": "Veuillez d'abord sélectionner un motif dans la liste de gauche.",
        "nl": "Selecteer eerst een reden in de lijst links.",
        "de": "Wählen Sie zuerst ein Motiv in der linken Liste aus.",
        "en": "Please first select a reason in the left list.",
    },
    "rs_new_category": {
        "fr": "Nouvelle Sous-catégorie",
        "nl": "Nieuwe Subcategorie",
        "de": "Neue Unterkategorie",
        "en": "New Subcategory",
    },
    "rs_new_category_prompt": {
        "fr": "Sous-catégorie à ajouter sous '{reason}' :",
        "nl": "Subcategorie om toe te voegen onder '{reason}':",
        "de": "Unterkategorie, die unter '{reason}' hinzugefügt wird:",
        "en": "Subcategory to add under '{reason}':",
    },
    "rs_rename_category": {
        "fr": "Renommer Sous-catégorie",
        "nl": "Subcategorie Hernoemen",
        "de": "Unterkategorie Umbenennen",
        "en": "Rename Subcategory",
    },
    "rs_preset_title": {"fr": "Modèle de Motifs", "nl": "Sjabloon van Redenen", "de": "Motivvorlage", "en": "Reasons Preset"},
    "rs_preset_prompt": {
        "fr": "Choisir un modèle d'activité prédéfini :",
        "nl": "Kies een vooraf gedefinieerd activiteitensjabloon:",
        "de": "Wählen Sie eine vordefinierte Aktivitätsvorlage:",
        "en": "Choose a predefined activity preset:",
    },
    "rs_preset_done_title": {"fr": "Modèle Appliqué", "nl": "Sjabloon Toegepast", "de": "Vorlage Angewendet", "en": "Preset Applied"},
    "rs_preset_done": {
        "fr": "Le modèle <b>'{name}'</b> a été importé avec succès !",
        "nl": "Het sjabloon <b>'{name}'</b> is succesvol geïmporteerd!",
        "de": "Die Vorlage <b>'{name}'</b> wurde erfolgreich importiert!",
        "en": "The preset <b>'{name}'</b> was imported successfully!",
    },
    "rs_save_tooltip": {
        "fr": "Enregistrer la structure des motifs et sous-catégories",
        "nl": "De structuur van de redenen en subcategorieën opslaan",
        "de": "Die Struktur der Motive und Unterkategorien speichern",
        "en": "Save the structure of the reasons and subcategories",
    },
    "rs_saved_title": {"fr": "Motifs Enregistrés", "nl": "Redenen Opgeslagen", "de": "Motive Gespeichert", "en": "Reasons Saved"},
    "rs_saved": {
        "fr": "Structure des Motifs et Sous-catégories enregistrée avec succès !",
        "nl": "Structuur van de Redenen en Subcategorieën succesvol opgeslagen!",
        "de": "Struktur der Motive und Unterkategorien erfolgreich gespeichert!",
        "en": "Structure of the Reasons and Subcategories saved successfully!",
    },
    "rs_save_preset": {"fr": "Enregistrer modèle", "nl": "Sjabloon opslaan", "de": "Vorlage speichern", "en": "Save preset"},
    "rs_save_preset_tooltip": {
        "fr": "Enregistrer la liste actuelle comme modèle, réutilisable dans tous les exercices",
        "nl": "De huidige lijst opslaan als sjabloon, herbruikbaar in alle boekjaren",
        "de": "Die aktuelle Liste als Vorlage speichern, wiederverwendbar in allen Geschäftsjahren",
        "en": "Save the current list as a preset, reusable in all the fiscal years",
    },
    "rs_delete_preset": {"fr": "Supprimer modèle", "nl": "Sjabloon wissen", "de": "Vorlage löschen", "en": "Delete preset"},
    "rs_delete_preset_tooltip": {
        "fr": "Supprimer un de vos modèles personnels",
        "nl": "Een van uw persoonlijke sjablonen verwijderen",
        "de": "Eine Ihrer persönlichen Vorlagen löschen",
        "en": "Delete one of your own presets",
    },
    "rs_preset_name_title": {
        "fr": "Enregistrer comme modèle",
        "nl": "Opslaan als sjabloon",
        "de": "Als Vorlage speichern",
        "en": "Save as preset",
    },
    "rs_preset_name_prompt": {
        "fr": "Nom du modèle (ex. Section jeunesse) :",
        "nl": "Naam van het sjabloon (bv. Jeugdafdeling):",
        "de": "Name der Vorlage (z. B. Jugendabteilung):",
        "en": "Name of the preset (e.g. Youth section):",
    },
    "rs_preset_name_empty": {
        "fr": "Le nom du modèle est obligatoire.",
        "nl": "De naam van het sjabloon is verplicht.",
        "de": "Der Name der Vorlage ist erforderlich.",
        "en": "The preset name is required.",
    },
    "rs_preset_name_reserved": {
        "fr": "Ce nom est réservé à un modèle prédéfini.",
        "nl": "Deze naam is voorbehouden aan een vooraf gedefinieerd sjabloon.",
        "de": "Dieser Name ist einer vordefinierten Vorlage vorbehalten.",
        "en": "This name is reserved for a predefined preset.",
    },
    "rs_preset_overwrite": {
        "fr": "Un modèle nommé '{name}' existe déjà. Voulez-vous le remplacer ?",
        "nl": "Er bestaat al een sjabloon met de naam '{name}'. Wilt u het vervangen?",
        "de": "Eine Vorlage namens '{name}' existiert bereits. Möchten Sie sie ersetzen?",
        "en": "A preset named '{name}' already exists. Do you want to replace it?",
    },
    "rs_preset_saved": {
        "fr": "Modèle <b>'{name}'</b> enregistré. Il sera disponible dans tous vos exercices.",
        "nl": "Sjabloon <b>'{name}'</b> opgeslagen. Het is beschikbaar in al uw boekjaren.",
        "de": "Vorlage <b>'{name}'</b> gespeichert. Sie ist in allen Ihren Geschäftsjahren verfügbar.",
        "en": "Preset <b>'{name}'</b> saved. It will be available in all your fiscal years.",
    },
    "rs_preset_delete_title": {
        "fr": "Supprimer un modèle",
        "nl": "Een sjabloon verwijderen",
        "de": "Eine Vorlage löschen",
        "en": "Delete a preset",
    },
    "rs_preset_delete_prompt": {
        "fr": "Modèle à supprimer :",
        "nl": "Te verwijderen sjabloon:",
        "de": "Zu löschende Vorlage:",
        "en": "Preset to delete:",
    },
    "rs_preset_delete_none": {
        "fr": "Aucun modèle personnel n'est enregistré.",
        "nl": "Er is geen persoonlijk sjabloon opgeslagen.",
        "de": "Es ist keine persönliche Vorlage gespeichert.",
        "en": "No personal preset is saved.",
    },
    "rs_preset_delete_confirm": {
        "fr": "Voulez-vous supprimer le modèle '{name}' ?",
        "nl": "Wilt u het sjabloon '{name}' verwijderen?",
        "de": "Möchten Sie die Vorlage '{name}' löschen?",
        "en": "Do you want to delete the preset '{name}'?",
    },
    # Default reasons and reason presets (texts written in the active language when the reasons are created)
    "rr_preset_general": {
        "fr": "Nano-ASBL Générale / École / Parents d'élèves",
        "nl": "Algemene Nano-VZW / School / Oudercomité",
        "de": "Allgemeine Nano-WBO / Schule / Elternverein",
        "en": "General Nano-NPO / School / Parents' association",
    },
    "rr_preset_sport": {
        "fr": "ASBL Sportive et Loisirs",
        "nl": "Sport- en Vrijetijds-VZW",
        "de": "Sport- und Freizeit-WBO",
        "en": "Sports and Leisure NPO",
    },
    "rr_preset_culture": {
        "fr": "ASBL Culturelle et Artistique",
        "nl": "Culturele en Artistieke VZW",
        "de": "Kulturelle und Künstlerische WBO",
        "en": "Cultural and Artistic NPO",
    },
    "rr_dues": {"fr": "Cotisations", "nl": "Bijdragen", "de": "Mitgliedsbeiträge", "en": "Membership dues"},
    "rr_dues_effective": {
        "fr": "Cotisation membre effectif",
        "nl": "Bijdrage werkend lid",
        "de": "Beitrag ordentliches Mitglied",
        "en": "Effective member dues",
    },
    "rr_dues_associate": {
        "fr": "Adhésion membre adhérent",
        "nl": "Toetreding toegetreden lid",
        "de": "Aufnahme beitretendes Mitglied",
        "en": "Associate member fee",
    },
    "rr_dues_support": {"fr": "Cotisation de soutien", "nl": "Steunbijdrage", "de": "Förderbeitrag", "en": "Support contribution"},
    "rr_dues_annual": {"fr": "Appel annuel", "nl": "Jaarlijkse oproep", "de": "Jahresaufruf", "en": "Annual call"},
    "rr_events": {
        "fr": "Événements et Fêtes",
        "nl": "Evenementen en Feesten",
        "de": "Veranstaltungen und Feste",
        "en": "Events and Festivals",
    },
    "rr_events_supplies": {
        "fr": "Achat fournitures et denrées",
        "nl": "Aankoop benodigdheden en voedingswaren",
        "de": "Einkauf von Bedarf und Lebensmitteln",
        "en": "Purchase of supplies and food",
    },
    "rr_events_bar": {
        "fr": "Recette bar et buvette",
        "nl": "Ontvangsten bar en drankstand",
        "de": "Einnahmen Bar und Getränkestand",
        "en": "Bar and refreshment receipts",
    },
    "rr_events_tickets": {
        "fr": "Entrée et Billetterie",
        "nl": "Toegang en ticketverkoop",
        "de": "Eintritt und Ticketverkauf",
        "en": "Admission and ticketing",
    },
    "rr_events_catering": {"fr": "Commande traiteur", "nl": "Bestelling traiteur", "de": "Catering-Bestellung", "en": "Caterer order"},
    "rr_events_drinks": {
        "fr": "Vente boissons et snacks",
        "nl": "Verkoop dranken en snacks",
        "de": "Verkauf von Getränken und Snacks",
        "en": "Sale of drinks and snacks",
    },
    "rr_events_hall": {"fr": "Location de salle", "nl": "Zaalhuur", "de": "Saalmiete", "en": "Hall rental"},
    "rr_supplies": {
        "fr": "Fournitures et Fonctionnement",
        "nl": "Benodigdheden en Werking",
        "de": "Bedarf und Betrieb",
        "en": "Supplies and Operations",
    },
    "rr_supplies_stationery": {
        "fr": "Papeterie et Imprimerie",
        "nl": "Papierwaren en Drukwerk",
        "de": "Schreibwaren und Druck",
        "en": "Stationery and printing",
    },
    "rr_supplies_equipment": {"fr": "Petit équipement", "nl": "Klein materiaal", "de": "Kleinausstattung", "en": "Small equipment"},
    "rr_supplies_misc": {
        "fr": "Achats divers",
        "nl": "Diverse aankopen",
        "de": "Verschiedene Einkäufe",
        "en": "Miscellaneous purchases",
    },
    "rr_supplies_internet": {
        "fr": "Abonnement internet et téléphone",
        "nl": "Abonnement internet en telefoon",
        "de": "Internet- und Telefonabonnement",
        "en": "Internet and telephone subscription",
    },
    "rr_supplies_office": {"fr": "Fournitures de bureau", "nl": "Kantoorbenodigdheden", "de": "Büromaterial", "en": "Office supplies"},
    "rr_admin": {
        "fr": "Assurances et Administration",
        "nl": "Verzekeringen en Administratie",
        "de": "Versicherungen und Verwaltung",
        "en": "Insurance and Administration",
    },
    "rr_admin_insurance": {
        "fr": "Assurance RC et Accident",
        "nl": "Verzekering BA en ongevallen",
        "de": "Haftpflicht- und Unfallversicherung",
        "en": "Liability and accident insurance",
    },
    "rr_admin_gazette": {
        "fr": "Frais de publication Moniteur Belge",
        "nl": "Publicatiekosten Belgisch Staatsblad",
        "de": "Veröffentlichungskosten Belgisches Staatsblatt",
        "en": "Belgian Official Gazette publication fees",
    },
    "rr_admin_postage": {
        "fr": "Frais postaux et timbres",
        "nl": "Postzegels en portokosten",
        "de": "Porto- und Briefmarkenkosten",
        "en": "Postage and stamp fees",
    },
    "rr_admin_registry": {
        "fr": "Honoraires et Greffe",
        "nl": "Erelonen en Griffie",
        "de": "Honorare und Kanzlei",
        "en": "Fees and Court Registry",
    },
    "rr_admin_ubo": {"fr": "Registre UBO", "nl": "UBO-register", "de": "UBO-Register", "en": "UBO register"},
    "rr_bank": {"fr": "Frais bancaires", "nl": "Bankkosten", "de": "Bankgebühren", "en": "Bank charges"},
    "rr_bank_card": {"fr": "Carte de débit", "nl": "Debetkaart", "de": "Debitkarte", "en": "Debit card"},
    "rr_bank_monthly": {
        "fr": "Forfait mensuel de compte",
        "nl": "Maandelijks rekeningforfait",
        "de": "Monatliche Kontopauschale",
        "en": "Monthly account fee",
    },
    "rr_bank_statement": {
        "fr": "Frais d'extrait et tenues de compte",
        "nl": "Uittreksel- en rekeningbeheerkosten",
        "de": "Auszugs- und Kontoführungsgebühren",
        "en": "Statement and account maintenance fees",
    },
    "rr_bank_monthly_short": {"fr": "Forfait mensuel", "nl": "Maandelijks forfait", "de": "Monatspauschale", "en": "Monthly fee"},
    "rr_member_dues": {"fr": "Cotisation membre", "nl": "Lidgeld", "de": "Mitgliedsbeitrag", "en": "Membership dues"},
    "rr_sport_dues": {
        "fr": "Cotisations et Licences",
        "nl": "Bijdragen en Licenties",
        "de": "Mitgliedsbeiträge und Lizenzen",
        "en": "Membership dues and licenses",
    },
    "rr_sport_license": {"fr": "Licence fédération", "nl": "Federatielicentie", "de": "Verbandslizenz", "en": "Federation license"},
    "rr_sport_insurance": {"fr": "Assurance sportive", "nl": "Sportverzekering", "de": "Sportversicherung", "en": "Sports insurance"},
    "rr_sport_competition": {
        "fr": "Compétitions et Stages",
        "nl": "Wedstrijden en Stages",
        "de": "Wettkämpfe und Lager",
        "en": "Competitions and camps",
    },
    "rr_sport_entry": {"fr": "Frais d'inscription", "nl": "Inschrijvingsgeld", "de": "Anmeldegebühren", "en": "Entry fees"},
    "rr_sport_referee": {
        "fr": "Arbitrage et Officiels",
        "nl": "Scheidsrechters en Officials",
        "de": "Schiedsrichter und Offizielle",
        "en": "Referees and officials",
    },
    "rr_sport_camp": {"fr": "Stage vacances", "nl": "Vakantiestage", "de": "Ferienlager", "en": "Holiday camp"},
    "rr_sport_sales": {"fr": "Vente équipements", "nl": "Verkoop uitrusting", "de": "Verkauf von Ausrüstung", "en": "Equipment sales"},
    "rr_sport_facilities": {
        "fr": "Infrastructures et Matériel",
        "nl": "Infrastructuur en Materiaal",
        "de": "Infrastruktur und Material",
        "en": "Facilities and equipment",
    },
    "rr_sport_rent": {
        "fr": "Location salle et terrain",
        "nl": "Huur van zaal en terrein",
        "de": "Saal- und Platzmiete",
        "en": "Hall and field rental",
    },
    "rr_sport_gear": {
        "fr": "Achat matériel sportif",
        "nl": "Aankoop sportmateriaal",
        "de": "Einkauf von Sportmaterial",
        "en": "Purchase of sports equipment",
    },
    "rr_sport_upkeep": {"fr": "Entretien", "nl": "Onderhoud", "de": "Instandhaltung", "en": "Maintenance"},
    "rr_sport_events": {
        "fr": "Événements et Buvette",
        "nl": "Evenementen en Drankstand",
        "de": "Veranstaltungen und Getränkestand",
        "en": "Events and refreshments",
    },
    "rr_sport_tournament": {"fr": "Tournoi annuel", "nl": "Jaarlijks toernooi", "de": "Jährliches Turnier", "en": "Annual tournament"},
    "rr_sport_sponsors": {"fr": "Sponsors", "nl": "Sponsors", "de": "Sponsoren", "en": "Sponsors"},
    "rr_culture_dues": {
        "fr": "Cotisations et Stages",
        "nl": "Bijdragen en Stages",
        "de": "Mitgliedsbeiträge und Kurse",
        "en": "Membership dues and workshops",
    },
    "rr_culture_workshop": {
        "fr": "Frais d'atelier et stage",
        "nl": "Atelier- en stagekosten",
        "de": "Atelier- und Kursgebühren",
        "en": "Workshop and course fees",
    },
    "rr_culture_shows": {
        "fr": "Spectacles et Expositions",
        "nl": "Voorstellingen en Tentoonstellingen",
        "de": "Aufführungen und Ausstellungen",
        "en": "Shows and exhibitions",
    },
    "rr_culture_ticketing": {"fr": "Billetterie", "nl": "Ticketverkoop", "de": "Ticketverkauf", "en": "Ticketing"},
    "rr_culture_rights": {
        "fr": "Droits d'auteur et SABAM",
        "nl": "Auteursrechten en SABAM",
        "de": "Urheberrechte und SABAM",
        "en": "Copyright and SABAM fees",
    },
    "rr_culture_fees": {
        "fr": "Cachets et Remboursements",
        "nl": "Honoraria en Terugbetalingen",
        "de": "Honorare und Erstattungen",
        "en": "Fees and reimbursements",
    },
    "rr_culture_rental": {"fr": "Location matériel", "nl": "Materiaalverhuur", "de": "Materialmiete", "en": "Equipment rental"},
    "rr_culture_comms": {
        "fr": "Communication et Admin",
        "nl": "Communicatie en Administratie",
        "de": "Kommunikation und Verwaltung",
        "en": "Communication and administration",
    },
    "rr_culture_print": {
        "fr": "Impression affiches et flyers",
        "nl": "Drukwerk affiches en flyers",
        "de": "Druck von Plakaten und Flyern",
        "en": "Flyer and leaflet printing",
    },
    "rr_culture_web": {"fr": "Site web et domaine", "nl": "Website en domeinnaam", "de": "Website und Domain", "en": "Website and domain"},
    "rr_culture_grants": {
        "fr": "Subsides et Subventions",
        "nl": "Subsidies en Toelagen",
        "de": "Zuschüsse und Subventionen",
        "en": "Grants and subsidies",
    },
    # Labels of the PCMN accounts (core/regulatory/pcmn_asbel.json)
    "pcmn_600000": {
        "fr": "Achats de marchandises, denrées et fournitures",
        "nl": "Aankoop van goederen, levensmiddelen en benodigdheden",
        "de": "Einkauf von Waren, Lebensmitteln und Bedarf",
        "en": "Purchases of goods, foodstuffs and supplies",
    },
    "pcmn_610000": {
        "fr": "Services et biens divers (Loyer, Énergie, Entretien)",
        "nl": "Diensten en diverse goederen (Huur, Energie, Onderhoud)",
        "de": "Dienstleistungen und verschiedene Güter (Miete, Energie, Instandhaltung)",
        "en": "Services and miscellaneous goods (Rent, Energy, Maintenance)",
    },
    "pcmn_612000": {
        "fr": "Assurances (RC, Incendie, Accidents)",
        "nl": "Verzekeringen (BA, Brand, Ongevallen)",
        "de": "Versicherungen (Haftpflicht, Brand, Unfall)",
        "en": "Insurance (Liability, Fire, Accidents)",
    },
    "pcmn_613000": {
        "fr": "Publications Moniteur Belge, Greffe et Honoraires",
        "nl": "Publicaties Belgisch Staatsblad, Griffie en Erelonen",
        "de": "Veröffentlichungen Belgisches Staatsblatt, Kanzlei und Honorare",
        "en": "Belgian Official Gazette publications, Registry and Fees",
    },
    "pcmn_614000": {
        "fr": "Frais postaux, Télécom et Internet",
        "nl": "Postkosten, Telecom en Internet",
        "de": "Porto-, Telekom- und Internetkosten",
        "en": "Postage, Telecom and Internet fees",
    },
    "pcmn_615000": {
        "fr": "Impression, Papeterie et Communication",
        "nl": "Drukwerk, Papierwaren en Communicatie",
        "de": "Druck, Schreibwaren und Kommunikation",
        "en": "Printing, Stationery and Communication",
    },
    "pcmn_620000": {
        "fr": "Rémunérations et Indemnités Volontaires",
        "nl": "Vergoedingen en Onkostenvergoedingen voor Vrijwilligers",
        "de": "Vergütungen und Aufwandsentschädigungen für Freiwillige",
        "en": "Volunteer Remuneration and Allowances",
    },
    "pcmn_650000": {
        "fr": "Frais financiers et bancaires",
        "nl": "Financiële en bankkosten",
        "de": "Finanz- und Bankkosten",
        "en": "Financial and bank charges",
    },
    "pcmn_660000": {
        "fr": "Dotations aux amortissements et Charges exceptionnelles",
        "nl": "Afschrijvingen en uitzonderlijke kosten",
        "de": "Abschreibungen und außerordentlicher Aufwand",
        "en": "Depreciation and exceptional charges",
    },
    "pcmn_700000": {
        "fr": "Cotisations et adhésions des membres",
        "nl": "Bijdragen en toetredingen van leden",
        "de": "Mitgliedsbeiträge und Aufnahmegebühren",
        "en": "Member dues and membership fees",
    },
    "pcmn_701000": {
        "fr": "Ventes, Buvette, Comptoir et Billetterie",
        "nl": "Verkoop, Drankstand, Kassa en Ticketverkoop",
        "de": "Verkauf, Getränkestand, Kasse und Ticketverkauf",
        "en": "Sales, Refreshment bar, Counter and Ticketing",
    },
    "pcmn_730000": {
        "fr": "Subsides, Subventions et Aides publiques",
        "nl": "Subsidies, Toelagen en Overheidssteun",
        "de": "Zuschüsse, Subventionen und öffentliche Beihilfen",
        "en": "Grants, Subsidies and Public aid",
    },
    "pcmn_740000": {
        "fr": "Dons, Legs et Mécénat",
        "nl": "Giften, Legaten en Mecenaat",
        "de": "Spenden, Vermächtnisse und Mäzenatentum",
        "en": "Donations, Bequests and Patronage",
    },
    "pcmn_750000": {
        "fr": "Produits financiers et divers",
        "nl": "Financiële en diverse opbrengsten",
        "de": "Finanz- und sonstige Erträge",
        "en": "Financial and miscellaneous income",
    },
    # Members screen
    "mb_subtitle": {
        "fr": "<b>Gestion des Membres, Registre Officiel et Cotisations :</b>",
        "nl": "<b>Beheer van de Leden, Officieel Register en Bijdragen:</b>",
        "de": "<b>Verwaltung der Mitglieder, Offizielles Register und Beiträge:</b>",
        "en": "<b>Member Management, Official Register and Dues:</b>",
    },
    "mb_dues_tooltip": {
        "fr": "Ouvrir un e-mail d'appel à cotisation prérempli pour le membre sélectionné",
        "nl": "Een vooraf ingevulde e-mail met bijdrageverzoek openen voor het geselecteerde lid",
        "de": "Eine vorausgefüllte E-Mail mit Beitragsaufruf für das ausgewählte Mitglied öffnen",
        "en": "Open a prefilled dues call e-mail for the selected member",
    },
    "mb_register_tooltip": {
        "fr": "Générer le registre officiel des membres en PDF",
        "nl": "Het officiële ledenregister als PDF genereren",
        "de": "Das offizielle Mitgliederregister als PDF erstellen",
        "en": "Generate the official member register as a PDF",
    },
    "mb_export_tooltip": {
        "fr": "Exporter la liste des contacts au format CSV",
        "nl": "De contactlijst als CSV exporteren",
        "de": "Die Kontaktliste im CSV-Format exportieren",
        "en": "Export the contact list as a CSV file",
    },
    "mb_col_name": {"fr": "Nom / Prénom", "nl": "Naam / Voornaam", "de": "Name / Vorname", "en": "Name / First name"},
    "mb_col_type": {"fr": "Qualité", "nl": "Hoedanigheid", "de": "Eigenschaft", "en": "Status"},
    "mb_col_email": {"fr": "E-mail", "nl": "E-mail", "de": "E-Mail", "en": "E-mail"},
    "mb_col_phone": {"fr": "Téléphone", "nl": "Telefoon", "de": "Telefon", "en": "Phone"},
    "mb_col_address": {"fr": "Adresse", "nl": "Adres", "de": "Adresse", "en": "Address"},
    "mb_col_admission": {"fr": "Date Admission", "nl": "Datum Toelating", "de": "Aufnahmedatum", "en": "Admission Date"},
    "mb_col_dues": {"fr": "Statut Cotisation", "nl": "Status Bijdrage", "de": "Beitragsstatus", "en": "Dues Status"},
    "mb_status_paid": {"fr": "Payé", "nl": "Betaald", "de": "Bezahlt", "en": "Paid"},
    "mb_status_pending": {"fr": "En attente", "nl": "In afwachting", "de": "Ausstehend", "en": "Pending"},
    "mb_status_none": {"fr": "Sans objet", "nl": "Niet van toepassing", "de": "Gegenstandslos", "en": "Not applicable"},
    "mb_register_title": {
        "fr": "Gestion du registre des membres",
        "nl": "Beheer van het ledenregister",
        "de": "Verwaltung des Mitgliederregisters",
        "en": "Management of the member register",
    },
    "mb_edit_title": {"fr": "Édition Membre", "nl": "Lid Bewerken", "de": "Mitglied Bearbeiten", "en": "Edit Member"},
    "mb_none_to_edit": {
        "fr": "Aucun membre enregistré à modifier.",
        "nl": "Er is geen lid geregistreerd om te wijzigen.",
        "de": "Kein Mitglied zum Bearbeiten erfasst.",
        "en": "No member recorded to edit.",
    },
    "mb_select_to_edit": {
        "fr": "Veuillez d'abord sélectionner un membre dans le tableau pour le modifier.",
        "nl": "Selecteer eerst een lid in de tabel om het te wijzigen.",
        "de": "Wählen Sie zuerst ein Mitglied in der Tabelle aus, um es zu bearbeiten.",
        "en": "Please first select a member in the table to edit it.",
    },
    "mb_none_to_delete": {
        "fr": "Aucun membre enregistré à supprimer.",
        "nl": "Er is geen lid geregistreerd om te verwijderen.",
        "de": "Kein Mitglied zum Löschen erfasst.",
        "en": "No member recorded to delete.",
    },
    "mb_delete_confirm_title": {
        "fr": "ASB€L — Confirmation de Suppression",
        "nl": "ASB€L — Bevestiging van Verwijdering",
        "de": "ASB€L — Bestätigung der Löschung",
        "en": "ASB€L — Deletion Confirmation",
    },
    "mb_delete_confirm": {
        "fr": "<b>Voulez-vous supprimer le membre sélectionné :</b><br><br>• {name} ({member_type}) ?",
        "nl": "<b>Wilt u het geselecteerde lid verwijderen:</b><br><br>• {name} ({member_type}) ?",
        "de": "<b>Möchten Sie das ausgewählte Mitglied löschen:</b><br><br>• {name} ({member_type}) ?",
        "en": "<b>Do you want to delete the selected member:</b><br><br>• {name} ({member_type}) ?",
    },
    "mb_select_to_delete": {
        "fr": "Veuillez cliquer sur un membre dans le tableau pour le sélectionner avant de supprimer.",
        "nl": "Klik op een lid in de tabel om het te selecteren vóór het verwijderen.",
        "de": "Klicken Sie vor dem Löschen auf ein Mitglied in der Tabelle, um es auszuwählen.",
        "en": "Click a member in the table to select it before deleting.",
    },
    "mb_none_for_dues": {
        "fr": "Aucun membre enregistré pour générer un appel de cotisation.",
        "nl": "Er is geen lid geregistreerd om een bijdrageverzoek te genereren.",
        "de": "Kein Mitglied erfasst, um einen Beitragsaufruf zu erstellen.",
        "en": "No member recorded to generate a dues call.",
    },
    "mb_select_for_dues": {
        "fr": "Veuillez d'abord sélectionner le membre à qui adresser l'appel de cotisation.",
        "nl": "Selecteer eerst het lid aan wie het bijdrageverzoek moet worden gericht.",
        "de": "Wählen Sie zuerst das Mitglied aus, an das der Beitragsaufruf gerichtet wird.",
        "en": "Please first select the member to whom the dues call is addressed.",
    },
    "mb_action_dues": {
        "fr": "envoi d'un appel à cotisation",
        "nl": "verzending van een bijdrageverzoek",
        "de": "Versand eines Beitragsaufrufs",
        "en": "sending a dues call",
    },
    "mb_dues_zero": {
        "fr": "La cotisation de <b>{name}</b> est à 0 €. Renseignez d'abord son montant dans la fiche du membre.",
        "nl": "De bijdrage van <b>{name}</b> is 0 €. Vul eerst het bedrag in op de ledenfiche.",
        "de": "Der Beitrag von <b>{name}</b> beträgt 0 €. Tragen Sie zuerst den Betrag in der Mitgliedskarte ein.",
        "en": "The dues of <b>{name}</b> are 0 €. Please enter the amount in the member record first.",
    },
    "mb_dues_no_email": {
        "fr": "Aucune adresse e-mail n'est renseignée pour <b>{name}</b>.",
        "nl": "Er is geen e-mailadres ingevuld voor <b>{name}</b>.",
        "de": "Für <b>{name}</b> ist keine E-Mail-Adresse hinterlegt.",
        "en": "No e-mail address is recorded for <b>{name}</b>.",
    },
    "mb_dues_mail_failed": {
        "fr": "Impossible d'ouvrir le logiciel de messagerie par défaut.",
        "nl": "De standaard e-mailtoepassing kon niet worden geopend.",
        "de": "Das Standard-E-Mail-Programm konnte nicht geöffnet werden.",
        "en": "Unable to open the default mail application.",
    },
    "mb_dues_subject": {
        "fr": "Appel à cotisation {year} — {org}",
        "nl": "Bijdrageverzoek {year} — {org}",
        "de": "Beitragsaufruf {year} — {org}",
        "en": "Dues call {year} — {org}",
    },
    "mb_dues_body": {
        "fr": "Bonjour {name},\n\n"
        "Votre cotisation {year} pour {org} s'élève à {amount}.\n\n"
        "Merci de la verser sur le compte suivant :\n"
        "Bénéficiaire : {org}\n"
        "IBAN : {iban}\n"
        "Montant : {amount}\n"
        "Communication structurée : {reference}\n\n"
        "Merci d'indiquer exactement cette communication structurée afin que votre paiement soit reconnu automatiquement.\n\n"
        "Cordialement,\n{org}",
        "nl": "Beste {name},\n\n"
        "Uw bijdrage voor {year} aan {org} bedraagt {amount}.\n\n"
        "Gelieve het bedrag over te schrijven op de volgende rekening:\n"
        "Begunstigde: {org}\n"
        "IBAN: {iban}\n"
        "Bedrag: {amount}\n"
        "Gestructureerde mededeling: {reference}\n\n"
        "Vermeld exact deze gestructureerde mededeling zodat uw betaling automatisch wordt herkend.\n\n"
        "Met vriendelijke groeten,\n{org}",
        "de": "Guten Tag {name},\n\n"
        "Ihr Beitrag {year} für {org} beträgt {amount}.\n\n"
        "Bitte überweisen Sie ihn auf das folgende Konto:\n"
        "Begünstigter: {org}\n"
        "IBAN: {iban}\n"
        "Betrag: {amount}\n"
        "Strukturierte Mitteilung: {reference}\n\n"
        "Bitte geben Sie genau diese strukturierte Mitteilung an, damit Ihre Zahlung automatisch erkannt wird.\n\n"
        "Mit freundlichen Grüßen,\n{org}",
        "en": "Hello {name},\n\n"
        "Your {year} dues for {org} amount to {amount}.\n\n"
        "Please pay them into the following account:\n"
        "Beneficiary: {org}\n"
        "IBAN: {iban}\n"
        "Amount: {amount}\n"
        "Structured communication: {reference}\n\n"
        "Please enter exactly this structured communication so that your payment is recognised automatically.\n\n"
        "Kind regards,\n{org}",
    },
    "mb_none_for_register": {
        "fr": "Aucun membre enregistré pour générer le registre.",
        "nl": "Er is geen lid geregistreerd om het register te genereren.",
        "de": "Kein Mitglied erfasst, um das Register zu erstellen.",
        "en": "No member recorded to generate the register.",
    },
    "mb_register_save": {
        "fr": "Enregistrer le registre officiel des membres",
        "nl": "Het officiële ledenregister opslaan",
        "de": "Das offizielle Mitgliederregister speichern",
        "en": "Save the official member register",
    },
    "mb_register_failed": {
        "fr": "Impossible de générer le registre : {error}",
        "nl": "Het register kon niet worden gegenereerd: {error}",
        "de": "Das Register konnte nicht erstellt werden: {error}",
        "en": "Unable to generate the register: {error}",
    },
    "mb_register_done": {
        "fr": "<b>Registre officiel des membres généré au format PDF !</b><br><br><b>Fichier :</b> {path}",
        "nl": "<b>Officieel ledenregister gegenereerd als PDF!</b><br><br><b>Bestand:</b> {path}",
        "de": "<b>Offizielles Mitgliederregister als PDF erstellt!</b><br><br><b>Datei:</b> {path}",
        "en": "<b>Official member register generated as a PDF!</b><br><br><b>File:</b> {path}",
    },
    "mb_none_to_export": {
        "fr": "Aucun membre à exporter.",
        "nl": "Er zijn geen leden om te exporteren.",
        "de": "Keine Mitglieder zum Exportieren.",
        "en": "No member to export.",
    },
    "mb_export_save": {
        "fr": "Exporter les contacts",
        "nl": "De contacten exporteren",
        "de": "Die Kontakte exportieren",
        "en": "Export the contacts",
    },
    "mb_csv_filter": {"fr": "Fichiers CSV (*.csv)", "nl": "CSV-bestanden (*.csv)", "de": "CSV-Dateien (*.csv)", "en": "CSV files (*.csv)"},
    "mb_export_done": {
        "fr": "<b>Liste de contacts exportée sous :</b><br>{path}",
        "nl": "<b>Contactlijst geëxporteerd naar:</b><br>{path}",
        "de": "<b>Kontaktliste exportiert nach:</b><br>{path}",
        "en": "<b>Contact list exported to:</b><br>{path}",
    },
    "mb_export_failed": {
        "fr": "Erreur lors de l'export : {error}",
        "nl": "Fout bij het exporteren: {error}",
        "de": "Fehler beim Exportieren: {error}",
        "en": "Error during the export: {error}",
    },
    "mb_empty_table": {
        "fr": "Aucun membre enregistré dans cet exercice.",
        "nl": "Geen leden geregistreerd in dit boekjaar.",
        "de": "Keine Mitglieder in diesem Geschäftsjahr erfasst.",
        "en": "No member recorded in this fiscal year.",
    },
    # Member dialogs
    "mb_form_dialog": {"fr": "Fiche Membre", "nl": "Ledenfiche", "de": "Mitgliedskarte", "en": "Member Record"},
    "mb_form_title_edit": {
        "fr": "ASB€L — Modifier une Fiche Membre",
        "nl": "ASB€L — Een Ledenfiche Wijzigen",
        "de": "ASB€L — Eine Mitgliedskarte Ändern",
        "en": "ASB€L — Edit a Member Record",
    },
    "mb_form_title_new": {
        "fr": "ASB€L — Ajouter un Membre au Registre",
        "nl": "ASB€L — Een Lid aan het Register Toevoegen",
        "de": "ASB€L — Ein Mitglied zum Register Hinzufügen",
        "en": "ASB€L — Add a Member to the Register",
    },
    "mb_form_header_edit": {
        "fr": "<b>Modification de la Fiche Membre</b>",
        "nl": "<b>Wijziging van de Ledenfiche</b>",
        "de": "<b>Änderung der Mitgliedskarte</b>",
        "en": "<b>Editing the Member Record</b>",
    },
    "mb_form_header_new": {
        "fr": "<b>Saisie d'un Nouveau Membre au Registre Officiel</b>",
        "nl": "<b>Invoer van een Nieuw Lid in het Officiële Register</b>",
        "de": "<b>Erfassung eines Neuen Mitglieds im Offiziellen Register</b>",
        "en": "<b>Entering a New Member in the Official Register</b>",
    },
    "mb_form_name_hint": {"fr": "ex. Dupont Marc", "nl": "bv. Dupont Marc", "de": "z. B. Dupont Marc", "en": "e.g. Dupont Marc"},
    "mb_form_nn_hint": {
        "fr": "ex. 85.07.15-123.45",
        "nl": "bv. 85.07.15-123.45",
        "de": "z. B. 85.07.15-123.45",
        "en": "e.g. 85.07.15-123.45",
    },
    "mb_form_email_hint": {
        "fr": "ex. marc.dupont@email.be",
        "nl": "bv. marc.dupont@email.be",
        "de": "z. B. marc.dupont@email.be",
        "en": "e.g. marc.dupont@email.be",
    },
    "mb_form_phone_hint": {"fr": "ex. 0470 12 34 56", "nl": "bv. 0470 12 34 56", "de": "z. B. 0470 12 34 56", "en": "e.g. 0470 12 34 56"},
    "mb_form_address_hint": {
        "fr": "ex. Rue de la Station 15, 1000 Bruxelles",
        "nl": "bv. Stationsstraat 15, 1000 Brussel",
        "de": "z. B. Bahnhofstraße 15, 1000 Brüssel",
        "en": "e.g. 15 Station Street, 1000 Brussels",
    },
    "mb_form_name": {"fr": "Nom et Prénom :", "nl": "Naam en Voornaam:", "de": "Name und Vorname:", "en": "Name and First name:"},
    "mb_form_national_number": {
        "fr": "N° Registre National :",
        "nl": "Rijksregisternummer:",
        "de": "Nationalregisternummer:",
        "en": "National Registry Number:",
    },
    "mb_form_role": {"fr": "Qualité / Statut :", "nl": "Hoedanigheid / Status:", "de": "Eigenschaft / Status:", "en": "Status / Capacity:"},
    "mb_form_email": {"fr": "Adresse E-mail :", "nl": "E-mailadres:", "de": "E-Mail-Adresse:", "en": "E-mail address:"},
    "mb_form_phone": {"fr": "Numéro Téléphone :", "nl": "Telefoonnummer:", "de": "Telefonnummer:", "en": "Phone number:"},
    "mb_form_address": {"fr": "Adresse Postale :", "nl": "Postadres:", "de": "Postanschrift:", "en": "Postal address:"},
    "mb_form_admission": {"fr": "Date d'Admission :", "nl": "Datum van Toelating:", "de": "Aufnahmedatum:", "en": "Admission date:"},
    "mb_form_dues_amount": {
        "fr": "Montant Cotisation (€) :",
        "nl": "Bedrag Bijdrage (€):",
        "de": "Beitragsbetrag (€):",
        "en": "Dues amount (€):",
    },
    "mb_form_dues_status": {
        "fr": "Statut Cotisation :",
        "nl": "Status Bijdrage:",
        "de": "Beitragsstatus:",
        "en": "Dues status:",
    },
    "mb_form_save_tooltip": {
        "fr": "Enregistrer la fiche du membre",
        "nl": "De ledenfiche opslaan",
        "de": "Die Mitgliedskarte speichern",
        "en": "Save the member record",
    },
    "mb_form_required_title": {"fr": "Champ Requis", "nl": "Verplicht Veld", "de": "Pflichtfeld", "en": "Required Field"},
    "mb_form_name_required": {
        "fr": "Le nom du membre est obligatoire.",
        "nl": "De naam van het lid is verplicht.",
        "de": "Der Name des Mitglieds ist erforderlich.",
        "en": "The member name is required.",
    },
    "mb_form_nn_invalid": {
        "fr": "Le numéro de registre national est invalide.",
        "nl": "Het rijksregisternummer is ongeldig.",
        "de": "Die Nationalregisternummer ist ungültig.",
        "en": "The national registry number is invalid.",
    },
    "mb_form_saved_title": {"fr": "Membre Enregistré", "nl": "Lid Opgeslagen", "de": "Mitglied Gespeichert", "en": "Member Saved"},
    "mb_form_saved": {
        "fr": "Fiche membre de <b>{name}</b> enregistrée avec succès !",
        "nl": "Ledenfiche van <b>{name}</b> succesvol opgeslagen!",
        "de": "Mitgliedskarte von <b>{name}</b> erfolgreich gespeichert!",
        "en": "Member record of <b>{name}</b> saved successfully!",
    },
    "mb_role_effective": {"fr": "Membre Effectif", "nl": "Werkend Lid", "de": "Ordentliches Mitglied", "en": "Effective Member"},
    "mb_role_director": {"fr": "Administrateur", "nl": "Bestuurder", "de": "Verwalter", "en": "Director"},
    "mb_role_chair": {"fr": "Président", "nl": "Voorzitter", "de": "Vorsitzender", "en": "Chairperson"},
    "mb_role_treasurer": {"fr": "Trésorier", "nl": "Penningmeester", "de": "Schatzmeister", "en": "Treasurer"},
    "mb_role_secretary": {"fr": "Secrétaire", "nl": "Secretaris", "de": "Schriftführer", "en": "Secretary"},
    "mb_role_associate": {
        "fr": "Membre Adhérent",
        "nl": "Toegetreden Lid",
        "de": "Beitretendes Mitglied",
        "en": "Associate Member",
    },
    "mb_role_honorary": {"fr": "Membre d'Honneur", "nl": "Erelid", "de": "Ehrenmitglied", "en": "Honorary Member"},
    "mb_status_due": {"fr": "À payer", "nl": "Te betalen", "de": "Zu zahlen", "en": "To pay"},
    "mb_unnamed": {"fr": "(sans nom)", "nl": "(zonder naam)", "de": "(ohne Namen)", "en": "(unnamed)"},
    "mb_deleted": {
        "fr": "Le membre <b>{name}</b> a été supprimé du registre.",
        "nl": "Het lid <b>{name}</b> is uit het register verwijderd.",
        "de": "Das Mitglied <b>{name}</b> wurde aus dem Register gelöscht.",
        "en": "The member <b>{name}</b> has been deleted from the register.",
    },
    "mb_leave_title": {
        "fr": "ASB€L — Démarches Réglementaires (Moniteur et UBO)",
        "nl": "ASB€L — Wettelijke Formaliteiten (Staatsblad en UBO)",
        "de": "ASB€L — Gesetzliche Formalitäten (Staatsblatt und UBO)",
        "en": "ASB€L — Regulatory Formalities (Gazette and UBO)",
    },
    "mb_leave_text": {
        "fr": "<b>Démarches légales requises ?</b><br><br>"
        "Vous venez de supprimer le membre <b>{name}</b> ({role}).<br>"
        "S'il s'agissait d'un administrateur ou d'un membre effectif, ce départ exige généralement :<br>"
        "• La publication des modifications aux annexes du <b>Moniteur Belge</b> (dépôt électronique via JustAct).<br>"
        "• La mise à jour du <b>Registre UBO</b> (SPF Finances).<br><br>"
        "<b>Voulez-vous ajouter automatiquement un rappel dans votre Échéancier légal ?</b>",
        "nl": "<b>Wettelijke stappen vereist?</b><br><br>"
        "U hebt zopas het lid <b>{name}</b> ({role}) verwijderd.<br>"
        "Was het een bestuurder of een werkend lid, dan vereist dit vertrek meestal:<br>"
        "• De publicatie van de wijzigingen in de bijlagen van het <b>Belgisch Staatsblad</b> (elektronische neerlegging via JustAct).<br>"
        "• De bijwerking van het <b>UBO-register</b> (FOD Financiën).<br><br>"
        "<b>Wilt u automatisch een herinnering toevoegen aan uw wettelijke kalender?</b>",
        "de": "<b>Gesetzliche Schritte erforderlich?</b><br><br>"
        "Sie haben soeben das Mitglied <b>{name}</b> ({role}) gelöscht.<br>"
        "War es ein Verwalter oder ein ordentliches Mitglied, erfordert dieser Austritt in der Regel:<br>"
        "• Die Veröffentlichung der Änderungen in den Anlagen des <b>Belgischen Staatsblatts</b> (elektronische Einreichung über JustAct).<br>"
        "• Die Aktualisierung des <b>UBO-Registers</b> (FÖD Finanzen).<br><br>"
        "<b>Möchten Sie automatisch eine Erinnerung in Ihrem gesetzlichen Fristenkalender hinzufügen?</b>",
        "en": "<b>Legal formalities required?</b><br><br>"
        "You have just deleted the member <b>{name}</b> ({role}).<br>"
        "If this was a director or an effective member, this departure generally requires:<br>"
        "• The publication of the changes in the annexes of the <b>Belgian Official Gazette</b> (electronic filing via JustAct).<br>"
        "• The update of the <b>UBO Register</b> (FPS Finance).<br><br>"
        "<b>Do you want to automatically add a reminder to your legal calendar?</b>",
    },
    "mb_leave_added_title": {
        "fr": "Échéance Légale Ajoutée",
        "nl": "Wettelijke Deadline Toegevoegd",
        "de": "Gesetzliche Frist Hinzugefügt",
        "en": "Legal Deadline Added",
    },
    "mb_leave_added": {
        "fr": "<b>Rappel d'échéance légale ajouté à votre Échéancier !</b><br><br>• Formalité : Publication Moniteur et Registre UBO (Départ de {name})",
        "nl": "<b>Herinnering aan wettelijke deadline toegevoegd aan uw kalender!</b><br><br>"
        "• Formaliteit: Publicatie Staatsblad en UBO-register (Vertrek van {name})",
        "de": "<b>Erinnerung an gesetzliche Frist zu Ihrem Kalender hinzugefügt!</b><br><br>"
        "• Formalität: Veröffentlichung Staatsblatt und UBO-Register (Austritt von {name})",
        "en": "<b>Legal deadline reminder added to your calendar!</b><br><br>• Formality: Gazette publication and UBO Register (Departure of {name})",
    },
    "mb_leave_failed": {
        "fr": "Impossible d'enregistrer l'échéance.",
        "nl": "De deadline kon niet worden opgeslagen.",
        "de": "Die Frist konnte nicht gespeichert werden.",
        "en": "Unable to save the deadline.",
    },
    "mb_leave_deadline_title": {
        "fr": "Mise à jour Moniteur Belge et Registre UBO (Départ de {name})",
        "nl": "Bijwerking Belgisch Staatsblad en UBO-register (Vertrek van {name})",
        "de": "Aktualisierung Belgisches Staatsblatt und UBO-Register (Austritt von {name})",
        "en": "Update of Belgian Official Gazette and UBO Register (Departure of {name})",
    },
    # Campaigns screen
    "cp_subtitle": {
        "fr": "<b>Gestion des Campagnes de Vente, Bons de Commande et Rapprochements :</b>",
        "nl": "<b>Beheer van Verkoopcampagnes, Bestelbonnen en Afstemmingen:</b>",
        "de": "<b>Verwaltung von Verkaufsaktionen, Bestellscheinen und Abgleichen:</b>",
        "en": "<b>Management of Sales Campaigns, Order Forms and Reconciliations:</b>",
    },
    "cp_launch_tooltip": {
        "fr": "Lancer une campagne de précommandes à partir d'un fichier CSV",
        "nl": "Een campagne met voorbestellingen starten vanuit een CSV-bestand",
        "de": "Eine Vorbestellaktion aus einer CSV-Datei starten",
        "en": "Launch a pre-order campaign from a CSV file",
    },
    "cp_summary_tooltip": {
        "fr": "Afficher la synthèse des commandes à transmettre au fournisseur",
        "nl": "Het overzicht van de bestellingen voor de leverancier tonen",
        "de": "Die Übersicht der Bestellungen für den Lieferanten anzeigen",
        "en": "Show the summary of the orders to send to the supplier",
    },
    "cp_delete_tooltip": {
        "fr": "Supprimer une campagne ou un bon de commande",
        "nl": "Een campagne of een bestelbon verwijderen",
        "de": "Eine Aktion oder einen Bestellschein löschen",
        "en": "Delete a campaign or an order form",
    },
    "cp_filter_label": {
        "fr": "<b>Affichage des Campagnes :</b>",
        "nl": "<b>Weergave van de Campagnes:</b>",
        "de": "<b>Anzeige der Aktionen:</b>",
        "en": "<b>Campaigns Display:</b>",
    },
    "cp_filter_active": {
        "fr": "Campagnes Actives (En cours)",
        "nl": "Actieve Campagnes (Lopend)",
        "de": "Aktive Aktionen (Laufend)",
        "en": "Active Campaigns (Ongoing)",
    },
    "cp_filter_closed": {
        "fr": "Campagnes Clôturées (Archivées)",
        "nl": "Afgesloten Campagnes (Gearchiveerd)",
        "de": "Abgeschlossene Aktionen (Archiviert)",
        "en": "Closed Campaigns (Archived)",
    },
    "cp_filter_all": {
        "fr": "Toutes les Campagnes",
        "nl": "Alle Campagnes",
        "de": "Alle Aktionen",
        "en": "All Campaigns",
    },
    "cp_col_client": {"fr": "Client / Contact", "nl": "Klant / Contact", "de": "Kunde / Kontakt", "en": "Customer / Contact"},
    "cp_col_form": {"fr": "Bon Rendu", "nl": "Bon Terugbezorgd", "de": "Schein Zurück", "en": "Form Returned"},
    "cp_col_payment": {"fr": "Statut Paiement", "nl": "Betalingsstatus", "de": "Zahlungsstatus", "en": "Payment Status"},
    "cp_status_paid_transfer": {
        "fr": "Payé (Virement)",
        "nl": "Betaald (overschrijving)",
        "de": "Bezahlt (Überweisung)",
        "en": "Paid (transfer)",
    },
    "cp_closed": {"fr": "Clôturée", "nl": "Afgesloten", "de": "Abgeschlossen", "en": "Closed"},
    "cp_empty_active": {
        "fr": "Aucune campagne active. Clôturez vos précommandes ou basculez le filtre sur 'Toutes'.",
        "nl": "Geen actieve campagne. Sluit uw voorbestellingen af of zet de filter op 'Alle'.",
        "de": "Keine aktive Aktion. Schließen Sie Ihre Vorbestellungen ab oder stellen Sie den Filter auf 'Alle'.",
        "en": "No active campaign. Close your pre-orders or switch the filter to 'All'.",
    },
    "cp_empty_closed": {
        "fr": "Aucune campagne clôturée.",
        "nl": "Geen afgesloten campagne.",
        "de": "Keine abgeschlossene Aktion.",
        "en": "No closed campaign.",
    },
    "cp_empty_all": {
        "fr": "Aucune campagne enregistrée.",
        "nl": "Geen campagne geregistreerd.",
        "de": "Keine Aktion erfasst.",
        "en": "No campaign recorded.",
    },
    "cp_order_deleted": {
        "fr": "La commande a été supprimée avec succès.",
        "nl": "De bestelling is succesvol verwijderd.",
        "de": "Die Bestellung wurde erfolgreich gelöscht.",
        "en": "The order has been deleted successfully.",
    },
    "cp_launch_title": {
        "fr": "Lancement d'une Campagne de Précommandes",
        "nl": "Start van een Campagne met Voorbestellingen",
        "de": "Start einer Vorbestellaktion",
        "en": "Launch of a Pre-order Campaign",
    },
    "cp_match_title": {
        "fr": "Rapprochement bancaire VCS",
        "nl": "Bankafstemming OGM",
        "de": "Bankabgleich mit strukturierter Mitteilung",
        "en": "VCS bank reconciliation",
    },
    "cp_close_title": {
        "fr": "Clôture d'opération",
        "nl": "Afsluiting van een verrichting",
        "de": "Abschluss eines Vorgangs",
        "en": "Closing of an operation",
    },
    # Campaign dialogs — order statuses (the stored values stay in French)
    "cp_status_delivered": {"fr": "Livré", "nl": "Geleverd", "de": "Geliefert", "en": "Delivered"},
    "cp_status_delivered_paid": {
        "fr": "Livré et Payé",
        "nl": "Geleverd en Betaald",
        "de": "Geliefert und Bezahlt",
        "en": "Delivered and Paid",
    },
    "cp_status_cancelled": {"fr": "Annulé", "nl": "Geannuleerd", "de": "Storniert", "en": "Cancelled"},
    "cp_status_done": {"fr": "Effectué", "nl": "Uitgevoerd", "de": "Erledigt", "en": "Done"},
    "cp_status_amount_check": {
        "fr": "Montant à vérifier",
        "nl": "Bedrag te controleren",
        "de": "Betrag zu prüfen",
        "en": "Amount to check",
    },
    "cp_received_amount": {
        "fr": "{label} (reçu : {amount})",
        "nl": "{label} (ontvangen: {amount})",
        "de": "{label} (erhalten: {amount})",
        "en": "{label} (received: {amount})",
    },
    # Campaign dialogs — order editing
    "cp_edit_dialog": {
        "fr": "Modification de Commande",
        "nl": "Wijziging van Bestelling",
        "de": "Änderung der Bestellung",
        "en": "Order Editing",
    },
    "cp_edit_header": {
        "fr": "<b>Modification des Informations de la Commande</b>",
        "nl": "<b>Wijziging van de Gegevens van de Bestelling</b>",
        "de": "<b>Änderung der Angaben zur Bestellung</b>",
        "en": "<b>Editing the Order Details</b>",
    },
    "cp_edit_name": {"fr": "Nom / Client :", "nl": "Naam / Klant:", "de": "Name / Kunde:", "en": "Name / Customer:"},
    "cp_edit_campaign": {
        "fr": "Campagne rattachée :",
        "nl": "Gekoppelde campagne:",
        "de": "Zugeordnete Aktion:",
        "en": "Linked campaign:",
    },
    "cp_edit_amount": {
        "fr": "Montant Total (€) :",
        "nl": "Totaalbedrag (€):",
        "de": "Gesamtbetrag (€):",
        "en": "Total Amount (€):",
    },
    "cp_edit_form_status": {"fr": "Statut du bon :", "nl": "Status van de bon:", "de": "Status des Scheins:", "en": "Order form status:"},
    "cp_edit_payment_status": {
        "fr": "Statut du paiement :",
        "nl": "Status van de betaling:",
        "de": "Zahlungsstatus:",
        "en": "Payment status:",
    },
    "cp_form_dialog": {
        "fr": "Bon de commande rendu",
        "nl": "Bestelbon terugbezorgd",
        "de": "Bestellschein zurück",
        "en": "Order form returned",
    },
    "cp_form_prompt": {
        "fr": "Montant du bon de commande rendu par <b>{name}</b> :",
        "nl": "Bedrag van de bestelbon terugbezorgd door <b>{name}</b>:",
        "de": "Betrag des von <b>{name}</b> zurückgegebenen Bestellscheins:",
        "en": "Amount of the order form returned by <b>{name}</b>:",
    },
    "cp_form_prompt_items": {
        "fr": "Quantités du bon de commande rendu par <b>{name}</b> :",
        "nl": "Hoeveelheden van de bestelbon terugbezorgd door <b>{name}</b>:",
        "de": "Mengen des von <b>{name}</b> zurückgegebenen Bestellscheins:",
        "en": "Quantities on the order form returned by <b>{name}</b>:",
    },
    "cp_edit_auto_total": {
        "fr": "<b>Calcul automatique : {amount}</b> ({count} article(s))",
        "nl": "<b>Automatische berekening: {amount}</b> ({count} artikel(en))",
        "de": "<b>Automatische Berechnung: {amount}</b> ({count} Artikel)",
        "en": "<b>Automatic calculation: {amount}</b> ({count} item(s))",
    },
    "cp_saved_title": {"fr": "Enregistrement", "nl": "Opslag", "de": "Speicherung", "en": "Saving"},
    "cp_saved": {
        "fr": "Fiche de commande mise à jour avec succès !",
        "nl": "Bestelfiche succesvol bijgewerkt!",
        "de": "Bestellkarte erfolgreich aktualisiert!",
        "en": "Order record updated successfully!",
    },
    # Campaign dialogs — launch wizard
    "cp_wizard_dialog": {
        "fr": "Assistant de Création de Bons de Commande",
        "nl": "Wizard voor het Aanmaken van Bestelbonnen",
        "de": "Assistent zur Erstellung von Bestellscheinen",
        "en": "Order Form Creation Wizard",
    },
    "cp_wizard_subtitle": {
        "fr": "<i>Préparez vos précommandes, définissez le catalogue de produits, associez votre modèle PDF et générez les bons avec bulletin et VCS unique.</i>",
        "nl": "<i>Bereid uw voorbestellingen voor, bepaal de productcatalogus, koppel uw PDF-sjabloon en genereer de bonnen met stortingsbulletin en unieke OGM.</i>",
        "de": "<i>Bereiten Sie Ihre Vorbestellungen vor, legen Sie den Produktkatalog fest, ordnen Sie Ihre PDF-Vorlage zu und erstellen Sie die Scheine mit Zahlschein und eindeutiger strukturierter Mitteilung.</i>",
        "en": "<i>Prepare your pre-orders, define the product catalog, link your PDF template and generate the forms with a payment slip and a unique VCS.</i>",
    },
    "cp_wizard_name": {
        "fr": "1. Nom de l'Événement / Motif :",
        "nl": "1. Naam van het Evenement / Reden:",
        "de": "1. Name der Veranstaltung / Motiv:",
        "en": "1. Event Name / Reason:",
    },
    "cp_wizard_name_hint": {
        "fr": "ex: SouperPrintemps2026, VenteMacarons, InscriptionsStage...",
        "nl": "bv. LenteSouper2026, VerkoopMacarons, InschrijvingenStage...",
        "de": "z. B. Fruehlingsessen2026, MakronenVerkauf, StageAnmeldungen...",
        "en": "e.g. SpringDinner2026, MacaronSale, CampRegistrations...",
    },
    "cp_wizard_category": {
        "fr": "Sous-catégorie comptable :",
        "nl": "Boekhoudkundige subcategorie:",
        "de": "Buchhalterische Unterkategorie:",
        "en": "Accounting subcategory:",
    },
    "cp_wizard_category_hint": {
        "fr": "ex: Ventes événements, Restauration, Inscriptions...",
        "nl": "bv. Verkoop evenementen, Catering, Inschrijvingen...",
        "de": "z. B. Veranstaltungsverkäufe, Gastronomie, Anmeldungen...",
        "en": "e.g. Event sales, Catering, Registrations...",
    },
    "cp_wizard_csv": {
        "fr": "2. Fichier CSV des participants :",
        "nl": "2. CSV-bestand van de deelnemers:",
        "de": "2. CSV-Datei der Teilnehmer:",
        "en": "2. Participants CSV file:",
    },
    "cp_wizard_csv_hint": {
        "fr": "Sélectionnez le fichier CSV des participants",
        "nl": "Selecteer het CSV-bestand van de deelnemers",
        "de": "Wählen Sie die CSV-Datei der Teilnehmer",
        "en": "Select the participants CSV file",
    },
    "cp_wizard_browse_csv": {
        "fr": "Parcourir CSV...",
        "nl": "CSV bladeren...",
        "de": "CSV durchsuchen...",
        "en": "Browse CSV...",
    },
    "cp_wizard_pick_csv": {
        "fr": "Sélectionner le fichier CSV des participants",
        "nl": "Het CSV-bestand van de deelnemers selecteren",
        "de": "Die CSV-Datei der Teilnehmer auswählen",
        "en": "Select the participants CSV file",
    },
    "cp_csv_filter": {
        "fr": "Fichiers CSV (*.csv *.txt);;Tous les fichiers (*.*)",
        "nl": "CSV-bestanden (*.csv *.txt);;Alle bestanden (*.*)",
        "de": "CSV-Dateien (*.csv *.txt);;Alle Dateien (*.*)",
        "en": "CSV files (*.csv *.txt);;All files (*.*)",
    },
    "cp_wizard_catalog": {
        "fr": "3. Catalogue Structuré des Produits et Prix (€)",
        "nl": "3. Gestructureerde Catalogus van Producten en Prijzen (€)",
        "de": "3. Strukturierter Katalog der Produkte und Preise (€)",
        "en": "3. Structured Catalog of Products and Prices (€)",
    },
    "cp_wizard_product_hint": {
        "fr": "Désignation du produit (ex. Pain saucisse, Dessert...)",
        "nl": "Naam van het product (bv. Worstenbroodje, Dessert...)",
        "de": "Produktbezeichnung (z. B. Wurstbrötchen, Dessert...)",
        "en": "Product name (e.g. Sausage roll, Dessert...)",
    },
    "cp_wizard_add_tooltip": {
        "fr": "Ajouter au catalogue",
        "nl": "Aan de catalogus toevoegen",
        "de": "Zum Katalog hinzufügen",
        "en": "Add to the catalog",
    },
    "cp_wizard_col_product": {"fr": "Produit / Article", "nl": "Product / Artikel", "de": "Produkt / Artikel", "en": "Product / Item"},
    "cp_wizard_col_price": {"fr": "Prix unitaire (€)", "nl": "Eenheidsprijs (€)", "de": "Stückpreis (€)", "en": "Unit price (€)"},
    "cp_wizard_col_action": {"fr": "Action", "nl": "Actie", "de": "Aktion", "en": "Action"},
    "cp_wizard_product_invalid_title": {
        "fr": "Produit Invalide",
        "nl": "Ongeldig Product",
        "de": "Ungültiges Produkt",
        "en": "Invalid Product",
    },
    "cp_wizard_product_invalid": {
        "fr": "Veuillez entrer le nom du produit (ex: Pain saucisse).",
        "nl": "Voer de naam van het product in (bv. Worstenbroodje).",
        "de": "Geben Sie den Namen des Produkts ein (z. B. Wurstbrötchen).",
        "en": "Please enter the product name (e.g. Sausage roll).",
    },
    "cp_wizard_layout": {
        "fr": "4. Choix du Modèle de Mise en Page (PDF Recto-Verso)",
        "nl": "4. Keuze van het Opmaaksjabloon (PDF Voor- en Achterzijde)",
        "de": "4. Wahl der Layoutvorlage (PDF Vorder- und Rückseite)",
        "en": "4. Choice of the Layout Template (Double-sided PDF)",
    },
    "cp_wizard_model1": {
        "fr": "Modèle 1 : 2 bons par feuille A4 (A4 Paysage — 2 colonnes / découpe)",
        "nl": "Model 1: 2 bonnen per A4-blad (A4 Liggend — 2 kolommen / uitknippen)",
        "de": "Modell 1: 2 Scheine pro A4-Blatt (A4 Querformat — 2 Spalten / Zuschnitt)",
        "en": "Model 1: 2 forms per A4 sheet (A4 Landscape — 2 columns / cutting)",
    },
    "cp_wizard_model1_tooltip": {
        "fr": "Visualiser le Modèle 1",
        "nl": "Model 1 bekijken",
        "de": "Modell 1 anzeigen",
        "en": "View Model 1",
    },
    "cp_wizard_model1_desc": {
        "fr": "• <b>Face Avant (Recto) :</b> 2 bons/descriptifs placés côte à côte (colonne gauche et colonne droite).<br/>"
        "• <b>Face Arrière (Verso) :</b> 2 colonnes d'instructions SEPA (gauche et droite) imprimées sur la moitié supérieure.",
        "nl": "• <b>Voorzijde:</b> 2 bonnen/beschrijvingen naast elkaar (linker- en rechterkolom).<br/>"
        "• <b>Achterzijde:</b> 2 kolommen met SEPA-instructies (links en rechts) afgedrukt op de bovenste helft.",
        "de": "• <b>Vorderseite:</b> 2 Scheine/Beschreibungen nebeneinander (linke und rechte Spalte).<br/>"
        "• <b>Rückseite:</b> 2 Spalten mit SEPA-Anweisungen (links und rechts), gedruckt auf der oberen Hälfte.",
        "en": "• <b>Front (Recto):</b> 2 forms/descriptions side by side (left and right columns).<br/>"
        "• <b>Back (Verso):</b> 2 columns of SEPA instructions (left and right) printed on the upper half.",
    },
    "cp_wizard_model2": {
        "fr": "Modèle 2 : 2 zones Gauche / Droite (A4 Paysage — Découpe verticale)",
        "nl": "Model 2: 2 zones Links / Rechts (A4 Liggend — Verticaal uitknippen)",
        "de": "Modell 2: 2 Zonen Links / Rechts (A4 Querformat — Vertikaler Zuschnitt)",
        "en": "Model 2: 2 Left / Right areas (A4 Landscape — Vertical cutting)",
    },
    "cp_wizard_model2_tooltip": {
        "fr": "Visualiser le Modèle 2",
        "nl": "Model 2 bekijken",
        "de": "Modell 2 anzeigen",
        "en": "View Model 2",
    },
    "cp_wizard_model2_desc": {
        "fr": "• <b>Face Avant (Recto) :</b> Descriptif sur la partie gauche, Bon à découper sur la partie droite.<br/>"
        "• <b>Face Arrière (Verso) :</b> Code QR SEPA et instructions placés à l'arrière droite.",
        "nl": "• <b>Voorzijde:</b> Beschrijving links, uit te knippen bon rechts.<br/>"
        "• <b>Achterzijde:</b> SEPA-QR-code en instructies rechts op de achterzijde.",
        "de": "• <b>Vorderseite:</b> Beschreibung links, abzutrennender Schein rechts.<br/>"
        "• <b>Rückseite:</b> SEPA-QR-Code und Anweisungen rechts auf der Rückseite.",
        "en": "• <b>Front (Recto):</b> Description on the left, form to cut out on the right.<br/>"
        "• <b>Back (Verso):</b> SEPA QR code and instructions placed at the back right.",
    },
    "cp_wizard_model3": {
        "fr": "Modèle 3 : 1 bon par feuille A4 (recto : votre fichier / verso : partie générée)",
        "nl": "Model 3: 1 bon per A4-blad (voorzijde: uw bestand / achterzijde: gegenereerd deel)",
        "de": "Modell 3: 1 Schein pro A4-Blatt (Vorderseite: Ihre Datei / Rückseite: erzeugter Teil)",
        "en": "Model 3: 1 form per A4 sheet (front: your file / back: generated part)",
    },
    "cp_wizard_model3_tooltip": {
        "fr": "Visualiser le Modèle 3",
        "nl": "Model 3 bekijken",
        "de": "Modell 3 anzeigen",
        "en": "View Model 3",
    },
    "cp_wizard_model3_desc": {
        "fr": "• <b>Face Avant (Recto) :</b> votre fichier tel quel, sur toute la page A4.<br/>"
        "• <b>Face Arrière (Verso) :</b> code QR SEPA et instructions centrés dans la moitié supérieure de la page.",
        "nl": "• <b>Voorzijde:</b> uw bestand zoals het is, over de volledige A4-pagina.<br/>"
        "• <b>Achterzijde:</b> SEPA-QR-code en instructies gecentreerd in de bovenste helft van de pagina.",
        "de": "• <b>Vorderseite:</b> Ihre Datei unverändert auf der gesamten A4-Seite.<br/>"
        "• <b>Rückseite:</b> SEPA-QR-Code und Anweisungen zentriert in der oberen Hälfte der Seite.",
        "en": "• <b>Front (Recto):</b> your file as it is, on the whole A4 page.<br/>"
        "• <b>Back (Verso):</b> SEPA QR code and instructions centred in the upper half of the page.",
    },
    "cp_wizard_pdf": {
        "fr": "5. Modèle PDF de fond (Créé par vos soins) :",
        "nl": "5. PDF-achtergrondsjabloon (door uzelf gemaakt):",
        "de": "5. PDF-Hintergrundvorlage (von Ihnen erstellt):",
        "en": "5. Background PDF template (created by you):",
    },
    "cp_wizard_pdf_hint": {
        "fr": "Sélectionnez le fichier PDF modèle de fond de l'association",
        "nl": "Selecteer het PDF-achtergrondsjabloon van de vereniging",
        "de": "Wählen Sie die PDF-Hintergrundvorlage der Vereinigung",
        "en": "Select the background PDF template of the association",
    },
    "cp_wizard_browse_pdf": {
        "fr": "Parcourir PDF...",
        "nl": "PDF bladeren...",
        "de": "PDF durchsuchen...",
        "en": "Browse PDF...",
    },
    "cp_wizard_pick_pdf": {
        "fr": "Sélectionner le fichier PDF modèle de fond",
        "nl": "Het PDF-achtergrondsjabloon selecteren",
        "de": "Die PDF-Hintergrundvorlage auswählen",
        "en": "Select the background PDF template",
    },
    "cp_wizard_pdf_filter": {
        "fr": "Fichiers PDF et Images (*.pdf *.png *.jpg *.jpeg);;Fichiers PDF (*.pdf);;Tous les fichiers (*.*)",
        "nl": "PDF-bestanden en Afbeeldingen (*.pdf *.png *.jpg *.jpeg);;PDF-bestanden (*.pdf);;Alle bestanden (*.*)",
        "de": "PDF-Dateien und Bilder (*.pdf *.png *.jpg *.jpeg);;PDF-Dateien (*.pdf);;Alle Dateien (*.*)",
        "en": "PDF files and Images (*.pdf *.png *.jpg *.jpeg);;PDF files (*.pdf);;All files (*.*)",
    },
    "cp_wizard_pdf_large": {
        "fr": "<b>Fichier PDF modèle volumineux ({size} Ko).</b> Recommandation : moins de 500 Ko.",
        "nl": "<b>Groot PDF-sjabloonbestand ({size} kB).</b> Aanbeveling: minder dan 500 kB.",
        "de": "<b>Große PDF-Vorlagendatei ({size} KB).</b> Empfehlung: weniger als 500 KB.",
        "en": "<b>Large PDF template file ({size} KB).</b> Recommendation: less than 500 KB.",
    },
    "cp_wizard_pdf_valid": {
        "fr": "<b>Modèle valide ({size} Ko)</b>",
        "nl": "<b>Geldig sjabloon ({size} kB)</b>",
        "de": "<b>Gültige Vorlage ({size} KB)</b>",
        "en": "<b>Valid template ({size} KB)</b>",
    },
    "cp_wizard_generate": {
        "fr": "Générer les bons",
        "nl": "Bonnen genereren",
        "de": "Scheine erstellen",
        "en": "Generate forms",
    },
    "cp_wizard_generate_tooltip": {
        "fr": "Générer et exporter les bons de commande (PDF)",
        "nl": "De bestelbonnen genereren en exporteren (PDF)",
        "de": "Die Bestellscheine erstellen und exportieren (PDF)",
        "en": "Generate and export the order forms (PDF)",
    },
    "cp_wizard_info_required": {
        "fr": "Information Requise",
        "nl": "Vereiste Informatie",
        "de": "Angabe Erforderlich",
        "en": "Information Required",
    },
    "cp_wizard_name_required": {
        "fr": "Veuillez indiquer le nom de l'événement / motif.",
        "nl": "Geef de naam van het evenement / de reden op.",
        "de": "Geben Sie den Namen der Veranstaltung / das Motiv an.",
        "en": "Please enter the name of the event / reason.",
    },
    "cp_wizard_file_required": {"fr": "Fichier Requis", "nl": "Bestand Vereist", "de": "Datei Erforderlich", "en": "File Required"},
    "cp_wizard_csv_required": {
        "fr": "Veuillez sélectionner un fichier CSV valide des participants.",
        "nl": "Selecteer een geldig CSV-bestand van de deelnemers.",
        "de": "Wählen Sie eine gültige CSV-Datei der Teilnehmer aus.",
        "en": "Please select a valid CSV file of the participants.",
    },
    "cp_wizard_template_required": {
        "fr": "Modèle Requis",
        "nl": "Sjabloon Vereist",
        "de": "Vorlage Erforderlich",
        "en": "Template Required",
    },
    "cp_wizard_pdf_required": {
        "fr": "Veuillez sélectionner un fichier PDF modèle de fond.",
        "nl": "Selecteer een PDF-achtergrondsjabloon.",
        "de": "Wählen Sie eine PDF-Hintergrundvorlage aus.",
        "en": "Please select a background PDF template file.",
    },
    "cp_wizard_save_pdf": {
        "fr": "Sauvegarder le fichier PDF de Bons de Commande",
        "nl": "Het PDF-bestand met Bestelbonnen opslaan",
        "de": "Die PDF-Datei mit Bestellscheinen speichern",
        "en": "Save the order forms PDF file",
    },
    "cp_progress_window": {
        "fr": "ASB€L — Génération en cours...",
        "nl": "ASB€L — Generatie bezig...",
        "de": "ASB€L — Erstellung läuft...",
        "en": "ASB€L — Generation in progress...",
    },
    "cp_progress_title": {
        "fr": "<b>Génération des bons de commande en cours...</b>",
        "nl": "<b>Generatie van de bestelbonnen bezig...</b>",
        "de": "<b>Erstellung der Bestellscheine läuft...</b>",
        "en": "<b>Generating the order forms...</b>",
    },
    "cp_progress_status": {
        "fr": "Préparation des données et création des QR codes SEPA...",
        "nl": "Voorbereiding van de gegevens en aanmaak van de SEPA-QR-codes...",
        "de": "Vorbereitung der Daten und Erstellung der SEPA-QR-Codes...",
        "en": "Preparing the data and creating the SEPA QR codes...",
    },
    "cp_progress_step": {
        "fr": "Impression du bulletin {current} / {total} participant(s)...",
        "nl": "Afdrukken van bulletin {current} / {total} deelnemer(s)...",
        "de": "Druck des Scheins {current} / {total} Teilnehmer...",
        "en": "Printing form {current} / {total} participant(s)...",
    },
    "cp_done_title": {
        "fr": "Bons de Commande PDF Générés",
        "nl": "PDF-bestelbonnen Gegenereerd",
        "de": "PDF-Bestellscheine Erstellt",
        "en": "PDF Order Forms Generated",
    },
    "cp_done": {
        "fr": "{message}<br><br><b>Fichier PDF enregistré :</b> {name}",
        "nl": "{message}<br><br><b>PDF-bestand opgeslagen:</b> {name}",
        "de": "{message}<br><br><b>PDF-Datei gespeichert:</b> {name}",
        "en": "{message}<br><br><b>PDF file saved:</b> {name}",
    },
    # Campaign dialogs — payment matching and supplier summary
    "cp_match_done": {
        "fr": "<b>{count} paiement(s) rapproché(s) automatiquement !</b>",
        "nl": "<b>{count} betaling(en) automatisch afgestemd!</b>",
        "de": "<b>{count} Zahlung(en) automatisch abgeglichen!</b>",
        "en": "<b>{count} payment(s) reconciled automatically!</b>",
    },
    "cp_match_check": {
        "fr": "<b>{count} paiement(s) à vérifier :</b> le montant reçu ne correspond pas à celui du bon de commande (statut « Montant à vérifier »).",
        "nl": "<b>{count} betaling(en) te controleren:</b> het ontvangen bedrag komt niet overeen met dat van de bestelbon (status «Bedrag te controleren»).",
        "de": "<b>{count} Zahlung(en) zu prüfen:</b> Der erhaltene Betrag entspricht nicht dem des Bestellscheins (Status „Betrag zu prüfen“).",
        "en": "<b>{count} payment(s) to check:</b> the amount received does not match the order form (status \"Amount to check\").",
    },
    "cp_match_none": {
        "fr": "Aucun nouveau paiement correspondant n'a été détecté dans le journal.<br><br>"
        "• Commandes non payées examinées : {orders}<br>• Recettes trouvées dans le journal : {entries}",
        "nl": "In het dagboek is geen nieuwe overeenkomstige betaling gevonden.<br><br>"
        "• Onderzochte niet-betaalde bestellingen: {orders}<br>• Gevonden ontvangsten in het dagboek: {entries}",
        "de": "Im Journal wurde keine neue passende Zahlung erkannt.<br><br>"
        "• Geprüfte unbezahlte Bestellungen: {orders}<br>• Im Journal gefundene Einnahmen: {entries}",
        "en": "No new matching payment was detected in the journal.<br><br>"
        "• Unpaid orders examined: {orders}<br>• Income entries found in the journal: {entries}",
    },
    "cp_summary_none": {
        "fr": "Aucune commande enregistrée pour générer la synthèse fournisseur.",
        "nl": "Geen bestelling geregistreerd om het besteloverzicht te genereren.",
        "de": "Keine Bestellung erfasst, um die Lieferantenübersicht zu erstellen.",
        "en": "No order recorded to generate the supplier summary.",
    },
    "cp_summary_empty": {
        "fr": "Aucune commande passée pour la campagne '{name}' : aucun bon de commande rendu avec un montant.",
        "nl": "Geen bestelling geplaatst voor de campagne '{name}': geen bestelbon met een bedrag terugbezorgd.",
        "de": "Keine Bestellung für die Aktion '{name}' aufgegeben: kein Bestellschein mit Betrag zurückgegeben.",
        "en": "No order placed for the campaign '{name}': no order form handed back with an amount.",
    },
    "cp_summary_prompt": {
        "fr": "Choisissez la campagne à synthétiser :",
        "nl": "Kies de campagne die moet worden samengevat:",
        "de": "Wählen Sie die zusammenzufassende Aktion:",
        "en": "Choose the campaign to summarize:",
    },
    "cp_summary_save": {
        "fr": "Sélectionner l'emplacement de sauvegarde de la Synthèse Fournisseur PDF",
        "nl": "Kies waar het Besteloverzicht Leverancier PDF wordt opgeslagen",
        "de": "Speicherort für die Lieferantenübersicht-PDF wählen",
        "en": "Choose where to save the Supplier Summary PDF",
    },
    "cp_summary_filename": {
        "fr": "Synthese_fournisseur_{slug}.pdf",
        "nl": "Besteloverzicht_{slug}.pdf",
        "de": "Lieferantenuebersicht_{slug}.pdf",
        "en": "Supplier_Summary_{slug}.pdf",
    },
    # Campaign dialogs — closing
    "cp_close_dialog_title": {
        "fr": "Clôture de Campagne",
        "nl": "Afsluiting van Campagne",
        "de": "Abschluss der Aktion",
        "en": "Campaign Closing",
    },
    "cp_close_none": {
        "fr": "Aucune campagne active enregistrée à clôturer.",
        "nl": "Geen actieve campagne geregistreerd om af te sluiten.",
        "de": "Keine aktive Aktion zum Abschließen erfasst.",
        "en": "No active campaign recorded to close.",
    },
    "cp_close_prompt": {
        "fr": "Choisissez la campagne à clôturer définitivement :",
        "nl": "Kies de campagne die definitief moet worden afgesloten:",
        "de": "Wählen Sie die endgültig abzuschließende Aktion:",
        "en": "Choose the campaign to close permanently:",
    },
    "cp_close_unpaid": {
        "fr": "<b>Des commandes de cette campagne ne sont pas soldées :</b><br><br>• Non payées : {pending}<br>• Montant à vérifier : {check}<br><br>"
        "Le bilan de clôture les signalera. Voulez-vous clôturer quand même ?",
        "nl": "<b>Een aantal bestellingen van deze campagne zijn niet vereffend:</b><br><br>• Niet betaald: {pending}<br>• Bedrag te controleren: {check}<br><br>"
        "De afsluitingsbalans zal ze vermelden. Wilt u toch afsluiten?",
        "de": "<b>Einige Bestellungen dieser Aktion sind nicht beglichen:</b><br><br>• Nicht bezahlt: {pending}<br>• Betrag zu prüfen: {check}<br><br>"
        "Die Abschlussbilanz wird sie ausweisen. Möchten Sie trotzdem abschließen?",
        "en": "<b>Some orders of this campaign are not settled:</b><br><br>• Unpaid: {pending}<br>• Amount to check: {check}<br><br>"
        "The closing report will list them. Do you want to close anyway?",
    },
    "cp_close_failed": {
        "fr": "Impossible de créer le bilan de clôture : {error}",
        "nl": "De afsluitingsbalans kon niet worden aangemaakt: {error}",
        "de": "Die Abschlussbilanz konnte nicht erstellt werden: {error}",
        "en": "Unable to create the closing report: {error}",
    },
    "cp_close_save": {
        "fr": "Sélectionner l'emplacement de sauvegarde du Bilan de Clôture PDF",
        "nl": "Kies waar de Afsluitingsbalans PDF wordt opgeslagen",
        "de": "Speicherort für die Abschlussbilanz-PDF wählen",
        "en": "Choose where to save the Closing Report PDF",
    },
    "cp_closed_title": {
        "fr": "Campagne Clôturée",
        "nl": "Campagne Afgesloten",
        "de": "Aktion Abgeschlossen",
        "en": "Campaign Closed",
    },
    "cp_closed_done": {
        "fr": "<b>La campagne '{name}' a été clôturée avec succès !</b><br><br>"
        "<b>Bilan de synthèse numérique généré :</b> {report}<br>"
        "Ce document a été automatiquement rattaché comme pièce justificative aux écritures comptables liées.",
        "nl": "<b>De campagne '{name}' is succesvol afgesloten!</b><br><br>"
        "<b>Digitale samenvattingsbalans gegenereerd:</b> {report}<br>"
        "Dit document is automatisch als bewijsstuk gekoppeld aan de bijbehorende boekingen.",
        "de": "<b>Die Aktion '{name}' wurde erfolgreich abgeschlossen!</b><br><br>"
        "<b>Digitale Abschlussbilanz erstellt:</b> {report}<br>"
        "Dieses Dokument wurde automatisch als Beleg den zugehörigen Buchungseinträgen zugeordnet.",
        "en": "<b>The campaign '{name}' has been closed successfully!</b><br><br>"
        "<b>Digital summary report generated:</b> {report}<br>"
        "This document has been automatically attached as a supporting document to the related accounting entries.",
    },
    # Campaign dialogs — deletion
    "cp_delete_title": {"fr": "Suppression", "nl": "Verwijdering", "de": "Löschen", "en": "Deletion"},
    "cp_delete_none": {
        "fr": "Aucune commande enregistrée à supprimer.",
        "nl": "Geen bestelling geregistreerd om te verwijderen.",
        "de": "Keine Bestellung zum Löschen erfasst.",
        "en": "No order recorded to delete.",
    },
    "cp_delete_dialog": {
        "fr": "Supprimer Campagne ou Bon de Commande",
        "nl": "Campagne of Bestelbon Verwijderen",
        "de": "Aktion oder Bestellschein Löschen",
        "en": "Delete Campaign or Order Form",
    },
    "cp_delete_subtitle": {
        "fr": "<b>Que souhaitez-vous supprimer ?</b><br>Choisissez entre la suppression de la ligne sélectionnée dans le tableau ou d'une campagne entière.",
        "nl": "<b>Wat wilt u verwijderen?</b><br>Kies tussen het verwijderen van de geselecteerde rij in de tabel of van een volledige campagne.",
        "de": "<b>Was möchten Sie löschen?</b><br>Wählen Sie zwischen dem Löschen der in der Tabelle ausgewählten Zeile oder einer ganzen Aktion.",
        "en": "<b>What do you want to delete?</b><br>Choose between deleting the row selected in the table or an entire campaign.",
    },
    "cp_delete_order": {
        "fr": "Supprimer commande",
        "nl": "Bestelling wissen",
        "de": "Bestellung löschen",
        "en": "Delete order",
    },
    "cp_delete_order_tooltip": {
        "fr": "Supprimer la commande de {name}",
        "nl": "De bestelling van {name} verwijderen",
        "de": "Die Bestellung von {name} löschen",
        "en": "Delete the order of {name}",
    },
    "cp_delete_order_none_tooltip": {
        "fr": "Sélectionnez d'abord une ligne dans le tableau des commandes",
        "nl": "Selecteer eerst een rij in de tabel met bestellingen",
        "de": "Wählen Sie zuerst eine Zeile in der Bestelltabelle aus",
        "en": "First select a row in the orders table",
    },
    "cp_delete_campaign_tooltip": {
        "fr": "Supprimer une campagne entière avec toutes ses commandes",
        "nl": "Een volledige campagne met al haar bestellingen verwijderen",
        "de": "Eine ganze Aktion mit allen Bestellungen löschen",
        "en": "Delete an entire campaign with all its orders",
    },
    "cp_delete_confirm_title": {
        "fr": "Confirmation de Suppression",
        "nl": "Bevestiging van Verwijdering",
        "de": "Bestätigung der Löschung",
        "en": "Deletion Confirmation",
    },
    "cp_delete_order_confirm": {
        "fr": "<b>Voulez-vous vraiment supprimer la commande de {name} ?</b>",
        "nl": "<b>Wilt u de bestelling van {name} echt verwijderen?</b>",
        "de": "<b>Möchten Sie die Bestellung von {name} wirklich löschen?</b>",
        "en": "<b>Do you really want to delete the order of {name}?</b>",
    },
    "cp_delete_campaign_title": {
        "fr": "Supprimer une Campagne Entière",
        "nl": "Een Volledige Campagne Verwijderen",
        "de": "Eine Ganze Aktion Löschen",
        "en": "Delete an Entire Campaign",
    },
    "cp_delete_campaign_prompt": {
        "fr": "Choisissez la campagne à supprimer intégralement :",
        "nl": "Kies de campagne die volledig moet worden verwijderd:",
        "de": "Wählen Sie die vollständig zu löschende Aktion:",
        "en": "Choose the campaign to delete entirely:",
    },
    "cp_delete_campaign_confirm_title": {
        "fr": "Confirmation de Suppression d'une Campagne",
        "nl": "Bevestiging van de Verwijdering van een Campagne",
        "de": "Bestätigung der Löschung einer Aktion",
        "en": "Campaign Deletion Confirmation",
    },
    "cp_delete_campaign_confirm": {
        "fr": "<b>Voulez-vous vraiment supprimer TOUTES les commandes de la campagne '{name}' ?</b>",
        "nl": "<b>Wilt u ALLE bestellingen van de campagne '{name}' echt verwijderen?</b>",
        "de": "<b>Möchten Sie ALLE Bestellungen der Aktion '{name}' wirklich löschen?</b>",
        "en": "<b>Do you really want to delete ALL the orders of the campaign '{name}'?</b>",
    },
    "cp_delete_campaign_done_title": {
        "fr": "Suppression de Campagne",
        "nl": "Verwijdering van Campagne",
        "de": "Löschung der Aktion",
        "en": "Campaign Deletion",
    },
    "cp_delete_campaign_done": {
        "fr": "La campagne '{name}' et ses commandes ont été supprimées.",
        "nl": "De campagne '{name}' en haar bestellingen zijn verwijderd.",
        "de": "Die Aktion '{name}' und ihre Bestellungen wurden gelöscht.",
        "en": "The campaign '{name}' and its orders have been deleted.",
    },
    # Nomad files (.pasbel) carrying the campaigns and the counter to another device
    "nm_export_tooltip": {
        "fr": "Créer un fichier nomade (.pasbel) avec les campagnes et le comptoir, à encoder sur un autre appareil",
        "nl": "Een mobiel bestand (.pasbel) met de campagnes en de kassa aanmaken, om op een ander toestel in te voeren",
        "de": "Eine mobile Datei (.pasbel) mit den Aktionen und der Kasse erstellen, um sie auf einem anderen Gerät zu erfassen",
        "en": "Create a nomad file (.pasbel) with the campaigns and the counter, to be filled in on another device",
    },
    "nm_merge_tooltip": {
        "fr": "Fusionner un fichier nomade (.pasbel) encodé sur un autre appareil",
        "nl": "Een op een ander toestel ingevuld mobiel bestand (.pasbel) samenvoegen",
        "de": "Eine auf einem anderen Gerät erfasste mobile Datei (.pasbel) zusammenführen",
        "en": "Merge a nomad file (.pasbel) filled in on another device",
    },
    "nm_filter": {
        "fr": "Fichiers nomades ASB€L (*.pasbel)",
        "nl": "Mobiele ASB€L-bestanden (*.pasbel)",
        "de": "Mobile ASB€L-Dateien (*.pasbel)",
        "en": "ASB€L nomad files (*.pasbel)",
    },
    "nm_default_filename": {
        "fr": "nomade_{year}.pasbel",
        "nl": "mobiel_{year}.pasbel",
        "de": "mobil_{year}.pasbel",
        "en": "nomad_{year}.pasbel",
    },
    "nm_export_title": {"fr": "Export nomade", "nl": "Mobiele export", "de": "Mobiler Export", "en": "Nomad export"},
    "nm_export_save": {
        "fr": "Sélectionner l'emplacement du fichier nomade (.pasbel)",
        "nl": "Kies waar het mobiele bestand (.pasbel) wordt opgeslagen",
        "de": "Speicherort der mobilen Datei (.pasbel) wählen",
        "en": "Choose where to save the nomad file (.pasbel)",
    },
    "nm_export_done": {
        "fr": "<b>Fichier nomade créé avec succès !</b><br><br><b>Emplacement :</b><br>{path}<br><br>"
        "Il contient les campagnes en cours et la session du comptoir. Ouvrez-le avec « Ouvrir » sur l'autre appareil.",
        "nl": "<b>Mobiel bestand succesvol aangemaakt!</b><br><br><b>Locatie:</b><br>{path}<br><br>"
        "Het bevat de lopende campagnes en de kassasessie. Open het met «Openen» op het andere toestel.",
        "de": "<b>Mobile Datei erfolgreich erstellt!</b><br><br><b>Speicherort:</b><br>{path}<br><br>"
        "Sie enthält die laufenden Aktionen und die Kassensitzung. Öffnen Sie sie mit „Öffnen“ auf dem anderen Gerät.",
        "en": "<b>Nomad file created successfully!</b><br><br><b>Location:</b><br>{path}<br><br>"
        "It holds the running campaigns and the counter session. Open it with \"Open\" on the other device.",
    },
    "nm_export_failed": {
        "fr": "Erreur lors de l'export nomade : {error}",
        "nl": "Fout bij de mobiele export: {error}",
        "de": "Fehler beim mobilen Export: {error}",
        "en": "Error during the nomad export: {error}",
    },
    "nm_merge_title": {"fr": "Import nomade", "nl": "Mobiele import", "de": "Mobiler Import", "en": "Nomad import"},
    "nm_merge_done": {
        "fr": "<b>Fusion terminée !</b><br><br>• Commande(s) ajoutée(s) : {added}<br>• Commande(s) mise(s) à jour : {updated}"
        "<br>• Ticket(s) de caisse ajouté(s) : {tickets}",
        "nl": "<b>Samenvoeging voltooid!</b><br><br>• Toegevoegde bestelling(en): {added}<br>• Bijgewerkte bestelling(en): {updated}"
        "<br>• Toegevoegde kasticket(s): {tickets}",
        "de": "<b>Zusammenführung abgeschlossen!</b><br><br>• Hinzugefügte Bestellung(en): {added}<br>• Aktualisierte Bestellung(en): {updated}"
        "<br>• Hinzugefügte Kassenbon(s): {tickets}",
        "en": "<b>Merge completed!</b><br><br>• Order(s) added: {added}<br>• Order(s) updated: {updated}<br>• Counter ticket(s) added: {tickets}",
    },
    "nm_merge_failed": {
        "fr": "Erreur lors de la fusion : {error}",
        "nl": "Fout bij het samenvoegen: {error}",
        "de": "Fehler beim Zusammenführen: {error}",
        "en": "Error during the merge: {error}",
    },
    "nm_not_nomad": {
        "fr": "Ce fichier n'est pas un fichier nomade ASB€L (.pasbel).",
        "nl": "Dit bestand is geen mobiel ASB€L-bestand (.pasbel).",
        "de": "Diese Datei ist keine mobile ASB€L-Datei (.pasbel).",
        "en": "This file is not an ASB€L nomad file (.pasbel).",
    },
    "nm_wrong_year": {
        "fr": "Ce fichier nomade concerne l'exercice {nomad} et non l'exercice {year}.",
        "nl": "Dit mobiele bestand betreft boekjaar {nomad} en niet boekjaar {year}.",
        "de": "Diese mobile Datei betrifft das Geschäftsjahr {nomad} und nicht das Geschäftsjahr {year}.",
        "en": "This nomad file belongs to fiscal year {nomad}, not to fiscal year {year}.",
    },
    "nm_vcs_exhausted": {
        "fr": "Les communications structurées réservées à cet appareil sont épuisées. "
        "Créez un nouveau fichier nomade depuis l'exercice principal.",
        "nl": "De voor dit toestel gereserveerde gestructureerde mededelingen zijn op. "
        "Maak een nieuw mobiel bestand aan vanuit het hoofdboekjaar.",
        "de": "Die für dieses Gerät reservierten strukturierten Mitteilungen sind aufgebraucht. "
        "Erstellen Sie aus dem Haupt-Geschäftsjahr eine neue mobile Datei.",
        "en": "The structured references reserved to this device are used up. Create a new nomad file from the main fiscal year.",
    },
    # Counter screen
    "ct_subtitle": {
        "fr": "<b>Gestion du Comptoir Caisse, Encaissements Directs et Clôture :</b>",
        "nl": "<b>Beheer van de Kassa, Directe Ontvangsten en Afsluiting:</b>",
        "de": "<b>Verwaltung der Kasse, Direkteinzahlungen und Abschluss:</b>",
        "en": "<b>Cash Counter Management, Direct Payments and Closing:</b>",
    },
    "ct_open_tooltip": {
        "fr": "Ouvrir une session de comptoir avec son fond de caisse initial",
        "nl": "Een kassasessie openen met het beginkasgeld",
        "de": "Eine Kassensitzung mit dem Anfangsbestand eröffnen",
        "en": "Open a counter session with its initial float",
    },
    "ct_sale_tooltip": {
        "fr": "Encaisser une vente directe au comptoir",
        "nl": "Een directe verkoop aan de kassa innen",
        "de": "Einen Direktverkauf an der Kasse kassieren",
        "en": "Collect a direct sale at the counter",
    },
    "ct_close_tooltip": {
        "fr": "Clôturer la session et effectuer le comptage de la caisse",
        "nl": "De sessie afsluiten en de kas tellen",
        "de": "Die Sitzung abschließen und die Kasse zählen",
        "en": "Close the session and count the cash",
    },
    "ct_delete_tooltip": {
        "fr": "Supprimer le comptoir et ses ventes",
        "nl": "De kassa en haar verkopen verwijderen",
        "de": "Die Kasse und ihre Verkäufe löschen",
        "en": "Delete the counter and its sales",
    },
    "ct_col_ticket": {"fr": "N° Ticket", "nl": "Ticketnr.", "de": "Ticket-Nr.", "en": "Ticket No."},
    "ct_col_datetime": {"fr": "Date / Heure", "nl": "Datum / Uur", "de": "Datum / Uhrzeit", "en": "Date / Time"},
    "ct_col_description": {
        "fr": "Description / Article",
        "nl": "Beschrijving / Artikel",
        "de": "Beschreibung / Artikel",
        "en": "Description / Item",
    },
    "ct_col_mode": {
        "fr": "Mode Encaissement",
        "nl": "Betaalwijze",
        "de": "Zahlungsart",
        "en": "Payment Method",
    },
    "ct_col_status": {"fr": "Statut Caisse", "nl": "Kasstatus", "de": "Kassenstatus", "en": "Cash Status"},
    "ct_mode_cash": {"fr": "Cash / Espèces", "nl": "Cash / Contant", "de": "Bar / Bargeld", "en": "Cash"},
    "ct_status_collected": {"fr": "Encaissé", "nl": "Geïnd", "de": "Kassiert", "en": "Collected"},
    "ct_status_collected_cash": {
        "fr": "Encaissé Cash",
        "nl": "Cash geïnd",
        "de": "Bar kassiert",
        "en": "Collected (cash)",
    },
    "ct_status_paid_qr": {
        "fr": "Payé (QR SEPA)",
        "nl": "Betaald (SEPA-QR)",
        "de": "Bezahlt (SEPA-QR)",
        "en": "Paid (SEPA QR)",
    },
    "ct_status_initial_float": {
        "fr": "Fond Initial",
        "nl": "Beginkasgeld",
        "de": "Anfangsbestand",
        "en": "Initial float",
    },
    "ct_default_detail": {"fr": "Vente comptoir", "nl": "Kassaverkoop", "de": "Kassenverkauf", "en": "Counter sale"},
    "ct_status_title": {"fr": "Statut Comptoir :", "nl": "Kassastatus:", "de": "Kassenstatus:", "en": "Counter Status:"},
    "ct_closed_hint": {
        "fr": "Aucun comptoir ouvert actuellement. Cliquez sur « {button} » pour démarrer une session.",
        "nl": "Momenteel is er geen kassa geopend. Klik op «{button}» om een sessie te starten.",
        "de": "Derzeit ist keine Kasse geöffnet. Klicken Sie auf „{button}“, um eine Sitzung zu starten.",
        "en": 'No counter is currently open. Click "{button}" to start a session.',
    },
    "ct_session_active": {"fr": "Session Active :", "nl": "Actieve Sessie:", "de": "Aktive Sitzung:", "en": "Active Session:"},
    "ct_formula_label": {"fr": "Formule :", "nl": "Formule:", "de": "Formel:", "en": "Formula:"},
    "ct_float_label": {"fr": "Fond Initial :", "nl": "Beginkasgeld:", "de": "Anfangsbestand:", "en": "Initial Float:"},
    "ct_formula_tickets": {
        "fr": "Formule Tickets / Buvette",
        "nl": "Formule Tickets / Drankstand",
        "de": "Formel Tickets / Getränkestand",
        "en": "Tickets / Refreshment Bar Formula",
    },
    "ct_formula_products": {
        "fr": "Formule Produits / Marché",
        "nl": "Formule Producten / Markt",
        "de": "Formel Produkte / Markt",
        "en": "Products / Market Formula",
    },
    "ct_empty_table": {
        "fr": "Aucune vente enregistrée dans ce comptoir.",
        "nl": "Geen verkopen geregistreerd in deze kassa.",
        "de": "Keine Verkäufe in dieser Kasse erfasst.",
        "en": "No sale recorded in this counter.",
    },
    "ct_ticket_deleted": {
        "fr": "L'entrée de caisse a été supprimée avec succès.",
        "nl": "De kasinvoer is succesvol verwijderd.",
        "de": "Der Kasseneintrag wurde erfolgreich gelöscht.",
        "en": "The cash entry has been deleted successfully.",
    },
    "ct_open_title": {
        "fr": "Ouverture du comptoir caisse",
        "nl": "Opening van de kassa",
        "de": "Öffnung der Kasse",
        "en": "Opening of the cash counter",
    },
    "ct_sale_title": {
        "fr": "Encaissement au comptoir caisse",
        "nl": "Inning aan de kassa",
        "de": "Kassieren an der Kasse",
        "en": "Collection at the cash counter",
    },
    "ct_close_title": {
        "fr": "Arrêté et clôture de caisse",
        "nl": "Kasafsluiting",
        "de": "Kassenabschluss und Schließung",
        "en": "Cash count and closing",
    },
    # Counter dialogs — common
    "cd_dialog": {"fr": "Comptoir Caisse", "nl": "Kassa", "de": "Kasse", "en": "Cash Counter"},
    # Counter dialogs — session in progress
    "cd_session_running": {
        "fr": "Session Comptoir en cours",
        "nl": "Kassasessie bezig",
        "de": "Kassensitzung läuft",
        "en": "Counter Session in progress",
    },
    "cd_session_ask": {
        "fr": "<b>Une session de comptoir est actuellement ouverte :</b><br>"
        "<font color='#059669' size='3'><b>{event}</b></font><br><br>"
        "Que souhaitez-vous faire ?",
        "nl": "<b>Er is momenteel een kassasessie geopend:</b><br><font color='#059669' size='3'><b>{event}</b></font><br><br>Wat wilt u doen?",
        "de": "<b>Derzeit ist eine Kassensitzung geöffnet:</b><br><font color='#059669' size='3'><b>{event}</b></font><br><br>Was möchten Sie tun?",
        "en": "<b>A counter session is currently open:</b><br><font color='#059669' size='3'><b>{event}</b></font><br><br>What do you want to do?",
    },
    "cd_new_session": {"fr": "Nouvelle session", "nl": "Nieuwe sessie", "de": "Neue Sitzung", "en": "New session"},
    "cd_new_tooltip": {
        "fr": "Démarrer une nouvelle session (réinitialise la session précédente)",
        "nl": "Een nieuwe sessie starten (herstelt de vorige sessie)",
        "de": "Eine neue Sitzung starten (setzt die vorherige Sitzung zurück)",
        "en": "Start a new session (resets the previous session)",
    },
    "cd_update_session": {
        "fr": "Modifier la session",
        "nl": "Sessie wijzigen",
        "de": "Sitzung ändern",
        "en": "Edit session",
    },
    "cd_update_tooltip": {
        "fr": "Modifier la configuration de la session actuelle",
        "nl": "De configuratie van de huidige sessie wijzigen",
        "de": "Die Konfiguration der aktuellen Sitzung ändern",
        "en": "Edit the configuration of the current session",
    },
    # Counter dialogs — configuration
    "cd_config_window": {
        "fr": "Configuration du Comptoir Caisse",
        "nl": "Configuratie van de Kassa",
        "de": "Konfiguration der Kasse",
        "en": "Cash Counter Configuration",
    },
    "cd_config_header": {
        "fr": "<b>Configuration et Choix de la Formule de Caisse</b>",
        "nl": "<b>Configuratie en Keuze van de Kassaformule</b>",
        "de": "<b>Konfiguration und Wahl der Kassenformel</b>",
        "en": "<b>Configuration and Choice of the Counter Formula</b>",
    },
    "cd_field_event": {
        "fr": "Nom de l'Événement / Stand :",
        "nl": "Naam van het Evenement / Stand:",
        "de": "Name der Veranstaltung / des Stands:",
        "en": "Event / Stand Name:",
    },
    "cd_field_float": {
        "fr": "Fond de Caisse Initial (€) :",
        "nl": "Beginkasgeld (€):",
        "de": "Anfangsbestand der Kasse (€):",
        "en": "Initial Cash Float (€):",
    },
    "cd_formula_choose": {
        "fr": "<b>Sélectionnez la Formule de Caisse :</b>",
        "nl": "<b>Selecteer de Kassaformule:</b>",
        "de": "<b>Wählen Sie die Kassenformel:</b>",
        "en": "<b>Select the Counter Formula:</b>",
    },
    "cd_formula_a": {
        "fr": "Formule A : Caisse Tickets / Buvette (Mode Ultra-Rapide)",
        "nl": "Formule A: Kassa Tickets / Drankstand (Ultrasnelle Modus)",
        "de": "Formel A: Kasse Tickets / Getränkestand (Ultraschneller Modus)",
        "en": "Formula A: Tickets / Refreshment Bar Counter (Ultra-Fast Mode)",
    },
    "cd_formula_a_desc": {
        "fr": "<i>• Tickets de 1 à 3 valeurs définies à l'ouverture : indiquez le nombre de tickets, le montant se calcule seul.<br>"
        "• Paiement en espèces (compté au soir) ou par code QR SEPA.</i>",
        "nl": "<i>• Tickets van 1 tot 3 waarden die bij de opening worden bepaald: geef het aantal tickets op, het bedrag wordt automatisch berekend.<br>"
        "• Betaling in cash (geteld 's avonds) of met SEPA-QR-code.</i>",
        "de": "<i>• Tickets mit 1 bis 3 bei der Eröffnung festgelegten Werten: Geben Sie die Anzahl der Tickets an, der Betrag wird automatisch berechnet.<br>"
        "• Zahlung bar (abends gezählt) oder per SEPA-QR-Code.</i>",
        "en": "<i>• Tickets with 1 to 3 values set at opening: enter the number of tickets, the amount is calculated automatically.<br>"
        "• Payment in cash (counted in the evening) or with a SEPA QR code.</i>",
    },
    "cd_formula_b": {
        "fr": "Formule B : Caisse Produits / Marché (Catalogue et Articles)",
        "nl": "Formule B: Kassa Producten / Markt (Catalogus en Artikelen)",
        "de": "Formel B: Kasse Produkte / Markt (Katalog und Artikel)",
        "en": "Formula B: Products / Market Counter (Catalog and Items)",
    },
    "cd_formula_b_desc": {
        "fr": "<i>• Produits ajoutés par vos soins (nom et prix), panier et calcul automatique du total.<br>"
        "• Règlement immédiat au choix en Cash, QR Code SEPA ou Carte.</i>",
        "nl": "<i>• Producten die u zelf toevoegt (naam en prijs), winkelmandje en automatische berekening van het totaal.<br>"
        "• Onmiddellijke betaling naar keuze in cash, met SEPA-QR-code of met kaart.</i>",
        "de": "<i>• Von Ihnen hinzugefügte Produkte (Name und Preis), Warenkorb und automatische Berechnung der Summe.<br>"
        "• Sofortige Zahlung wahlweise bar, per SEPA-QR-Code oder mit Karte.</i>",
        "en": "<i>• Products you add yourself (name and price), basket and automatic calculation of the total.<br>"
        "• Immediate payment by cash, SEPA QR code or card.</i>",
    },
    "cd_ticket_values_label": {
        "fr": "<b>Valeurs des tickets vendus (0 = inutilisée) :</b>",
        "nl": "<b>Waarden van de verkochte tickets (0 = ongebruikt):</b>",
        "de": "<b>Werte der verkauften Tickets (0 = nicht verwendet):</b>",
        "en": "<b>Values of the tickets sold (0 = unused):</b>",
    },
    "cd_ticket_value_row": {
        "fr": "Valeur du ticket {number} :",
        "nl": "Waarde van ticket {number}:",
        "de": "Wert des Tickets {number}:",
        "en": "Value of ticket {number}:",
    },
    "cd_ticket_values_required": {
        "fr": "Indiquez au moins une valeur de ticket supérieure à 0 € pour la formule Tickets.",
        "nl": "Geef minstens één ticketwaarde groter dan 0 € op voor de formule Tickets.",
        "de": "Geben Sie für die Formel Tickets mindestens einen Ticketwert über 0 € an.",
        "en": "Enter at least one ticket value greater than 0 € for the Tickets formula.",
    },
    "cd_ticket_values_missing": {
        "fr": "Aucune valeur de ticket n'est définie pour cette session. Utilisez « Ouvrir Comptoir » puis « Modifier la session » pour les indiquer.",
        "nl": "Voor deze sessie is geen ticketwaarde bepaald. Gebruik «Kassa Openen» en daarna «Sessie wijzigen» om ze op te geven.",
        "de": "Für diese Sitzung ist kein Ticketwert festgelegt. Verwenden Sie „Kasse Öffnen“ und danach „Sitzung ändern“, um sie anzugeben.",
        "en": 'No ticket value is defined for this session. Use "Open Counter" then "Edit session" to set them.',
    },
    "cd_start_tooltip": {
        "fr": "Valider la configuration de la caisse",
        "nl": "De configuratie van de kassa valideren",
        "de": "Die Konfiguration der Kasse bestätigen",
        "en": "Validate the counter configuration",
    },
    "cd_configured_title": {
        "fr": "Comptoir Configuré",
        "nl": "Kassa Geconfigureerd",
        "de": "Kasse Konfiguriert",
        "en": "Counter Configured",
    },
    "cd_configured": {
        "fr": "<b>Comptoir caisse ouvert avec succès pour '{event}' !</b><br><br>"
        "• <b>Formule choisie :</b> {formula}<br>"
        "• <b>Fond de caisse initial :</b> {initial}",
        "nl": "<b>Kassa succesvol geopend voor '{event}'!</b><br><br>• <b>Gekozen formule:</b> {formula}<br>• <b>Beginkasgeld:</b> {initial}",
        "de": "<b>Kasse erfolgreich geöffnet für '{event}'!</b><br><br>• <b>Gewählte Formel:</b> {formula}<br>• <b>Anfangsbestand der Kasse:</b> {initial}",
        "en": "<b>Cash counter opened successfully for '{event}'!</b><br><br>• <b>Chosen formula:</b> {formula}<br>• <b>Initial cash float:</b> {initial}",
    },
    # Counter dialogs — quick sale (tickets)
    "cd_tickets_window": {
        "fr": "Caisse Tickets / Buvette (Encaissement Rapide)",
        "nl": "Kassa Tickets / Drankstand (Snelle Inning)",
        "de": "Kasse Tickets / Getränkestand (Schnelles Kassieren)",
        "en": "Tickets / Refreshment Bar Counter (Quick Collection)",
    },
    "cd_tickets_header": {
        "fr": "<b>Encaissement Rapide (Buvette / Tickets)</b>",
        "nl": "<b>Snelle Inning (Drankstand / Tickets)</b>",
        "de": "<b>Schnelles Kassieren (Getränkestand / Tickets)</b>",
        "en": "<b>Quick Collection (Refreshment Bar / Tickets)</b>",
    },
    "cd_ticket_row": {
        "fr": "Tickets de {value} :",
        "nl": "Tickets van {value}:",
        "de": "Tickets zu {value}:",
        "en": "Tickets of {value}:",
    },
    "cd_tickets_total": {
        "fr": "<b>Total : {amount}</b>",
        "nl": "<b>Totaal: {amount}</b>",
        "de": "<b>Summe: {amount}</b>",
        "en": "<b>Total: {amount}</b>",
    },
    "cd_reset_short": {"fr": "RAZ", "nl": "Wissen", "de": "Leeren", "en": "Clear"},
    "cd_reset_tooltip": {
        "fr": "Remettre les quantités à zéro",
        "nl": "De hoeveelheden op nul zetten",
        "de": "Die Mengen auf null setzen",
        "en": "Reset the quantities to zero",
    },
    "cd_reset_basket_tooltip": {
        "fr": "Vider le panier",
        "nl": "Het winkelmandje leegmaken",
        "de": "Den Warenkorb leeren",
        "en": "Empty the basket",
    },
    "cd_pay_mode": {
        "fr": "<b>Mode de Règlement :</b>",
        "nl": "<b>Betaalwijze:</b>",
        "de": "<b>Zahlungsart:</b>",
        "en": "<b>Payment Method:</b>",
    },
    "cd_qr_button": {"fr": "QR Code SEPA", "nl": "SEPA-QR-code", "de": "SEPA-QR-Code", "en": "SEPA QR Code"},
    "cd_qr_tooltip": {
        "fr": "Générer le QR code SEPA : le client scanne et paie",
        "nl": "De SEPA-QR-code genereren: de klant scant en betaalt",
        "de": "Den SEPA-QR-Code erzeugen: der Kunde scannt und zahlt",
        "en": "Generate the SEPA QR code: the customer scans and pays",
    },
    "cd_cash_tooltip": {
        "fr": "Paiement en espèces (compté au soir)",
        "nl": "Betaling in cash (geteld 's avonds)",
        "de": "Barzahlung (abends gezählt)",
        "en": "Cash payment (counted in the evening)",
    },
    "cd_amount_positive": {
        "fr": "Le montant doit être supérieur à 0 €.",
        "nl": "Het bedrag moet groter zijn dan 0 €.",
        "de": "Der Betrag muss größer als 0 € sein.",
        "en": "The amount must be greater than 0 €.",
    },
    "cd_cash_sale_title": {"fr": "Vente Espèces", "nl": "Cashverkoop", "de": "Barverkauf", "en": "Cash Sale"},
    "cd_cash_sale": {
        "fr": "<b>{amount} encaissés en liquide !</b><br><br>"
        "<i>Les espèces s'accumulent dans le tiroir-caisse et seront certifiées lors du comptage de clôture.</i>",
        "nl": "<b>{amount} cash geïnd!</b><br><br><i>Het cash geld stapelt zich op in de kassalade en wordt gecertificeerd bij het afsluitingstellen.</i>",
        "de": "<b>{amount} bar kassiert!</b><br><br><i>Das Bargeld sammelt sich in der Kassenlade und wird beim Abschlusszählen bestätigt.</i>",
        "en": "<b>{amount} collected in cash!</b><br><br><i>The cash accumulates in the cash drawer and will be certified during the closing count.</i>",
    },
    # Counter dialogs — products sale (market)
    "cd_products_window": {
        "fr": "Caisse Produits / Marché (Catalogue et Panier)",
        "nl": "Kassa Producten / Markt (Catalogus en Winkelmandje)",
        "de": "Kasse Produkte / Markt (Katalog und Warenkorb)",
        "en": "Products / Market Counter (Catalog and Basket)",
    },
    "cd_products_header": {
        "fr": "<b>Sélection d'Articles et Panier Client</b>",
        "nl": "<b>Selectie van Artikelen en Winkelmandje van de Klant</b>",
        "de": "<b>Artikelauswahl und Warenkorb des Kunden</b>",
        "en": "<b>Item Selection and Customer Basket</b>",
    },
    "cd_catalog_label": {
        "fr": "<b>Produits (un clic ajoute au panier) :</b>",
        "nl": "<b>Producten (een klik voegt toe aan het winkelmandje):</b>",
        "de": "<b>Produkte (ein Klick fügt dem Warenkorb hinzu):</b>",
        "en": "<b>Products (one click adds to the basket):</b>",
    },
    "cd_products_empty": {
        "fr": "Aucun produit pour l'instant : ajoutez-en avec le bouton « Ajouter » ci-dessous.",
        "nl": "Nog geen producten: voeg ze toe met de knop «Toevoegen» hieronder.",
        "de": "Noch keine Produkte: Fügen Sie sie mit der Schaltfläche „Hinzufügen“ unten hinzu.",
        "en": 'No product yet: add some with the "Add" button below.',
    },
    "cd_product_name_hint": {
        "fr": "Nom du produit (ex. Confiture)",
        "nl": "Naam van het product (bv. Jam)",
        "de": "Produktname (z. B. Marmelade)",
        "en": "Product name (e.g. Jam)",
    },
    "cd_add_product_tooltip": {
        "fr": "Ajouter ce produit à la liste et au panier. Vous pouvez en ajouter autant que nécessaire avant de valider la vente.",
        "nl": "Dit product aan de lijst en het winkelmandje toevoegen. U kunt er zoveel toevoegen als nodig vóór u de verkoop bevestigt.",
        "de": "Dieses Produkt der Liste und dem Warenkorb hinzufügen. Sie können beliebig viele hinzufügen, bevor Sie den Verkauf bestätigen.",
        "en": "Add this product to the list and to the basket. You can add as many as needed before validating the sale.",
    },
    "cd_product_invalid": {
        "fr": "Indiquez le nom du produit et un prix supérieur à 0 €.",
        "nl": "Geef de naam van het product en een prijs groter dan 0 € op.",
        "de": "Geben Sie den Produktnamen und einen Preis über 0 € an.",
        "en": "Enter the product name and a price greater than 0 €.",
    },
    "cd_basket_total": {
        "fr": "<b>Total Panier : {amount}</b>",
        "nl": "<b>Totaal Winkelmandje: {amount}</b>",
        "de": "<b>Summe Warenkorb: {amount}</b>",
        "en": "<b>Basket Total: {amount}</b>",
    },
    "cd_pay_method": {"fr": "Mode de Paiement :", "nl": "Betaalwijze:", "de": "Zahlungsart:", "en": "Payment Method:"},
    "cd_mode_qr": {"fr": "QR Code SEPA", "nl": "SEPA-QR-code", "de": "SEPA-QR-Code", "en": "SEPA QR Code"},
    "cd_mode_card": {"fr": "Carte / Terminal", "nl": "Kaart / Terminal", "de": "Karte / Terminal", "en": "Card / Terminal"},
    "cd_basket_button": {"fr": "Encaisser", "nl": "Innen", "de": "Kassieren", "en": "Collect"},
    "cd_basket_tooltip": {
        "fr": "Encaisser le panier",
        "nl": "Het winkelmandje innen",
        "de": "Den Warenkorb kassieren",
        "en": "Collect the basket",
    },
    "cd_basket_empty_title": {"fr": "Panier Vide", "nl": "Leeg Winkelmandje", "de": "Leerer Warenkorb", "en": "Empty Basket"},
    "cd_basket_empty": {
        "fr": "Veuillez ajouter au moins un article au panier.",
        "nl": "Voeg minstens één artikel toe aan het winkelmandje.",
        "de": "Fügen Sie dem Warenkorb mindestens einen Artikel hinzu.",
        "en": "Please add at least one item to the basket.",
    },
    "cd_sale_done_title": {"fr": "Vente Validée", "nl": "Verkoop Gevalideerd", "de": "Verkauf Bestätigt", "en": "Sale Validated"},
    "cd_sale_done": {
        "fr": "<b>Vente de {amount} enregistrée avec succès !</b><br><br><b>Articles :</b> {detail}",
        "nl": "<b>Verkoop van {amount} succesvol geregistreerd!</b><br><br><b>Artikelen:</b> {detail}",
        "de": "<b>Verkauf über {amount} erfolgreich erfasst!</b><br><br><b>Artikel:</b> {detail}",
        "en": "<b>Sale of {amount} recorded successfully!</b><br><br><b>Items:</b> {detail}",
    },
    # Counter dialogs — SEPA QR code payment
    "cd_qr_window": {
        "fr": "Paiement QR Code EPC-SEPA",
        "nl": "Betaling met EPC-SEPA-QR-code",
        "de": "Zahlung per EPC-SEPA-QR-Code",
        "en": "EPC-SEPA QR Code Payment",
    },
    "cd_scan_header": {
        "fr": "<b>Scanner pour Payer — {amount}</b>",
        "nl": "<b>Scannen om te Betalen — {amount}</b>",
        "de": "<b>Zum Bezahlen Scannen — {amount}</b>",
        "en": "<b>Scan to Pay — {amount}</b>",
    },
    "cd_qr_amount": {"fr": "Montant :", "nl": "Bedrag:", "de": "Betrag:", "en": "Amount:"},
    "cd_qr_ref": {
        "fr": "Communication VCS :",
        "nl": "OGM-mededeling:",
        "de": "Strukturierte Mitteilung:",
        "en": "VCS reference:",
    },
    "cd_qr_beneficiary": {"fr": "Bénéficiaire :", "nl": "Begunstigde:", "de": "Begünstigter:", "en": "Beneficiary:"},
    "cd_qr_iban": {"fr": "Compte IBAN :", "nl": "IBAN-rekening:", "de": "IBAN-Konto:", "en": "IBAN account:"},
    "cd_paid_button": {
        "fr": "Paiement reçu",
        "nl": "Betaling ontvangen",
        "de": "Zahlung erhalten",
        "en": "Payment received",
    },
    "cd_paid_tooltip": {
        "fr": "Paiement effectué par le client",
        "nl": "Betaling uitgevoerd door de klant",
        "de": "Zahlung durch den Kunden erfolgt",
        "en": "Payment made by the customer",
    },
    "cd_qr_paid_title": {
        "fr": "Paiement QR Reçu",
        "nl": "QR-betaling Ontvangen",
        "de": "QR-Zahlung Erhalten",
        "en": "QR Payment Received",
    },
    "cd_qr_paid": {
        "fr": "<b>Paiement de {amount} validé avec succès !</b><br>Communication VCS : {ref}",
        "nl": "<b>Betaling van {amount} succesvol gevalideerd!</b><br>OGM-mededeling: {ref}",
        "de": "<b>Zahlung über {amount} erfolgreich bestätigt!</b><br>Strukturierte Mitteilung: {ref}",
        "en": "<b>Payment of {amount} validated successfully!</b><br>VCS reference: {ref}",
    },
    # Counter dialogs — closing and cash count
    "cd_no_sales": {
        "fr": "Aucune vente enregistrée dans la session de caisse actuelle.",
        "nl": "Geen verkoop geregistreerd in de huidige kassasessie.",
        "de": "Kein Verkauf in der aktuellen Kassensitzung erfasst.",
        "en": "No sale recorded in the current counter session.",
    },
    "cd_close_window": {
        "fr": "Clôture et Comptage de Caisse (Feuille d'Arrêté)",
        "nl": "Afsluiting en Telling van de Kassa (Afsluitingsblad)",
        "de": "Kassenabschluss und Zählung (Abschlussblatt)",
        "en": "Counter Closing and Cash Count (Closing Sheet)",
    },
    "cd_close_header": {
        "fr": "<b>Clôture et Décompte Officiel de Caisse (Annexe 8)</b>",
        "nl": "<b>Afsluiting en Officiële Telling van de Kassa (Bijlage 8)</b>",
        "de": "<b>Kassenabschluss und Offizielle Zählung (Anlage 8)</b>",
        "en": "<b>Counter Closing and Official Cash Count (Annex 8)</b>",
    },
    "cd_count_label": {
        "fr": "<b>Décompte physique des pièces et billets dans la caisse :</b>",
        "nl": "<b>Fysieke telling van de munten en biljetten in de kassa:</b>",
        "de": "<b>Physische Zählung der Münzen und Scheine in der Kasse:</b>",
        "en": "<b>Physical count of the coins and banknotes in the cash drawer:</b>",
    },
    "cd_denom_bill": {
        "fr": "Billets {value} €",
        "nl": "Biljetten {value} €",
        "de": "Scheine {value} €",
        "en": "Banknotes {value} €",
    },
    "cd_denom_coin": {
        "fr": "Pièces {value} €",
        "nl": "Munten {value} €",
        "de": "Münzen {value} €",
        "en": "Coins {value} €",
    },
    "cd_denom_change": {
        "fr": "Autres petites pièces (en centimes)",
        "nl": "Overige kleine munten (in cent)",
        "de": "Übrige Kleinmünzen (in Cent)",
        "en": "Other small coins (in cents)",
    },
    "cd_count_summary": {
        "fr": "<b>Espèces Comptées : {counted}</b>&nbsp;|&nbsp; "
        "<b>Recette Nette Cash : <font color='{net_color}'>{net}</font></b>&nbsp;|&nbsp; "
        "<b>TOTAL CERTIFIÉ : <font color='{total_color}'>{total}</font></b>",
        "nl": "<b>Getelde Cash: {counted}</b>&nbsp;|&nbsp; "
        "<b>Netto Cash-ontvangst: <font color='{net_color}'>{net}</font></b>&nbsp;|&nbsp; "
        "<b>GECERTIFICEERD TOTAAL: <font color='{total_color}'>{total}</font></b>",
        "de": "<b>Gezähltes Bargeld: {counted}</b>&nbsp;|&nbsp; "
        "<b>Netto-Bareinnahme: <font color='{net_color}'>{net}</font></b>&nbsp;|&nbsp; "
        "<b>BESTÄTIGTE SUMME: <font color='{total_color}'>{total}</font></b>",
        "en": "<b>Cash Counted: {counted}</b>&nbsp;|&nbsp; "
        "<b>Net Cash Receipts: <font color='{net_color}'>{net}</font></b>&nbsp;|&nbsp; "
        "<b>CERTIFIED TOTAL: <font color='{total_color}'>{total}</font></b>",
    },
    "cd_report_save": {
        "fr": "Sélectionner l'emplacement de sauvegarde de la Feuille de Caisse PDF",
        "nl": "Kies waar het Kasblad PDF wordt opgeslagen",
        "de": "Speicherort für das Kassenblatt-PDF wählen",
        "en": "Choose where to save the Cash Sheet PDF",
    },
    "cd_closed_title": {"fr": "Clôture Validée", "nl": "Afsluiting Gevalideerd", "de": "Abschluss Bestätigt", "en": "Closing Validated"},
    "cd_closed": {
        "fr": "<b>Arrêté de caisse certifié avec succès !</b><br><br>"
        "• <b>Recette Nette Espèces :</b> {net}<br>"
        "• <b>Recette Électronique (QR/Carte) :</b> {electronic}<br>"
        "• <b>RECETTE GLOBALE SESSION :</b> <b>{total}</b><br><br>"
        "<b>Pièce justificative légale générée :</b> {file}",
        "nl": "<b>Kasafsluiting succesvol gecertificeerd!</b><br><br>"
        "• <b>Netto Cash-ontvangst:</b> {net}<br>"
        "• <b>Elektronische ontvangst (QR/Kaart):</b> {electronic}<br>"
        "• <b>GLOBALE ONTVANGST SESSIE:</b> <b>{total}</b><br><br>"
        "<b>Wettelijk bewijsstuk gegenereerd:</b> {file}",
        "de": "<b>Kassenabschluss erfolgreich bestätigt!</b><br><br>"
        "• <b>Netto-Bareinnahme:</b> {net}<br>"
        "• <b>Elektronische Einnahme (QR/Karte):</b> {electronic}<br>"
        "• <b>GESAMTEINNAHME DER SITZUNG:</b> <b>{total}</b><br><br>"
        "<b>Gesetzlicher Beleg erstellt:</b> {file}",
        "en": "<b>Cash count certified successfully!</b><br><br>"
        "• <b>Net Cash Receipts:</b> {net}<br>"
        "• <b>Electronic Receipts (QR/Card):</b> {electronic}<br>"
        "• <b>GLOBAL SESSION RECEIPTS:</b> <b>{total}</b><br><br>"
        "<b>Legal supporting document generated:</b> {file}",
    },
    "cd_close_button": {
        "fr": "Clôturer la caisse",
        "nl": "Kassa afsluiten",
        "de": "Kasse abschließen",
        "en": "Close the counter",
    },
    "cd_close_tooltip": {
        "fr": "Générer la feuille de caisse PDF et clôturer la session",
        "nl": "Het kasblad PDF genereren en de sessie afsluiten",
        "de": "Das Kassenblatt-PDF erstellen und die Sitzung abschließen",
        "en": "Generate the cash sheet PDF and close the session",
    },
    # Counter dialogs — deletion and reset
    "cd_delete_option_title": {
        "fr": "ASB€L — Option de Suppression",
        "nl": "ASB€L — Verwijderingsoptie",
        "de": "ASB€L — Löschoption",
        "en": "ASB€L — Deletion Option",
    },
    "cd_delete_option": {
        "fr": "<b>Que souhaitez-vous supprimer ?</b><br><br>"
        "• <b>Oui :</b> Supprimer uniquement la ligne sélectionnée ({ticket} : {detail})<br>"
        "• <b>Non :</b> Réinitialiser et effacer COMPLÈTEMENT la session du comptoir caisse",
        "nl": "<b>Wat wilt u verwijderen?</b><br><br>"
        "• <b>Ja:</b> Alleen de geselecteerde rij verwijderen ({ticket}: {detail})<br>"
        "• <b>Nee:</b> De kassasessie VOLLEDIG herstellen en wissen",
        "de": "<b>Was möchten Sie löschen?</b><br><br>"
        "• <b>Ja:</b> Nur die ausgewählte Zeile löschen ({ticket}: {detail})<br>"
        "• <b>Nein:</b> Die Kassensitzung VOLLSTÄNDIG zurücksetzen und löschen",
        "en": "<b>What do you want to delete?</b><br><br>"
        "• <b>Yes:</b> Delete only the selected row ({ticket}: {detail})<br>"
        "• <b>No:</b> COMPLETELY reset and erase the counter session",
    },
    "cd_delete_title": {"fr": "Suppression", "nl": "Verwijdering", "de": "Löschen", "en": "Deletion"},
    "cd_line_deleted": {
        "fr": "La ligne sélectionnée a été supprimée.",
        "nl": "De geselecteerde rij is verwijderd.",
        "de": "Die ausgewählte Zeile wurde gelöscht.",
        "en": "The selected row has been deleted.",
    },
    "cd_reset_title": {
        "fr": "ASB€L — Réinitialiser / Effacer le Comptoir",
        "nl": "ASB€L — De Kassa Herstellen / Wissen",
        "de": "ASB€L — Kasse Zurücksetzen / Löschen",
        "en": "ASB€L — Reset / Erase the Counter",
    },
    "cd_reset_confirm": {
        "fr": "<b>Voulez-vous réinitialiser et EFFACER COMPLÈTEMENT le comptoir caisse ?</b><br><br>"
        "Cette action va :<br>"
        "• Effacer toutes les lignes et tickets enregistrés.<br>"
        "• Fermer la session de caisse active.<br>"
        "• Remettre l'affichage du comptoir à zéro.",
        "nl": "<b>Wilt u de kassa herstellen en VOLLEDIG WISSEN?</b><br><br>"
        "Deze actie zal:<br>"
        "• Alle geregistreerde rijen en tickets wissen.<br>"
        "• De actieve kassasessie afsluiten.<br>"
        "• De weergave van de kassa op nul zetten.",
        "de": "<b>Möchten Sie die Kasse zurücksetzen und VOLLSTÄNDIG LÖSCHEN?</b><br><br>"
        "Diese Aktion wird:<br>"
        "• Alle erfassten Zeilen und Tickets löschen.<br>"
        "• Die aktive Kassensitzung schließen.<br>"
        "• Die Anzeige der Kasse auf null setzen.",
        "en": "<b>Do you want to reset and COMPLETELY ERASE the cash counter?</b><br><br>"
        "This action will:<br>"
        "• Erase all the recorded rows and tickets.<br>"
        "• Close the active counter session.<br>"
        "• Reset the counter display to zero.",
    },
    "cd_reset_done_title": {"fr": "Réinitialisation", "nl": "Herstelling", "de": "Zurücksetzen", "en": "Reset"},
    "cd_reset_done": {
        "fr": "Le comptoir caisse a été complètement réinitialisé et fermé.",
        "nl": "De kassa is volledig hersteld en gesloten.",
        "de": "Die Kasse wurde vollständig zurückgesetzt und geschlossen.",
        "en": "The cash counter has been completely reset and closed.",
    },
    # Counter — closing and reconciliation with the journal
    "ct_reconcile_title": {
        "fr": "Rapprochement du comptoir caisse",
        "nl": "Afstemming van de kassa",
        "de": "Abgleich der Kasse",
        "en": "Reconciliation of the cash counter",
    },
    "ct_reconcile_tooltip": {
        "fr": "Relier la clôture et les paiements QR du comptoir aux opérations importées dans le journal, et leur joindre la feuille de caisse",
        "nl": "De afsluiting en de QR-betalingen van de kassa koppelen aan de in het dagboek geïmporteerde verrichtingen en er het kasblad aan toevoegen",
        "de": "Den Kassenabschluss und die QR-Zahlungen der Kasse mit den ins Journal importierten Vorgängen verknüpfen und ihnen das Kassenblatt beifügen",
        "en": "Link the counter closing and the QR payments to the operations imported into the journal, and attach the cash sheet to them",
    },
    "ct_closed_pending": {
        "fr": "Session clôturée : {event} (le {date}). Rapprochement avec le journal en attente : importez les opérations bancaires, puis cliquez sur « {button} ».",
        "nl": "Sessie afgesloten: {event} (op {date}). Afstemming met het dagboek in afwachting: importeer de bankverrichtingen en klik daarna op «{button}».",
        "de": "Sitzung abgeschlossen: {event} (am {date}). Abgleich mit dem Journal ausstehend: Importieren Sie die Bankvorgänge und klicken Sie dann auf „{button}“.",
        "en": 'Session closed: {event} (on {date}). Reconciliation with the journal pending: import the bank operations, then click "{button}".',
    },
    "ct_closed_done": {
        "fr": "Session clôturée : {event} (le {date}). Tout est rapproché avec le journal.",
        "nl": "Sessie afgesloten: {event} (op {date}). Alles is afgestemd met het dagboek.",
        "de": "Sitzung abgeschlossen: {event} (am {date}). Alles ist mit dem Journal abgeglichen.",
        "en": "Session closed: {event} (on {date}). Everything is reconciled with the journal.",
    },
    "cd_not_open": {
        "fr": "Aucune session de comptoir n'est ouverte (elle est clôturée ou n'a pas été ouverte). "
        "Pour la rouvrir, utilisez « Ouvrir Comptoir » puis « Modifier la session ».",
        "nl": "Er is geen kassasessie geopend (ze is afgesloten of niet geopend). "
        "Om ze te heropenen, gebruikt u «Kassa Openen» en daarna «Sessie wijzigen».",
        "de": "Es ist keine Kassensitzung geöffnet (sie ist abgeschlossen oder wurde nicht geöffnet). "
        "Um sie wieder zu öffnen, verwenden Sie „Kasse Öffnen“ und danach „Sitzung ändern“.",
        "en": 'No counter session is open (it is closed or has not been opened). To reopen it, use "Open Counter" then "Edit session".',
    },
    "cd_close_nomad": {
        "fr": "La clôture de la caisse ne se fait pas dans un fichier nomade : fusionnez-le d'abord dans l'exercice principal avec « Import Nomade », puis clôturez-y le comptoir.",
        "nl": "De kassa wordt niet in een mobiel bestand afgesloten: voeg het eerst samen met het hoofdboekjaar via «Mobiele Import» en sluit de kassa daarna daar af.",
        "de": "Der Kassenabschluss erfolgt nicht in einer mobilen Datei: Führen Sie sie zuerst mit „Mobiler Import“ im Haupt-Geschäftsjahr zusammen und schließen Sie die Kasse dann dort ab.",
        "en": 'The counter is not closed in a nomad file: first merge it into the main fiscal year with "Nomad Import", then close the counter there.',
    },
    "cd_unreconciled_warning": {
        "fr": "<b>La session clôturée n'est pas entièrement rapprochée avec le journal.</b><br><br>"
        "Démarrer une nouvelle session efface ses tickets. Voulez-vous continuer ?",
        "nl": "<b>De afgesloten sessie is niet volledig afgestemd met het dagboek.</b><br><br>"
        "Een nieuwe sessie starten wist haar tickets. Wilt u doorgaan?",
        "de": "<b>Die abgeschlossene Sitzung ist nicht vollständig mit dem Journal abgeglichen.</b><br><br>"
        "Eine neue Sitzung zu starten löscht ihre Tickets. Möchten Sie fortfahren?",
        "en": "<b>The closed session is not fully reconciled with the journal.</b><br><br>"
        "Starting a new session erases its tickets. Do you want to continue?",
    },
    "cd_close_reconcile_hint": {
        "fr": "Une fois les opérations bancaires importées dans le journal, utilisez « {button} » pour les relier à cette clôture.",
        "nl": "Zodra de bankverrichtingen in het dagboek zijn geïmporteerd, gebruikt u «{button}» om ze aan deze afsluiting te koppelen.",
        "de": "Sobald die Bankvorgänge ins Journal importiert sind, verwenden Sie „{button}“, um sie mit diesem Abschluss zu verknüpfen.",
        "en": 'Once the bank operations are imported into the journal, use "{button}" to link them to this closing.',
    },
    "cd_reconcile_not_closed": {
        "fr": "Clôturez d'abord la caisse : le rapprochement se fait à partir de la session clôturée.",
        "nl": "Sluit eerst de kassa af: de afstemming gebeurt vanuit de afgesloten sessie.",
        "de": "Schließen Sie zuerst die Kasse ab: Der Abgleich erfolgt von der abgeschlossenen Sitzung aus.",
        "en": "Close the counter first: the reconciliation is done from the closed session.",
    },
    "cd_reconcile_done": {
        "fr": "<b>{count} élément(s) rapproché(s) avec le journal</b> (paiements QR : {qr}, versement d'espèces : {cash}, cartes : {card}). "
        "La feuille de caisse a été jointe aux écritures qui n'avaient pas de pièce.",
        "nl": "<b>{count} element(en) afgestemd met het dagboek</b> (QR-betalingen: {qr}, storting van cash: {cash}, kaarten: {card}). "
        "Het kasblad is toegevoegd aan de inschrijvingen zonder bewijsstuk.",
        "de": "<b>{count} Element(e) mit dem Journal abgeglichen</b> (QR-Zahlungen: {qr}, Bareinzahlung: {cash}, Karten: {card}). "
        "Das Kassenblatt wurde den Einträgen ohne Beleg beigefügt.",
        "en": "<b>{count} element(s) reconciled with the journal</b> (QR payments: {qr}, cash deposit: {cash}, cards: {card}). "
        "The cash sheet has been attached to the entries that had no document.",
    },
    "cd_reconcile_check": {
        "fr": "<b>{count} paiement(s) QR à vérifier :</b> le montant reçu diffère de celui du ticket (il est conservé sur le ticket).",
        "nl": "<b>{count} QR-betaling(en) te controleren:</b> het ontvangen bedrag verschilt van dat van het ticket (het wordt op het ticket bewaard).",
        "de": "<b>{count} QR-Zahlung(en) zu prüfen:</b> Der erhaltene Betrag weicht von dem des Tickets ab (er wird auf dem Ticket gespeichert).",
        "en": "<b>{count} QR payment(s) to check:</b> the amount received differs from the one of the ticket (it is kept on the ticket).",
    },
    "cd_reconcile_ambiguous": {
        "fr": "<b>{count} versement(s) non rapproché(s) :</b> plusieurs écritures ont le même montant. Joignez la feuille de caisse à la bonne écriture à la main.",
        "nl": "<b>{count} storting(en) niet afgestemd:</b> meerdere inschrijvingen hebben hetzelfde bedrag. Voeg het kasblad handmatig toe aan de juiste inschrijving.",
        "de": "<b>{count} Einzahlung(en) nicht abgeglichen:</b> Mehrere Einträge haben denselben Betrag. Fügen Sie das Kassenblatt von Hand dem richtigen Eintrag bei.",
        "en": "<b>{count} deposit(s) not reconciled:</b> several entries have the same amount. Attach the cash sheet to the right entry by hand.",
    },
    "cd_reconcile_pending": {
        "fr": "Il reste des éléments à rapprocher. Importez d'abord les opérations bancaires correspondantes, puis relancez le rapprochement.",
        "nl": "Er blijven elementen af te stemmen. Importeer eerst de overeenkomstige bankverrichtingen en start de afstemming daarna opnieuw.",
        "de": "Es bleiben abzugleichende Elemente. Importieren Sie zuerst die entsprechenden Bankvorgänge und starten Sie den Abgleich danach erneut.",
        "en": "Some elements remain to be reconciled. First import the matching bank operations, then run the reconciliation again.",
    },
    "cd_reconcile_complete": {
        "fr": "Tout est rapproché avec le journal.",
        "nl": "Alles is afgestemd met het dagboek.",
        "de": "Alles ist mit dem Journal abgeglichen.",
        "en": "Everything is reconciled with the journal.",
    },
    # Governance screen
    "gov_subtitle": {
        "fr": "<b>Actes de Gouvernance et Assemblées Générales :</b>",
        "nl": "<b>Bestuursakten en Algemene Vergaderingen:</b>",
        "de": "<b>Governance-Akten und Generalversammlungen:</b>",
        "en": "<b>Governance Acts and General Assemblies:</b>",
    },
    "gov_draft_tooltip": {
        "fr": "Rédiger et enregistrer le procès-verbal d'une assemblée ou d'un conseil",
        "nl": "De notulen van een vergadering of een raad opstellen en opslaan",
        "de": "Das Protokoll einer Versammlung oder eines Rates verfassen und speichern",
        "en": "Draft and save the minutes of an assembly or a board meeting",
    },
    "gov_calendar_tooltip": {
        "fr": "Calendrier des échéances légales de l'association",
        "nl": "Kalender van de wettelijke deadlines van de vereniging",
        "de": "Kalender der gesetzlichen Fristen der Vereinigung",
        "en": "Calendar of the legal deadlines of the association",
    },
    "gov_delete_tooltip": {
        "fr": "Supprimer l'acte sélectionné et son procès-verbal archivé",
        "nl": "De geselecteerde akte en de gearchiveerde notulen verwijderen",
        "de": "Den ausgewählten Akt und das archivierte Protokoll löschen",
        "en": "Delete the selected act and its archived minutes",
    },
    "gov_col_kind": {"fr": "Nature de l'Acte", "nl": "Aard van de Akte", "de": "Art des Aktes", "en": "Nature of the Act"},
    "gov_col_date": {"fr": "Date Séance", "nl": "Datum Zitting", "de": "Sitzungsdatum", "en": "Meeting Date"},
    "gov_col_body": {"fr": "Organe / Décision", "nl": "Orgaan / Beslissing", "de": "Organ / Beschluss", "en": "Body / Decision"},
    "gov_col_file": {"fr": "Fichier PV", "nl": "Notulenbestand", "de": "Protokolldatei", "en": "Minutes File"},
    "gov_col_status": {"fr": "Statut Publicité", "nl": "Publicatiestatus", "de": "Veröffentlichungsstatus", "en": "Publication Status"},
    "gov_kind_ago": {
        "fr": "AG Ordinaire Annuelle",
        "nl": "Gewone Jaarlijkse AV",
        "de": "Ordentliche Jahres-GV",
        "en": "Annual Ordinary AG",
    },
    "gov_kind_age": {"fr": "AG Extraordinaire", "nl": "Buitengewone AV", "de": "Außerordentliche GV", "en": "Extraordinary AG"},
    "gov_kind_ca": {"fr": "Conseil d'Administration", "nl": "Raad van Bestuur", "de": "Verwaltungsrat", "en": "Board of Directors"},
    "gov_kind_bureau": {
        "fr": "Conseil de Gestion / Bureau",
        "nl": "Beheerraad / Bureau",
        "de": "Geschäftsführung / Büro",
        "en": "Management Board / Bureau",
    },
    "gov_status_signed": {
        "fr": "Signé et Approuvé",
        "nl": "Ondertekend en Goedgekeurd",
        "de": "Unterzeichnet und Genehmigt",
        "en": "Signed and Approved",
    },
    "gov_status_pending": {
        "fr": "En attente de signature",
        "nl": "In afwachting van handtekening",
        "de": "Unterschrift ausstehend",
        "en": "Awaiting signature",
    },
    "gov_status_publish": {
        "fr": "À publier au Moniteur Belge",
        "nl": "Te publiceren in het Belgisch Staatsblad",
        "de": "Im Belgischen Staatsblatt zu veröffentlichen",
        "en": "To be published in the Belgian Official Gazette",
    },
    "gov_draft_title": {
        "fr": "Rédaction de Procès-Verbal",
        "nl": "Opstellen van Notulen",
        "de": "Erstellung eines Protokolls",
        "en": "Drafting of Minutes",
    },
    "gov_minutes_dialog": {
        "fr": "Saisie d'un Procès-Verbal d'AG / CA",
        "nl": "Invoer van Notulen van AV / RvB",
        "de": "Erfassung eines Protokolls der GV / des VR",
        "en": "Entry of AG / Board Minutes",
    },
    "gov_minutes_header": {
        "fr": "<b>Rédaction et Enregistrement d'un Procès-Verbal</b>",
        "nl": "<b>Opstellen en Registreren van Notulen</b>",
        "de": "<b>Verfassen und Speichern eines Protokolls</b>",
        "en": "<b>Drafting and Recording of Minutes</b>",
    },
    "gov_field_kind": {"fr": "Nature de la séance :", "nl": "Aard van de zitting:", "de": "Art der Sitzung:", "en": "Nature of the meeting:"},
    "gov_field_date": {"fr": "Date de la réunion :", "nl": "Datum van de vergadering:", "de": "Datum der Sitzung:", "en": "Meeting date:"},
    "gov_field_status": {"fr": "Statut de la séance :", "nl": "Status van de zitting:", "de": "Status der Sitzung:", "en": "Meeting status:"},
    "gov_date_invalid_title": {"fr": "Date invalide", "nl": "Ongeldige datum", "de": "Ungültiges Datum", "en": "Invalid date"},
    "gov_date_invalid": {
        "fr": "Saisissez la date de la réunion au format AAAA-MM-JJ.",
        "nl": "Voer de datum van de vergadering in als JJJJ-MM-DD.",
        "de": "Geben Sie das Datum der Sitzung im Format JJJJ-MM-TT ein.",
        "en": "Enter the meeting date in the YYYY-MM-DD format.",
    },
    "gov_count_invalid_title": {
        "fr": "Effectifs invalides",
        "nl": "Ongeldige aantallen",
        "de": "Ungültige Anzahlen",
        "en": "Invalid headcounts",
    },
    "gov_save_dialog": {
        "fr": "Enregistrer le procès-verbal en PDF",
        "nl": "De notulen opslaan als PDF",
        "de": "Das Protokoll als PDF speichern",
        "en": "Save the minutes as a PDF",
    },
    "gov_pv_failed": {
        "fr": "Impossible de générer le procès-verbal : {error}",
        "nl": "De notulen konden niet worden gegenereerd: {error}",
        "de": "Das Protokoll konnte nicht erstellt werden: {error}",
        "en": "Unable to generate the minutes: {error}",
    },
    "gov_pv_saved_title": {"fr": "PV Enregistré", "nl": "Notulen Opgeslagen", "de": "Protokoll Gespeichert", "en": "Minutes Saved"},
    "gov_pv_saved": {
        "fr": "<b>Procès-Verbal enregistré et généré avec succès !</b><br><br><b>Fichier :</b> {path}",
        "nl": "<b>Notulen succesvol opgeslagen en gegenereerd!</b><br><br><b>Bestand:</b> {path}",
        "de": "<b>Protokoll erfolgreich gespeichert und erstellt!</b><br><br><b>Datei:</b> {path}",
        "en": "<b>Minutes saved and generated successfully!</b><br><br><b>File:</b> {path}",
    },
    "gov_save_pv": {"fr": "Enregistrer le PV", "nl": "Notulen opslaan", "de": "Protokoll speichern", "en": "Save the minutes"},
    "gov_save_pv_tooltip": {
        "fr": "Enregistrer le procès-verbal et générer le PDF",
        "nl": "De notulen opslaan en de PDF genereren",
        "de": "Das Protokoll speichern und das PDF erstellen",
        "en": "Save the minutes and generate the PDF",
    },
    "gov_delete_title_req": {
        "fr": "Suppression d'un acte de gouvernance",
        "nl": "Verwijdering van een bestuursakte",
        "de": "Löschen eines Governance-Aktes",
        "en": "Deletion of a governance act",
    },
    "gov_act_deleted": {
        "fr": "L'acte de gouvernance a été supprimé.",
        "nl": "De bestuursakte is verwijderd.",
        "de": "Der Governance-Akt wurde gelöscht.",
        "en": "The governance act has been deleted.",
    },
    "gov_none_to_delete": {
        "fr": "Aucun acte de gouvernance enregistré à supprimer.",
        "nl": "Er is geen bestuursakte geregistreerd om te verwijderen.",
        "de": "Kein Governance-Akt zum Löschen erfasst.",
        "en": "No governance act recorded to delete.",
    },
    "gov_delete_confirm_title": {
        "fr": "Confirmation de Suppression",
        "nl": "Bevestiging van Verwijdering",
        "de": "Bestätigung der Löschung",
        "en": "Deletion Confirmation",
    },
    "gov_delete_confirm": {
        "fr": "<b>Voulez-vous supprimer l'acte sélectionné :</b><br><br>• {kind} ({date}) ?<br><br>Le procès-verbal archivé (PDF) sera aussi supprimé.",
        "nl": "<b>Wilt u de geselecteerde akte verwijderen:</b><br><br>• {kind} ({date}) ?<br><br>De gearchiveerde notulen (PDF) worden ook verwijderd.",
        "de": "<b>Möchten Sie den ausgewählten Akt löschen:</b><br><br>• {kind} ({date}) ?<br><br>Das archivierte Protokoll (PDF) wird ebenfalls gelöscht.",
        "en": "<b>Do you want to delete the selected act:</b><br><br>• {kind} ({date}) ?<br><br>The archived minutes (PDF) will also be deleted.",
    },
    "gov_select_to_delete": {
        "fr": "Veuillez cliquer sur un acte dans le tableau pour le sélectionner avant de supprimer.",
        "nl": "Klik op een akte in de tabel om ze te selecteren vóór het verwijderen.",
        "de": "Klicken Sie vor dem Löschen auf einen Akt in der Tabelle, um ihn auszuwählen.",
        "en": "Click an act in the table to select it before deleting.",
    },
    "gov_empty_table": {
        "fr": "Aucun acte de gouvernance ou PV enregistré.",
        "nl": "Geen bestuursakte of notulen geregistreerd.",
        "de": "Kein Governance-Akt oder Protokoll erfasst.",
        "en": "No governance act or minutes recorded.",
    },
    # Governance — convocation, voting rules and detailed minutes
    "gov_convocation_button": {"fr": "Convocation AG", "nl": "Oproeping AV", "de": "Einladung GV", "en": "AG notice"},
    "gov_convocation_tooltip": {
        "fr": "Préparer et envoyer par e-mail la convocation des membres à une assemblée ou à un conseil",
        "nl": "De oproeping van de leden voor een vergadering of een raad voorbereiden en per e-mail versturen",
        "de": "Die Einladung der Mitglieder zu einer Versammlung oder einem Rat vorbereiten und per E-Mail versenden",
        "en": "Prepare and e-mail the notice convening the members to an assembly or a board meeting",
    },
    "gov_rules_button": {"fr": "Règles de vote", "nl": "Stemregels", "de": "Stimmregeln", "en": "Voting rules"},
    "gov_rules_tooltip": {
        "fr": "Définir la majorité et le quorum requis pour chaque type de point, selon les statuts",
        "nl": "De vereiste meerderheid en het quorum voor elk soort punt bepalen, volgens de statuten",
        "de": "Die erforderliche Mehrheit und das Quorum für jede Art von Punkt gemäß der Satzung festlegen",
        "en": "Define the majority and the quorum required for each kind of point, according to the articles",
    },
    "gov_conv_title": {
        "fr": "Convocation à une assemblée",
        "nl": "Oproeping voor een vergadering",
        "de": "Einladung zu einer Versammlung",
        "en": "Notice of a meeting",
    },
    "gov_conv_dialog": {
        "fr": "Convocation des Membres",
        "nl": "Oproeping van de Leden",
        "de": "Einladung der Mitglieder",
        "en": "Notice to the Members",
    },
    "gov_conv_header": {
        "fr": "<b>Préparation de la Convocation</b>",
        "nl": "<b>Voorbereiding van de Oproeping</b>",
        "de": "<b>Vorbereitung der Einladung</b>",
        "en": "<b>Preparing the Notice</b>",
    },
    "gov_conv_hint": {
        "fr": "Renseignez la date, le lieu et l'ordre du jour. Un e-mail de convocation est préparé dans votre logiciel de messagerie "
        "pour tous les membres ayant une adresse e-mail (en copie cachée). L'ordre du jour proposé change avec la nature de la séance.",
        "nl": "Vul de datum, de plaats en de agenda in. In uw e-mailprogramma wordt een oproeping voorbereid "
        "voor alle leden met een e-mailadres (in blinde kopie). De voorgestelde agenda verandert met de aard van de zitting.",
        "de": "Geben Sie Datum, Ort und Tagesordnung an. In Ihrem E-Mail-Programm wird eine Einladung "
        "für alle Mitglieder mit E-Mail-Adresse vorbereitet (als Blindkopie). Die vorgeschlagene Tagesordnung ändert sich mit der Art der Sitzung.",
        "en": "Enter the date, the place and the agenda. A notice e-mail is prepared in your mail application "
        "for all the members with an e-mail address (as blind copy). The proposed agenda changes with the nature of the meeting.",
    },
    "gov_conv_recipients": {
        "fr": "{count} membre(s) avec une adresse e-mail recevront la convocation.",
        "nl": "{count} lid/leden met een e-mailadres ontvangen de oproeping.",
        "de": "{count} Mitglied(er) mit E-Mail-Adresse erhalten die Einladung.",
        "en": "{count} member(s) with an e-mail address will receive the notice.",
    },
    "gov_conv_send": {"fr": "Envoyer convocation", "nl": "Oproeping sturen", "de": "Einladung senden", "en": "Send notice"},
    "gov_conv_send_tooltip": {
        "fr": "Ouvrir votre logiciel de messagerie avec la convocation préremplie, puis l'enregistrer",
        "nl": "Uw e-mailprogramma openen met de vooraf ingevulde oproeping en ze daarna opslaan",
        "de": "Ihr E-Mail-Programm mit der vorausgefüllten Einladung öffnen und sie danach speichern",
        "en": "Open your mail application with the prefilled notice, then record it",
    },
    "gov_field_time": {"fr": "Heure :", "nl": "Uur:", "de": "Uhrzeit:", "en": "Time:"},
    "gov_time_hint": {"fr": "HH:MM", "nl": "UU:MM", "de": "HH:MM", "en": "HH:MM"},
    "gov_field_location": {"fr": "Lieu :", "nl": "Plaats:", "de": "Ort:", "en": "Place:"},
    "gov_field_agenda": {"fr": "Ordre du jour :", "nl": "Agenda:", "de": "Tagesordnung:", "en": "Agenda:"},
    "gov_agenda_title_hint": {
        "fr": "Intitulé du point",
        "nl": "Naam van het agendapunt",
        "de": "Bezeichnung des Punktes",
        "en": "Title of the point",
    },
    "gov_agenda_remove_tooltip": {
        "fr": "Retirer ce point de l'ordre du jour",
        "nl": "Dit punt van de agenda verwijderen",
        "de": "Diesen Punkt aus der Tagesordnung entfernen",
        "en": "Remove this point from the agenda",
    },
    "gov_agenda_add": {"fr": "Ajouter un point", "nl": "Punt toevoegen", "de": "Punkt hinzufügen", "en": "Add a point"},
    "gov_time_invalid_title": {"fr": "Heure invalide", "nl": "Ongeldig uur", "de": "Ungültige Uhrzeit", "en": "Invalid time"},
    "gov_time_invalid": {
        "fr": "Saisissez l'heure au format HH:MM (ex. 18:30).",
        "nl": "Voer het uur in als UU:MM (bv. 18:30).",
        "de": "Geben Sie die Uhrzeit im Format HH:MM ein (z. B. 18:30).",
        "en": "Enter the time in the HH:MM format (e.g. 18:30).",
    },
    "gov_required_title": {
        "fr": "Information requise",
        "nl": "Vereiste informatie",
        "de": "Angabe erforderlich",
        "en": "Information required",
    },
    "gov_agenda_required": {
        "fr": "Ajoutez au moins un point à l'ordre du jour.",
        "nl": "Voeg minstens één punt toe aan de agenda.",
        "de": "Fügen Sie der Tagesordnung mindestens einen Punkt hinzu.",
        "en": "Add at least one point to the agenda.",
    },
    "gov_no_recipient": {
        "fr": "Aucun membre n'a d'adresse e-mail dans le registre. Complétez d'abord les fiches des membres.",
        "nl": "Geen enkel lid heeft een e-mailadres in het register. Vul eerst de ledenfiches aan.",
        "de": "Kein Mitglied hat eine E-Mail-Adresse im Register. Vervollständigen Sie zuerst die Mitgliedskarten.",
        "en": "No member has an e-mail address in the register. First complete the member records.",
    },
    "gov_notice_short_title": {
        "fr": "Délai de convocation",
        "nl": "Oproepingstermijn",
        "de": "Einladungsfrist",
        "en": "Notice period",
    },
    "gov_notice_short": {
        "fr": "La date choisie est dans moins de {days} jours. En principe, une assemblée générale se convoque au moins {days} jours à l'avance "
        "(vérifiez vos statuts). Envoyer quand même la convocation ?",
        "nl": "De gekozen datum ligt binnen {days} dagen. In principe wordt een algemene vergadering minstens {days} dagen vooraf bijeengeroepen "
        "(controleer uw statuten). De oproeping toch versturen?",
        "de": "Das gewählte Datum liegt innerhalb von {days} Tagen. Eine Generalversammlung wird grundsätzlich mindestens {days} Tage im Voraus einberufen "
        "(prüfen Sie Ihre Satzung). Die Einladung trotzdem versenden?",
        "en": "The chosen date is less than {days} days away. In principle a general assembly is convened at least {days} days in advance "
        "(check your articles). Send the notice anyway?",
    },
    "gov_mail_subject": {
        "fr": "Convocation — {kind} du {date} — {org}",
        "nl": "Oproeping — {kind} van {date} — {org}",
        "de": "Einladung — {kind} vom {date} — {org}",
        "en": "Notice — {kind} of {date} — {org}",
    },
    "gov_mail_body": {
        "fr": "Bonjour,\n\nVous êtes convoqué(e) à la séance suivante de {org} :\n\n"
        "Nature : {kind}\nDate : {date}\nHeure : {time}\nLieu : {location}\n\n"
        "Ordre du jour :\n{agenda}\n\nCordialement,\n{org}",
        "nl": "Beste,\n\nU wordt opgeroepen voor de volgende zitting van {org}:\n\n"
        "Aard: {kind}\nDatum: {date}\nUur: {time}\nPlaats: {location}\n\n"
        "Agenda:\n{agenda}\n\nMet vriendelijke groeten,\n{org}",
        "de": "Guten Tag,\n\nSie sind zur folgenden Sitzung von {org} eingeladen:\n\n"
        "Art: {kind}\nDatum: {date}\nUhrzeit: {time}\nOrt: {location}\n\n"
        "Tagesordnung:\n{agenda}\n\nMit freundlichen Grüßen,\n{org}",
        "en": "Hello,\n\nYou are convened to the following meeting of {org}:\n\n"
        "Nature: {kind}\nDate: {date}\nTime: {time}\nPlace: {location}\n\n"
        "Agenda:\n{agenda}\n\nKind regards,\n{org}",
    },
    "gov_mail_failed": {
        "fr": "Impossible d'ouvrir le logiciel de messagerie par défaut. La convocation n'a pas été enregistrée.",
        "nl": "De standaard e-mailtoepassing kon niet worden geopend. De oproeping is niet opgeslagen.",
        "de": "Das Standard-E-Mail-Programm konnte nicht geöffnet werden. Die Einladung wurde nicht gespeichert.",
        "en": "Unable to open the default mail application. The notice has not been recorded.",
    },
    "gov_conv_saved_title": {
        "fr": "Convocation enregistrée",
        "nl": "Oproeping opgeslagen",
        "de": "Einladung gespeichert",
        "en": "Notice recorded",
    },
    "gov_conv_saved": {
        "fr": "La convocation pour la séance du <b>{date}</b> est enregistrée. Le procès-verbal pourra être rédigé à partir d'elle une fois la séance tenue.",
        "nl": "De oproeping voor de zitting van <b>{date}</b> is opgeslagen. De notulen kunnen er na de zitting mee worden opgesteld.",
        "de": "Die Einladung für die Sitzung vom <b>{date}</b> wurde gespeichert. Das Protokoll kann nach der Sitzung daraus erstellt werden.",
        "en": "The notice for the meeting of <b>{date}</b> is recorded. The minutes can be drafted from it once the meeting has been held.",
    },
    "gov_conv_failed": {
        "fr": "Impossible d'enregistrer la convocation.",
        "nl": "De oproeping kon niet worden opgeslagen.",
        "de": "Die Einladung konnte nicht gespeichert werden.",
        "en": "Unable to record the notice.",
    },
    "gov_rules_title": {"fr": "Règles de vote", "nl": "Stemregels", "de": "Stimmregeln", "en": "Voting rules"},
    "gov_rules_dialog": {
        "fr": "Règles de Vote et de Quorum",
        "nl": "Stem- en Quorumregels",
        "de": "Abstimmungs- und Quorumregeln",
        "en": "Voting and Quorum Rules",
    },
    "gov_rules_header": {
        "fr": "<b>Majorité et Quorum par Type de Point</b>",
        "nl": "<b>Meerderheid en Quorum per Soort Punt</b>",
        "de": "<b>Mehrheit und Quorum je Art des Punktes</b>",
        "en": "<b>Majority and Quorum by Kind of Point</b>",
    },
    "gov_rules_hint": {
        "fr": "Indiquez, pour chaque type de point, la majorité et le quorum prévus par les statuts de votre association. "
        "Les valeurs proposées sont indicatives : elles suivent les règles générales du Code des sociétés et des associations "
        "et doivent être adaptées à vos statuts. Le quorum est une part des membres effectifs présents ou représentés.",
        "nl": "Geef voor elk soort punt de meerderheid en het quorum op die de statuten van uw vereniging voorzien. "
        "De voorgestelde waarden zijn indicatief: ze volgen de algemene regels van het Wetboek van vennootschappen en verenigingen "
        "en moeten aan uw statuten worden aangepast. Het quorum is een deel van de werkende leden die aanwezig of vertegenwoordigd zijn.",
        "de": "Geben Sie für jede Art von Punkt die Mehrheit und das Quorum an, die die Satzung Ihrer Vereinigung vorsieht. "
        "Die vorgeschlagenen Werte sind unverbindlich: Sie folgen den allgemeinen Regeln des Gesellschafts- und Vereinigungsgesetzbuches "
        "und müssen an Ihre Satzung angepasst werden. Das Quorum ist ein Anteil der anwesenden oder vertretenen ordentlichen Mitglieder.",
        "en": "For each kind of point, enter the majority and the quorum provided by the articles of your association. "
        "The proposed values are indicative: they follow the general rules of the Code of Companies and Associations "
        "and must be adapted to your articles. The quorum is a share of the effective members present or represented.",
    },
    "gov_rules_quorum": {"fr": "Quorum :", "nl": "Quorum:", "de": "Quorum:", "en": "Quorum:"},
    "gov_rules_no_quorum": {"fr": "Aucun", "nl": "Geen", "de": "Keines", "en": "None"},
    "gov_rules_saved": {
        "fr": "Les règles de vote sont enregistrées dans l'exercice.",
        "nl": "De stemregels zijn in het boekjaar opgeslagen.",
        "de": "Die Abstimmungsregeln wurden im Geschäftsjahr gespeichert.",
        "en": "The voting rules are saved in the fiscal year.",
    },
    "gov_rules_failed": {
        "fr": "Impossible d'enregistrer les règles de vote.",
        "nl": "De stemregels konden niet worden opgeslagen.",
        "de": "Die Abstimmungsregeln konnten nicht gespeichert werden.",
        "en": "Unable to save the voting rules.",
    },
    "gov_point_accounts": {
        "fr": "Approbation des comptes",
        "nl": "Goedkeuring van de rekeningen",
        "de": "Genehmigung der Konten",
        "en": "Approval of the accounts",
    },
    "gov_point_discharge": {
        "fr": "Décharge des administrateurs",
        "nl": "Kwijting van de bestuurders",
        "de": "Entlastung der Verwalter",
        "en": "Discharge of the directors",
    },
    "gov_point_budget": {"fr": "Budget", "nl": "Begroting", "de": "Haushaltsplan", "en": "Budget"},
    "gov_point_appointments": {
        "fr": "Nominations et révocations",
        "nl": "Benoemingen en ontslagen",
        "de": "Ernennungen und Abberufungen",
        "en": "Appointments and dismissals",
    },
    "gov_point_articles": {
        "fr": "Modification des statuts",
        "nl": "Wijziging van de statuten",
        "de": "Änderung der Satzung",
        "en": "Amendment of the articles",
    },
    "gov_point_purpose": {
        "fr": "Modification de l'objet",
        "nl": "Wijziging van het doel",
        "de": "Änderung des Zwecks",
        "en": "Amendment of the purpose",
    },
    "gov_point_dissolution": {"fr": "Dissolution", "nl": "Ontbinding", "de": "Auflösung", "en": "Dissolution"},
    "gov_point_other": {"fr": "Autre point", "nl": "Ander punt", "de": "Sonstiger Punkt", "en": "Other point"},
    "gov_pdf_majority_four_fifths": {
        "fr": "Quatre cinquièmes",
        "nl": "Vier vijfde",
        "de": "Vier Fünftel",
        "en": "Four fifths",
    },
    "gov_att_present": {"fr": "Présent", "nl": "Aanwezig", "de": "Anwesend", "en": "Present"},
    "gov_att_represented": {"fr": "Représenté", "nl": "Vertegenwoordigd", "de": "Vertreten", "en": "Represented"},
    "gov_att_excused": {"fr": "Excusé", "nl": "Verontschuldigd", "de": "Entschuldigt", "en": "Excused"},
    "gov_att_absent": {"fr": "Absent", "nl": "Afwezig", "de": "Abwesend", "en": "Absent"},
    "gov_agenda_previous_minutes": {
        "fr": "Approbation du procès-verbal de la séance précédente",
        "nl": "Goedkeuring van de notulen van de vorige zitting",
        "de": "Genehmigung des Protokolls der vorherigen Sitzung",
        "en": "Approval of the minutes of the previous meeting",
    },
    "gov_agenda_accounts": {
        "fr": "Approbation des comptes annuels de l'exercice",
        "nl": "Goedkeuring van de jaarrekening van het boekjaar",
        "de": "Genehmigung des Jahresabschlusses des Geschäftsjahres",
        "en": "Approval of the annual accounts of the fiscal year",
    },
    "gov_agenda_budget": {
        "fr": "Adoption du budget de l'exercice suivant",
        "nl": "Goedkeuring van de begroting van het volgende boekjaar",
        "de": "Annahme des Haushaltsplans des folgenden Geschäftsjahres",
        "en": "Adoption of the budget of the next fiscal year",
    },
    "gov_agenda_discharge": {
        "fr": "Décharge aux administrateurs",
        "nl": "Kwijting aan de bestuurders",
        "de": "Entlastung der Verwalter",
        "en": "Discharge to the directors",
    },
    "gov_agenda_appointments": {
        "fr": "Nominations et démissions d'administrateurs",
        "nl": "Benoemingen en ontslagen van bestuurders",
        "de": "Ernennungen und Rücktritte von Verwaltern",
        "en": "Appointments and resignations of directors",
    },
    "gov_agenda_articles": {
        "fr": "Modification des statuts",
        "nl": "Wijziging van de statuten",
        "de": "Änderung der Satzung",
        "en": "Amendment of the articles",
    },
    "gov_agenda_finances": {
        "fr": "Situation financière et suivi des activités",
        "nl": "Financiële toestand en opvolging van de activiteiten",
        "de": "Finanzlage und Verfolgung der Aktivitäten",
        "en": "Financial situation and follow-up of the activities",
    },
    "gov_agenda_misc": {"fr": "Divers", "nl": "Varia", "de": "Verschiedenes", "en": "Any other business"},
    "gov_no_convocation": {
        "fr": "Aucune convocation n'a encore été envoyée. Utilisez d'abord « {button} » pour convoquer les membres : "
        "la date, le lieu et l'ordre du jour du procès-verbal en sont repris.",
        "nl": "Er is nog geen oproeping verstuurd. Gebruik eerst «{button}» om de leden op te roepen: "
        "de datum, de plaats en de agenda van de notulen worden eruit overgenomen.",
        "de": "Es wurde noch keine Einladung versendet. Verwenden Sie zuerst „{button}“, um die Mitglieder einzuladen: "
        "Datum, Ort und Tagesordnung des Protokolls werden daraus übernommen.",
        "en": 'No notice has been sent yet. First use "{button}" to convene the members: '
        "the date, the place and the agenda of the minutes are taken from it.",
    },
    "gov_field_convocation": {"fr": "Convocation :", "nl": "Oproeping:", "de": "Einladung:", "en": "Notice:"},
    "gov_field_start": {
        "fr": "Heure d'ouverture :",
        "nl": "Openingsuur:",
        "de": "Uhrzeit der Eröffnung:",
        "en": "Opening time:",
    },
    "gov_field_end": {"fr": "Heure de clôture :", "nl": "Sluitingsuur:", "de": "Uhrzeit des Schlusses:", "en": "Closing time:"},
    "gov_field_chair": {"fr": "Président :", "nl": "Voorzitter:", "de": "Vorsitzender:", "en": "Chairperson:"},
    "gov_field_secretary": {"fr": "Secrétaire :", "nl": "Secretaris:", "de": "Schriftführer:", "en": "Secretary:"},
    "gov_field_closing": {
        "fr": "Clôture / observations :",
        "nl": "Afsluiting / opmerkingen:",
        "de": "Abschluss / Bemerkungen:",
        "en": "Closing / remarks:",
    },
    "gov_field_annexes": {
        "fr": "Annexes (une par ligne) :",
        "nl": "Bijlagen (één per regel):",
        "de": "Anlagen (eine pro Zeile):",
        "en": "Annexes (one per line):",
    },
    "gov_closing_hint": {
        "fr": "Levée de la séance, remarques finales...",
        "nl": "Sluiting van de zitting, slotopmerkingen...",
        "de": "Schluss der Sitzung, Schlussbemerkungen...",
        "en": "Closing of the meeting, final remarks...",
    },
    "gov_annexes_hint": {
        "fr": "Comptes annuels, rapport d'activité, liste des présences signée...",
        "nl": "Jaarrekening, activiteitenverslag, ondertekende aanwezigheidslijst...",
        "de": "Jahresabschluss, Tätigkeitsbericht, unterschriebene Anwesenheitsliste...",
        "en": "Annual accounts, activity report, signed attendance list...",
    },
    "gov_group_header": {"fr": "Séance", "nl": "Zitting", "de": "Sitzung", "en": "Meeting"},
    "gov_group_attendance": {"fr": "Présences", "nl": "Aanwezigheden", "de": "Anwesenheit", "en": "Attendance"},
    "gov_group_votes": {"fr": "Points et votes", "nl": "Punten en stemmingen", "de": "Punkte und Abstimmungen", "en": "Points and votes"},
    "gov_group_closing": {"fr": "Clôture", "nl": "Afsluiting", "de": "Abschluss", "en": "Closing"},
    "gov_votes_hint": {
        "fr": "Saisissez les voix de chaque point. Le résultat suit les règles de vote ; un point sans vote est considéré comme reporté.",
        "nl": "Voer de stemmen van elk punt in. Het resultaat volgt de stemregels; een punt zonder stemming wordt als uitgesteld beschouwd.",
        "de": "Erfassen Sie die Stimmen jedes Punktes. Das Ergebnis folgt den Abstimmungsregeln; ein Punkt ohne Abstimmung gilt als vertagt.",
        "en": "Enter the votes of each point. The outcome follows the voting rules; a point without any vote is considered postponed.",
    },
    "gov_att_col_name": {"fr": "Membre", "nl": "Lid", "de": "Mitglied", "en": "Member"},
    "gov_att_col_status": {"fr": "Présence", "nl": "Aanwezigheid", "de": "Anwesenheit", "en": "Attendance"},
    "gov_att_col_proxy": {"fr": "Mandataire", "nl": "Volmachthouder", "de": "Bevollmächtigter", "en": "Proxy holder"},
    "gov_att_counts": {
        "fr": "Présents : {present} | Représentés : {represented} | Excusés : {excused} | Absents : {absent}",
        "nl": "Aanwezig: {present} | Vertegenwoordigd: {represented} | Verontschuldigd: {excused} | Afwezig: {absent}",
        "de": "Anwesend: {present} | Vertreten: {represented} | Entschuldigt: {excused} | Abwesend: {absent}",
        "en": "Present: {present} | Represented: {represented} | Excused: {excused} | Absent: {absent}",
    },
    "gov_vote_col_point": {"fr": "Point", "nl": "Punt", "de": "Punkt", "en": "Point"},
    "gov_vote_col_kind": {"fr": "Type", "nl": "Soort", "de": "Art", "en": "Kind"},
    "gov_vote_col_for": {"fr": "Pour", "nl": "Voor", "de": "Dafür", "en": "For"},
    "gov_vote_col_against": {"fr": "Contre", "nl": "Tegen", "de": "Dagegen", "en": "Against"},
    "gov_vote_col_abstain": {"fr": "Abstentions", "nl": "Onthoudingen", "de": "Enthaltungen", "en": "Abstentions"},
    "gov_vote_col_result": {"fr": "Résultat", "nl": "Resultaat", "de": "Ergebnis", "en": "Outcome"},
    "gov_vote_col_decision": {
        "fr": "Décision / observations",
        "nl": "Beslissing / opmerkingen",
        "de": "Beschluss / Bemerkungen",
        "en": "Decision / remarks",
    },
    "gov_officers_required": {
        "fr": "Le président et le secrétaire de séance sont obligatoires.",
        "nl": "De voorzitter en de secretaris van de zitting zijn verplicht.",
        "de": "Der Vorsitzende und der Schriftführer der Sitzung sind erforderlich.",
        "en": "The chairperson and the secretary of the meeting are required.",
    },
    "gov_no_attendance": {
        "fr": "Indiquez au moins un membre présent dans le tableau des présences.",
        "nl": "Geef minstens één aanwezig lid op in de aanwezigheidstabel.",
        "de": "Geben Sie in der Anwesenheitstabelle mindestens ein anwesendes Mitglied an.",
        "en": "Mark at least one member as present in the attendance table.",
    },
    "gov_pdf_convened": {
        "fr": "Convocation envoyée le {date}",
        "nl": "Oproeping verstuurd op {date}",
        "de": "Einladung versendet am {date}",
        "en": "Notice sent on {date}",
    },
    "gov_pdf_times": {
        "fr": "Ouverture : {start} | Clôture : {end}",
        "nl": "Opening: {start} | Sluiting: {end}",
        "de": "Eröffnung: {start} | Schluss: {end}",
        "en": "Opening: {start} | Closing: {end}",
    },
    "gov_pdf_officers": {
        "fr": "Président : {chair} | Secrétaire : {secretary}",
        "nl": "Voorzitter: {chair} | Secretaris: {secretary}",
        "de": "Vorsitzender: {chair} | Schriftführer: {secretary}",
        "en": "Chairperson: {chair} | Secretary: {secretary}",
    },
    "gov_pdf_votes": {
        "fr": "Pour : {votes_for} | Contre : {votes_against} | Abstentions : {abstentions}",
        "nl": "Voor: {votes_for} | Tegen: {votes_against} | Onthoudingen: {abstentions}",
        "de": "Dafür: {votes_for} | Dagegen: {votes_against} | Enthaltungen: {abstentions}",
        "en": "For: {votes_for} | Against: {votes_against} | Abstentions: {abstentions}",
    },
    "gov_pdf_closing": {
        "fr": "3. Clôture de la Séance et Annexes",
        "nl": "3. Sluiting van de Zitting en Bijlagen",
        "de": "3. Schluss der Sitzung und Anlagen",
        "en": "3. Closing of the Meeting and Annexes",
    },
    "gov_pdf_annexes": {"fr": "Annexes :", "nl": "Bijlagen:", "de": "Anlagen:", "en": "Annexes:"},
    "gov_status_convened": {
        "fr": "Convocation envoyée",
        "nl": "Oproeping verstuurd",
        "de": "Einladung versendet",
        "en": "Notice sent",
    },
    "gov_conv_detail": {
        "fr": "<b>{kind}</b> — {date} à {time}<br>Lieu : {location}<br><br><b>Ordre du jour :</b><br>{agenda}",
        "nl": "<b>{kind}</b> — {date} om {time}<br>Plaats: {location}<br><br><b>Agenda:</b><br>{agenda}",
        "de": "<b>{kind}</b> — {date} um {time}<br>Ort: {location}<br><br><b>Tagesordnung:</b><br>{agenda}",
        "en": "<b>{kind}</b> — {date} at {time}<br>Place: {location}<br><br><b>Agenda:</b><br>{agenda}",
    },
    "gov_conv_delete_confirm": {
        "fr": "<b>Voulez-vous supprimer la convocation :</b><br><br>• {kind} ({date}) ?",
        "nl": "<b>Wilt u de oproeping verwijderen:</b><br><br>• {kind} ({date}) ?",
        "de": "<b>Möchten Sie die Einladung löschen:</b><br><br>• {kind} ({date}) ?",
        "en": "<b>Do you want to delete the notice:</b><br><br>• {kind} ({date}) ?",
    },
    "gov_conv_deleted": {
        "fr": "La convocation a été supprimée.",
        "nl": "De oproeping is verwijderd.",
        "de": "Die Einladung wurde gelöscht.",
        "en": "The notice has been deleted.",
    },
    # Documents screen
    "da_subtitle": {
        "fr": "<b>Classement des Pièces, Catégories et Conteneurs .asbel :</b>",
        "nl": "<b>Indeling van de Stukken, Categorieën en .asbel-Containers:</b>",
        "de": "<b>Ablage der Belege, Kategorien und .asbel-Container:</b>",
        "en": "<b>Filing of Documents, Categories and .asbel Containers:</b>",
    },
    "da_attach_tooltip": {
        "fr": "Archiver un document dans l'exercice et lui attribuer une catégorie",
        "nl": "Een document in het boekjaar archiveren en er een categorie aan toekennen",
        "de": "Ein Dokument im Geschäftsjahr archivieren und einer Kategorie zuordnen",
        "en": "Archive a document in the fiscal year and give it a category",
    },
    "da_categories_tooltip": {
        "fr": "Ajouter, renommer ou supprimer des catégories de classement",
        "nl": "Ordeningscategorieën toevoegen, hernoemen of verwijderen",
        "de": "Ablagekategorien hinzufügen, umbenennen oder löschen",
        "en": "Add, rename or delete filing categories",
    },
    "da_save_tooltip": {
        "fr": "Enregistrer l'exercice comptable en cours dans son conteneur .asbel",
        "nl": "Het lopende boekjaar opslaan in zijn .asbel-container",
        "de": "Das laufende Geschäftsjahr in seinem .asbel-Container speichern",
        "en": "Save the current fiscal year in its .asbel container",
    },
    "da_backup_tooltip": {
        "fr": "Créer une copie de sauvegarde externe du conteneur .asbel, chiffrée par un mot de passe",
        "nl": "Een externe back-up van de .asbel-container maken, versleuteld met een wachtwoord",
        "de": "Eine externe Sicherungskopie des .asbel-Containers erstellen, mit Passwort verschlüsselt",
        "en": "Create an external backup copy of the .asbel container, encrypted with a password",
    },
    "da_delete_tooltip": {
        "fr": "Supprimer le document archivé sélectionné",
        "nl": "Het geselecteerde gearchiveerde document verwijderen",
        "de": "Das ausgewählte archivierte Dokument löschen",
        "en": "Delete the selected archived document",
    },
    "da_replace": {"fr": "Remplacer", "nl": "Vervangen", "de": "Ersetzen", "en": "Replace"},
    "da_replace_tooltip": {
        "fr": "Remplacer le contenu du document archivé sélectionné, en conservant son nom et ses liens avec le journal",
        "nl": "De inhoud van het geselecteerde gearchiveerde document vervangen, met behoud van zijn naam en zijn koppelingen met het dagboek",
        "de": "Den Inhalt des ausgewählten archivierten Dokuments ersetzen, unter Beibehaltung von Name und Verknüpfungen mit dem Journal",
        "en": "Replace the content of the selected archived document, keeping its name and its links with the journal",
    },
    "da_replace_action": {
        "fr": "remplacement d'un document archivé",
        "nl": "vervanging van een gearchiveerd document",
        "de": "Ersetzen eines archivierten Dokuments",
        "en": "replacing an archived document",
    },
    "da_replace_dialog": {
        "fr": "Sélectionner le nouveau document",
        "nl": "Het nieuwe document selecteren",
        "de": "Das neue Dokument auswählen",
        "en": "Select the new document",
    },
    "da_select_to_replace": {
        "fr": "Veuillez cliquer sur un document dans le tableau pour le sélectionner avant de le remplacer.",
        "nl": "Klik op een document in de tabel om het te selecteren vóór het vervangen.",
        "de": "Klicken Sie vor dem Ersetzen auf ein Dokument in der Tabelle, um es auszuwählen.",
        "en": "Click a document in the table to select it before replacing it.",
    },
    "da_replace_extension": {
        "fr": "Le nouveau document doit avoir la même extension que l'original ({extension}) pour conserver ses liens avec le journal.",
        "nl": "Het nieuwe document moet dezelfde extensie hebben als het origineel ({extension}) om zijn koppelingen met het dagboek te behouden.",
        "de": "Das neue Dokument muss dieselbe Endung wie das Original ({extension}) haben, damit seine Verknüpfungen mit dem Journal erhalten bleiben.",
        "en": "The new document must have the same extension as the original ({extension}) to keep its links with the journal.",
    },
    "da_replaced": {
        "fr": "Le document <b>{name}</b> a été remplacé.",
        "nl": "Het document <b>{name}</b> is vervangen.",
        "de": "Das Dokument <b>{name}</b> wurde ersetzt.",
        "en": "The document <b>{name}</b> has been replaced.",
    },
    "da_delete_linked": {
        "fr": "Le document <b>{name}</b> est rattaché à une écriture du journal et ne peut pas être supprimé. Utilisez « Remplacer » pour le changer.",
        "nl": "Het document <b>{name}</b> is gekoppeld aan een inschrijving van het dagboek en kan niet worden verwijderd. Gebruik «Vervangen» om het te wijzigen.",
        "de": "Das Dokument <b>{name}</b> ist einem Journaleintrag zugeordnet und kann nicht gelöscht werden. Verwenden Sie „Ersetzen“, um es zu ändern.",
        "en": "The document <b>{name}</b> is attached to a journal entry and cannot be deleted. Use \"Replace\" to change it.",
    },
    "da_filter_label": {
        "fr": "<b>Filtrer par Catégorie :</b>",
        "nl": "<b>Filteren op Categorie:</b>",
        "de": "<b>Nach Kategorie Filtern:</b>",
        "en": "<b>Filter by Category:</b>",
    },
    "da_filter_all": {
        "fr": "Toutes les catégories",
        "nl": "Alle categorieën",
        "de": "Alle Kategorien",
        "en": "All categories",
    },
    "da_cat_supporting_docs": {
        "fr": "Pièces Justificatives",
        "nl": "Bewijsstukken",
        "de": "Belege",
        "en": "Supporting Documents",
    },
    "da_cat_statutes_gazette": {
        "fr": "Statuts et Moniteur",
        "nl": "Statuten en Staatsblad",
        "de": "Satzung und Staatsblatt",
        "en": "Articles and Gazette",
    },
    "da_cat_bank_statements": {
        "fr": "Extraits Bancaires",
        "nl": "Bankuittreksels",
        "de": "Kontoauszüge",
        "en": "Bank Statements",
    },
    "da_cat_members_dues": {
        "fr": "Membres et Cotisations",
        "nl": "Leden en Bijdragen",
        "de": "Mitglieder und Beiträge",
        "en": "Members and Dues",
    },
    "da_cat_reports_annexes": {
        "fr": "Rapports et Annexes",
        "nl": "Rapporten en Bijlagen",
        "de": "Berichte und Anlagen",
        "en": "Reports and Annexes",
    },
    "da_cat_miscellaneous": {
        "fr": "Documents Divers",
        "nl": "Diverse Documenten",
        "de": "Sonstige Dokumente",
        "en": "Miscellaneous Documents",
    },
    # Bank statements follow-up (reminder)
    "da_st_title": {"fr": "Extraits de compte", "nl": "Bankuittreksels", "de": "Kontoauszüge", "en": "Bank statements"},
    "da_st_alert": {
        "fr": "<b>Extraits de compte à vérifier :</b> la période {period} n'est pas encore confirmée "
        "({archived} extrait(s) archivé(s) pour l'instant). Archivez les extraits manquants dans la catégorie "
        "« {category} », puis confirmez que tout est en ordre.",
        "nl": "<b>Bankuittreksels te controleren:</b> de periode {period} is nog niet bevestigd "
        "({archived} uittreksel(s) tot nu toe gearchiveerd). Archiveer de ontbrekende uittreksels in de categorie "
        "«{category}» en bevestig daarna dat alles in orde is.",
        "de": "<b>Kontoauszüge zu prüfen:</b> Der Zeitraum {period} ist noch nicht bestätigt "
        "(bisher {archived} Auszug/Auszüge archiviert). Archivieren Sie die fehlenden Auszüge in der Kategorie "
        "„{category}“ und bestätigen Sie anschließend, dass alles in Ordnung ist.",
        "en": '<b>Bank statements to check:</b> the period {period} is not confirmed yet '
        '({archived} statement(s) archived so far). Archive the missing statements in the category '
        '"{category}", then confirm that everything is in order.',
    },
    "da_st_confirm": {"fr": "Tout en ordre", "nl": "Alles in orde", "de": "Alles in Ordnung", "en": "All in order"},
    "da_st_confirm_tooltip": {
        "fr": "Confirmer que les extraits de {period} sont tous archivés, ou qu'il n'en existe pas pour ces mois",
        "nl": "Bevestigen dat alle uittreksels van {period} zijn gearchiveerd, of dat er voor deze maanden geen bestaan",
        "de": "Bestätigen, dass alle Auszüge von {period} archiviert sind oder dass für diese Monate keine existieren",
        "en": "Confirm that all the statements of {period} are archived, or that none exist for these months",
    },
    "da_st_confirm_ask": {
        "fr": "Confirmez-vous que tous les extraits de compte de la période <b>{period}</b> sont archivés, "
        "ou qu'il n'en existe pas pour ces mois ?",
        "nl": "Bevestigt u dat alle bankuittreksels van de periode <b>{period}</b> zijn gearchiveerd, "
        "of dat er voor deze maanden geen bestaan?",
        "de": "Bestätigen Sie, dass alle Kontoauszüge des Zeitraums <b>{period}</b> archiviert sind "
        "oder dass für diese Monate keine existieren?",
        "en": "Do you confirm that all the bank statements of the period <b>{period}</b> are archived, "
        "or that none exist for these months?",
    },
    "da_st_confirmed": {
        "fr": "Extraits de compte confirmés pour la période <b>{period}</b>.",
        "nl": "Bankuittreksels bevestigd voor de periode <b>{period}</b>.",
        "de": "Kontoauszüge bestätigt für den Zeitraum <b>{period}</b>.",
        "en": "Bank statements confirmed for the period <b>{period}</b>.",
    },
    "da_st_failed": {
        "fr": "Impossible d'enregistrer la confirmation des extraits de compte.",
        "nl": "De bevestiging van de bankuittreksels kon niet worden opgeslagen.",
        "de": "Die Bestätigung der Kontoauszüge konnte nicht gespeichert werden.",
        "en": "Unable to save the confirmation of the bank statements.",
    },
    "da_st_action": {
        "fr": "confirmation des extraits de compte",
        "nl": "bevestiging van de bankuittreksels",
        "de": "Bestätigung der Kontoauszüge",
        "en": "confirming the bank statements",
    },
    "da_st_remind": {
        "fr": "<b>Extraits de compte à vérifier</b><br><br>"
        "Pour l'exercice {year}, la période <b>{period}</b> n'est pas encore confirmée "
        "({archived} extrait(s) archivé(s)).<br><br>"
        "Les extraits de compte sont obligatoires dans la comptabilité. "
        "Voulez-vous ouvrir « Documents et Archives » maintenant ?",
        "nl": "<b>Bankuittreksels te controleren</b><br><br>"
        "Voor boekjaar {year} is de periode <b>{period}</b> nog niet bevestigd "
        "({archived} uittreksel(s) gearchiveerd).<br><br>"
        "Bankuittreksels zijn verplicht in de boekhouding. "
        "Wilt u «Documenten en Archief» nu openen?",
        "de": "<b>Kontoauszüge zu prüfen</b><br><br>"
        "Für das Geschäftsjahr {year} ist der Zeitraum <b>{period}</b> noch nicht bestätigt "
        "({archived} Auszug/Auszüge archiviert).<br><br>"
        "Kontoauszüge sind in der Buchhaltung verpflichtend. "
        "Möchten Sie jetzt „Dokumente und Archiv“ öffnen?",
        "en": "<b>Bank statements to check</b><br><br>"
        "For fiscal year {year}, the period <b>{period}</b> is not confirmed yet "
        "({archived} statement(s) archived).<br><br>"
        "Bank statements are mandatory in the accounts. "
        "Do you want to open \"Documents and Archive\" now?",
    },
    "da_col_file": {"fr": "Fichier / Pièce", "nl": "Bestand / Stuk", "de": "Datei / Beleg", "en": "File / Document"},
    "da_col_added": {"fr": "Date d'ajout", "nl": "Toevoegingsdatum", "de": "Hinzugefügt am", "en": "Date Added"},
    "da_col_category": {"fr": "Catégorie", "nl": "Categorie", "de": "Kategorie", "en": "Category"},
    "da_col_note": {"fr": "Description / Note", "nl": "Beschrijving / Nota", "de": "Beschreibung / Notiz", "en": "Description / Note"},
    "da_col_size": {"fr": "Taille", "nl": "Grootte", "de": "Größe", "en": "Size"},
    "da_col_status": {"fr": "Statut Conteneur", "nl": "Containerstatus", "de": "Containerstatus", "en": "Container Status"},
    "da_size_unit": {"fr": "Ko", "nl": "kB", "de": "KB", "en": "KB"},
    "da_status_archived": {
        "fr": "Archivé .asbel",
        "nl": "Gearchiveerd .asbel",
        "de": "Archiviert .asbel",
        "en": "Archived .asbel",
    },
    "da_default_note": {
        "fr": "Pièce justificative / Document archivé",
        "nl": "Bewijsstuk / Gearchiveerd document",
        "de": "Beleg / Archiviertes Dokument",
        "en": "Supporting document / Archived document",
    },
    "da_dropped_note": {
        "fr": "Ajouté par glisser-déposer",
        "nl": "Toegevoegd via slepen en neerzetten",
        "de": "Per Drag and Drop hinzugefügt",
        "en": "Added by drag and drop",
    },
    "da_empty_table": {
        "fr": "Aucun document dans cette catégorie.",
        "nl": "Geen documenten in deze categorie.",
        "de": "Keine Dokumente in dieser Kategorie.",
        "en": "No document in this category.",
    },
    "da_drop_title": {
        "fr": "Ajout de document par glisser-déposer",
        "nl": "Document toevoegen via slepen en neerzetten",
        "de": "Dokument per Drag and Drop hinzufügen",
        "en": "Adding a document by drag and drop",
    },
    "da_drop_done_title": {
        "fr": "Glisser-Déposer",
        "nl": "Slepen en Neerzetten",
        "de": "Drag and Drop",
        "en": "Drag and Drop",
    },
    "da_drop_done": {
        "fr": "<b>{count} fichier(s) archivé(s) avec succès !</b>",
        "nl": "<b>{count} bestand(en) succesvol gearchiveerd!</b>",
        "de": "<b>{count} Datei(en) erfolgreich archiviert!</b>",
        "en": "<b>{count} file(s) archived successfully!</b>",
    },
    "da_attach_title": {
        "fr": "Ajout d'un document aux archives",
        "nl": "Een document aan het archief toevoegen",
        "de": "Ein Dokument zum Archiv hinzufügen",
        "en": "Adding a document to the archive",
    },
    "da_all_files_filter": {
        "fr": "Tous les fichiers (*.pdf *.png *.jpg *.jpeg *.csv *.json *.asbel)",
        "nl": "Alle bestanden (*.pdf *.png *.jpg *.jpeg *.csv *.json *.asbel)",
        "de": "Alle Dateien (*.pdf *.png *.jpg *.jpeg *.csv *.json *.asbel)",
        "en": "All files (*.pdf *.png *.jpg *.jpeg *.csv *.json *.asbel)",
    },
    "da_archive_failed": {
        "fr": "Erreur lors de l'archivage : {error}",
        "nl": "Fout bij het archiveren: {error}",
        "de": "Fehler beim Archivieren: {error}",
        "en": "Error during archiving: {error}",
    },
    "da_classify_title": {
        "fr": "Classification du document",
        "nl": "Classificatie van het document",
        "de": "Klassifizierung des Dokuments",
        "en": "Classification of the document",
    },
    "da_categories_title": {
        "fr": "Gestion des catégories",
        "nl": "Beheer van de categorieën",
        "de": "Verwaltung der Kategorien",
        "en": "Management of the categories",
    },
    # Password of the encrypted backups
    "pw_field": {"fr": "Mot de passe :", "nl": "Wachtwoord:", "de": "Passwort:", "en": "Password:"},
    "pw_field_confirm": {"fr": "Confirmation :", "nl": "Bevestiging:", "de": "Bestätigung:", "en": "Confirmation:"},
    "pw_empty": {
        "fr": "Le mot de passe est obligatoire.",
        "nl": "Het wachtwoord is verplicht.",
        "de": "Das Passwort ist erforderlich.",
        "en": "The password is required.",
    },
    "pw_too_short": {
        "fr": "Le mot de passe doit comporter au moins {count} caractères.",
        "nl": "Het wachtwoord moet minstens {count} tekens bevatten.",
        "de": "Das Passwort muss mindestens {count} Zeichen enthalten.",
        "en": "The password must contain at least {count} characters.",
    },
    "pw_mismatch": {
        "fr": "Les deux mots de passe ne sont pas identiques.",
        "nl": "De twee wachtwoorden zijn niet identiek.",
        "de": "Die beiden Passwörter sind nicht identisch.",
        "en": "The two passwords are not identical.",
    },
    "pw_backup_prompt": {
        "fr": "La sauvegarde sera chiffrée avec un mot de passe (AES-256). "
        "<b>Conservez-le précieusement : sans lui, la sauvegarde est définitivement irrécupérable.</b>",
        "nl": "De back-up wordt versleuteld met een wachtwoord (AES-256). "
        "<b>Bewaar het zorgvuldig: zonder dit wachtwoord is de back-up definitief onherstelbaar.</b>",
        "de": "Die Sicherung wird mit einem Passwort verschlüsselt (AES-256). "
        "<b>Bewahren Sie es sorgfältig auf: Ohne Passwort ist die Sicherung endgültig nicht wiederherstellbar.</b>",
        "en": "The backup will be encrypted with a password (AES-256). "
        "<b>Keep it safe: without it, the backup is permanently unrecoverable.</b>",
    },
    "pw_open_title": {
        "fr": "Sauvegarde chiffrée",
        "nl": "Versleutelde back-up",
        "de": "Verschlüsselte Sicherung",
        "en": "Encrypted backup",
    },
    "pw_open_prompt": {
        "fr": "Le fichier <b>{name}</b> est chiffré. Saisissez son mot de passe.",
        "nl": "Het bestand <b>{name}</b> is versleuteld. Voer het wachtwoord in.",
        "de": "Die Datei <b>{name}</b> ist verschlüsselt. Geben Sie das Passwort ein.",
        "en": "The file <b>{name}</b> is encrypted. Enter its password.",
    },
    "pw_wrong": {
        "fr": "Mot de passe incorrect, ou fichier chiffré corrompu.",
        "nl": "Onjuist wachtwoord, of het versleutelde bestand is beschadigd.",
        "de": "Falsches Passwort oder beschädigte verschlüsselte Datei.",
        "en": "Wrong password, or the encrypted file is corrupted.",
    },
    "da_backup_dialog": {
        "fr": "Sélectionner l'emplacement de la sauvegarde externe (.asbel)",
        "nl": "Kies waar de externe back-up wordt opgeslagen (.asbel)",
        "de": "Speicherort der externen Sicherung wählen (.asbel)",
        "en": "Choose where to save the external backup (.asbel)",
    },
    "da_container_filter": {
        "fr": "Conteneurs d'exercice ASB€L (*.asbel *.zip)",
        "nl": "ASB€L-boekjaarcontainers (*.asbel *.zip)",
        "de": "ASB€L-Geschäftsjahrcontainer (*.asbel *.zip)",
        "en": "ASB€L fiscal year containers (*.asbel *.zip)",
    },
    "da_backup_title": {
        "fr": "Sauvegarde Externe",
        "nl": "Externe Back-up",
        "de": "Externe Sicherung",
        "en": "External Backup",
    },
    "da_backup_done": {
        "fr": "<b>Sauvegarde externe chiffrée du conteneur d'exercice créée avec succès !</b><br><br><b>Emplacement :</b><br>{path}"
        "<br><br>Conservez bien votre mot de passe : sans lui, cette sauvegarde est irrécupérable.",
        "nl": "<b>Versleutelde externe back-up van de boekjaarcontainer succesvol aangemaakt!</b><br><br><b>Locatie:</b><br>{path}"
        "<br><br>Bewaar uw wachtwoord goed: zonder dit wachtwoord is deze back-up onherstelbaar.",
        "de": "<b>Verschlüsselte externe Sicherung des Geschäftsjahrcontainers erfolgreich erstellt!</b><br><br><b>Speicherort:</b><br>{path}"
        "<br><br>Bewahren Sie Ihr Passwort gut auf: Ohne Passwort ist diese Sicherung nicht wiederherstellbar.",
        "en": "<b>Encrypted external backup of the fiscal year container created successfully!</b><br><br><b>Location:</b><br>{path}"
        "<br><br>Keep your password safe: without it, this backup is unrecoverable.",
    },
    "da_task_failed": {
        "fr": "L'opération a échoué : {error}",
        "nl": "De bewerking is mislukt: {error}",
        "de": "Der Vorgang ist fehlgeschlagen: {error}",
        "en": "The operation failed: {error}",
    },
    "da_none_to_delete": {
        "fr": "Aucun document archivé à supprimer.",
        "nl": "Er is geen gearchiveerd document om te verwijderen.",
        "de": "Kein archiviertes Dokument zum Löschen.",
        "en": "No archived document to delete.",
    },
    "da_delete_confirm": {
        "fr": "<b>Voulez-vous supprimer définitivement le document archivé :</b><br><br>• {name} ?",
        "nl": "<b>Wilt u het gearchiveerde document definitief verwijderen:</b><br><br>• {name} ?",
        "de": "<b>Möchten Sie das archivierte Dokument endgültig löschen:</b><br><br>• {name} ?",
        "en": "<b>Do you want to permanently delete the archived document:</b><br><br>• {name} ?",
    },
    "da_deleted": {
        "fr": "Le document a été supprimé de l'archive.",
        "nl": "Het document is uit het archief verwijderd.",
        "de": "Das Dokument wurde aus dem Archiv gelöscht.",
        "en": "The document has been deleted from the archive.",
    },
    "da_delete_failed": {
        "fr": "Impossible de supprimer le fichier : {error}",
        "nl": "Het bestand kon niet worden verwijderd: {error}",
        "de": "Die Datei konnte nicht gelöscht werden: {error}",
        "en": "Unable to delete the file: {error}",
    },
    "da_select_to_delete": {
        "fr": "Veuillez cliquer sur un document dans le tableau pour le sélectionner avant de supprimer.",
        "nl": "Klik op een document in de tabel om het te selecteren vóór het verwijderen.",
        "de": "Klicken Sie vor dem Löschen auf ein Dokument in der Tabelle, um es auszuwählen.",
        "en": "Click a document in the table to select it before deleting.",
    },
    # Document dialogs (archives)
    "dd_dialog": {
        "fr": "Catégories de Documents",
        "nl": "Documentcategorieën",
        "de": "Dokumentkategorien",
        "en": "Document Categories",
    },
    "dd_classify_window": {
        "fr": "ASB€L — Classement de : {name}",
        "nl": "ASB€L — Indeling van: {name}",
        "de": "ASB€L — Ablage von: {name}",
        "en": "ASB€L — Filing of: {name}",
    },
    "dd_classify_header": {
        "fr": "<b>Classement et Catégorie de Document</b>",
        "nl": "<b>Indeling en Categorie van het Document</b>",
        "de": "<b>Ablage und Kategorie des Dokuments</b>",
        "en": "<b>Document Filing and Category</b>",
    },
    "dd_note_hint": {
        "fr": "ex. Facture traiteur du souper / Reçu cotisation",
        "nl": "bv. Factuur traiteur van het souper / Ontvangstbewijs bijdrage",
        "de": "z. B. Catering-Rechnung des Essens / Beitragsquittung",
        "en": "e.g. Caterer invoice for the dinner / Dues receipt",
    },
    "dd_field_file": {"fr": "Fichier :", "nl": "Bestand:", "de": "Datei:", "en": "File:"},
    "dd_field_category": {"fr": "Catégorie :", "nl": "Categorie:", "de": "Kategorie:", "en": "Category:"},
    "dd_field_note": {
        "fr": "Description / Note :",
        "nl": "Beschrijving / Nota:",
        "de": "Beschreibung / Notiz:",
        "en": "Description / Note:",
    },
    "dd_save_button": {
        "fr": "Classer le document",
        "nl": "Document indelen",
        "de": "Dokument ablegen",
        "en": "File document",
    },
    "dd_save_tooltip": {
        "fr": "Enregistrer le classement du document",
        "nl": "De indeling van het document opslaan",
        "de": "Die Ablage des Dokuments speichern",
        "en": "Save the filing of the document",
    },
    "dd_archived_title": {
        "fr": "Document Archivé",
        "nl": "Document Gearchiveerd",
        "de": "Dokument Archiviert",
        "en": "Document Archived",
    },
    "dd_archived": {
        "fr": "<b>Fichier {name} archivé dans la catégorie '{category}' !</b>",
        "nl": "<b>Bestand {name} gearchiveerd in de categorie '{category}'!</b>",
        "de": "<b>Datei {name} in der Kategorie '{category}' archiviert!</b>",
        "en": "<b>File {name} archived in the category '{category}'!</b>",
    },
    "dd_manage_window": {
        "fr": "ASB€L — Gestionnaire des Catégories de Documents",
        "nl": "ASB€L — Beheer van de Documentcategorieën",
        "de": "ASB€L — Verwaltung der Dokumentkategorien",
        "en": "ASB€L — Document Categories Manager",
    },
    "dd_manage_header": {
        "fr": "<b>Catégories de Classement des Documents</b>",
        "nl": "<b>Ordeningscategorieën van de Documenten</b>",
        "de": "<b>Ablagekategorien der Dokumente</b>",
        "en": "<b>Document Filing Categories</b>",
    },
    "dd_existing": {
        "fr": "<b>Catégories de classement existantes :</b>",
        "nl": "<b>Bestaande ordeningscategorieën:</b>",
        "de": "<b>Vorhandene Ablagekategorien:</b>",
        "en": "<b>Existing filing categories:</b>",
    },
    "dd_add_button": {
        "fr": "Nouvelle catégorie",
        "nl": "Nieuwe categorie",
        "de": "Neue Kategorie",
        "en": "New category",
    },
    "dd_add_tooltip": {
        "fr": "Ajouter une nouvelle catégorie de classement",
        "nl": "Een nieuwe ordeningscategorie toevoegen",
        "de": "Eine neue Ablagekategorie hinzufügen",
        "en": "Add a new filing category",
    },
    "dd_new_title": {"fr": "Nouvelle Catégorie", "nl": "Nieuwe Categorie", "de": "Neue Kategorie", "en": "New Category"},
    "dd_new_prompt": {
        "fr": "Intitulé de la catégorie (ex. Subsides / Subventions) :",
        "nl": "Naam van de categorie (bv. Subsidies / Toelagen):",
        "de": "Bezeichnung der Kategorie (z. B. Zuschüsse / Fördermittel):",
        "en": "Category name (e.g. Grants / Subsidies):",
    },
    "dd_added_title": {
        "fr": "Catégorie Ajoutée",
        "nl": "Categorie Toegevoegd",
        "de": "Kategorie Hinzugefügt",
        "en": "Category Added",
    },
    "dd_added": {
        "fr": "Catégorie <b>'{name}'</b> ajoutée avec succès !",
        "nl": "Categorie <b>'{name}'</b> succesvol toegevoegd!",
        "de": "Kategorie <b>'{name}'</b> erfolgreich hinzugefügt!",
        "en": "Category <b>'{name}'</b> added successfully!",
    },
    "dd_rename_tooltip": {
        "fr": "Renommer la catégorie sélectionnée et ses documents",
        "nl": "De geselecteerde categorie en haar documenten hernoemen",
        "de": "Die ausgewählte Kategorie und ihre Dokumente umbenennen",
        "en": "Rename the selected category and its documents",
    },
    "dd_delete_tooltip": {
        "fr": "Supprimer la catégorie sélectionnée (uniquement si aucun document ne l'utilise)",
        "nl": "De geselecteerde categorie verwijderen (alleen als geen enkel document ze gebruikt)",
        "de": "Die ausgewählte Kategorie löschen (nur wenn kein Dokument sie verwendet)",
        "en": "Delete the selected category (only if no document uses it)",
    },
    "dd_rename_title": {
        "fr": "Renommer la Catégorie",
        "nl": "Categorie Hernoemen",
        "de": "Kategorie Umbenennen",
        "en": "Rename Category",
    },
    "dd_rename_prompt": {
        "fr": "Nouveau nom pour la catégorie '{name}' :",
        "nl": "Nieuwe naam voor de categorie '{name}':",
        "de": "Neuer Name für die Kategorie '{name}':",
        "en": "New name for the category '{name}':",
    },
    "dd_renamed": {
        "fr": "Catégorie <b>'{old}'</b> renommée en <b>'{new}'</b>.",
        "nl": "Categorie <b>'{old}'</b> hernoemd naar <b>'{new}'</b>.",
        "de": "Kategorie <b>'{old}'</b> in <b>'{new}'</b> umbenannt.",
        "en": "Category <b>'{old}'</b> renamed to <b>'{new}'</b>.",
    },
    "dd_delete_title": {
        "fr": "Supprimer la Catégorie",
        "nl": "Categorie Verwijderen",
        "de": "Kategorie Löschen",
        "en": "Delete Category",
    },
    "dd_delete_confirm": {
        "fr": "Voulez-vous supprimer la catégorie '{name}' ?",
        "nl": "Wilt u de categorie '{name}' verwijderen?",
        "de": "Möchten Sie die Kategorie '{name}' löschen?",
        "en": "Do you want to delete the category '{name}'?",
    },
    "dd_deleted": {
        "fr": "Catégorie <b>'{name}'</b> supprimée.",
        "nl": "Categorie <b>'{name}'</b> verwijderd.",
        "de": "Kategorie <b>'{name}'</b> gelöscht.",
        "en": "Category <b>'{name}'</b> deleted.",
    },
    "dd_name_empty": {
        "fr": "Le nom de la catégorie est obligatoire.",
        "nl": "De naam van de categorie is verplicht.",
        "de": "Der Name der Kategorie ist erforderlich.",
        "en": "The category name is required.",
    },
    "dd_name_exists": {
        "fr": "Une catégorie porte déjà ce nom.",
        "nl": "Er bestaat al een categorie met deze naam.",
        "de": "Eine Kategorie mit diesem Namen existiert bereits.",
        "en": "A category with this name already exists.",
    },
    "dd_default_protected": {
        "fr": "Les catégories par défaut ne peuvent être ni renommées ni supprimées. Seules vos propres catégories le peuvent.",
        "nl": "De standaardcategorieën kunnen niet worden hernoemd of verwijderd. Alleen uw eigen categorieën kunnen dat.",
        "de": "Die Standardkategorien können weder umbenannt noch gelöscht werden. Nur Ihre eigenen Kategorien können das.",
        "en": "The default categories can be neither renamed nor deleted. Only your own categories can.",
    },
    "dd_in_use": {
        "fr": "La catégorie <b>'{name}'</b> contient {count} document(s) et ne peut pas être supprimée. Déplacez d'abord ses documents vers une autre catégorie.",
        "nl": "De categorie <b>'{name}'</b> bevat {count} document(en) en kan niet worden verwijderd. Verplaats eerst haar documenten naar een andere categorie.",
        "de": "Die Kategorie <b>'{name}'</b> enthält {count} Dokument(e) und kann nicht gelöscht werden. Verschieben Sie zuerst ihre Dokumente in eine andere Kategorie.",
        "en": "The category <b>'{name}'</b> contains {count} document(s) and cannot be deleted. First move its documents to another category.",
    },
    # Legal dialogs (organization details, deadlines calendar)
    "ld_org_dialog": {
        "fr": "Coordonnées Officielles de l'ASBL",
        "nl": "Officiële Gegevens van de VZW",
        "de": "Offizielle Angaben der WBO",
        "en": "Official Details of the NPO",
    },
    "ld_org_header": {
        "fr": "<b>Coordonnées Officielles de l'Association</b>",
        "nl": "<b>Officiële Gegevens van de Vereniging</b>",
        "de": "<b>Offizielle Angaben der Vereinigung</b>",
        "en": "<b>Official Details of the Association</b>",
    },
    "ld_org_subtitle": {
        "fr": "<i>Ces informations figurent sur l'Annexe 8 PDF, les reçus et les extraits officiels de l'exercice.</i>",
        "nl": "<i>Deze gegevens staan op Bijlage 8 PDF, de ontvangstbewijzen en de officiële uittreksels van het boekjaar.</i>",
        "de": "<i>Diese Angaben erscheinen auf der Anlage 8 PDF, den Quittungen und den offiziellen Auszügen des Geschäftsjahres.</i>",
        "en": "<i>This information appears on the Annex 8 PDF, the receipts and the official statements of the fiscal year.</i>",
    },
    "ld_org_name_hint": {"fr": "ex. Votre ASBL", "nl": "bv. Uw VZW", "de": "z. B. Ihre WBO", "en": "e.g. Your NPO"},
    "ld_org_cbe_hint": {"fr": "ex. 0123.456.789", "nl": "bv. 0123.456.789", "de": "z. B. 0123.456.789", "en": "e.g. 0123.456.789"},
    "ld_org_iban_hint": {
        "fr": "ex. BE68 0000 0000 0000",
        "nl": "bv. BE68 0000 0000 0000",
        "de": "z. B. BE68 0000 0000 0000",
        "en": "e.g. BE68 0000 0000 0000",
    },
    "ld_org_field_name": {"fr": "Nom de l'ASBL :", "nl": "Naam van de VZW:", "de": "Name der WBO:", "en": "Name of the NPO:"},
    "ld_org_field_cbe": {"fr": "N° BCE / BCE :", "nl": "KBO-nummer:", "de": "ZDU-Nummer:", "en": "CBE number:"},
    "ld_org_field_iban": {"fr": "IBAN Bancaire :", "nl": "Bank-IBAN:", "de": "Bank-IBAN:", "en": "Bank IBAN:"},
    "ld_org_field_purpose": {
        "fr": "Objet / Description :",
        "nl": "Doel / Beschrijving:",
        "de": "Zweck / Beschreibung:",
        "en": "Purpose / Description:",
    },
    "ld_org_save_tooltip": {
        "fr": "Enregistrer dans le conteneur (.asbel)",
        "nl": "Opslaan in de container (.asbel)",
        "de": "Im Container speichern (.asbel)",
        "en": "Save in the container (.asbel)",
    },
    "ld_org_saved_title": {"fr": "Enregistrement", "nl": "Opslag", "de": "Speicherung", "en": "Saving"},
    "ld_org_saved": {
        "fr": "Coordonnées de l'ASBL enregistrées avec succès dans le conteneur d'exercice !",
        "nl": "Gegevens van de VZW succesvol opgeslagen in de boekjaarcontainer!",
        "de": "Angaben der WBO erfolgreich im Geschäftsjahrcontainer gespeichert!",
        "en": "Details of the NPO saved successfully in the fiscal year container!",
    },
    "ld_org_save_failed": {
        "fr": "Erreur lors de la sauvegarde : {error}",
        "nl": "Fout bij het opslaan: {error}",
        "de": "Fehler beim Speichern: {error}",
        "en": "Error while saving: {error}",
    },
    "ld_help_ubo": {"fr": "Guide UBO", "nl": "UBO-gids", "de": "UBO-Leitfaden", "en": "UBO guide"},
    "ld_help_ubo_tooltip": {
        "fr": "Consulter les règles relatives au Registre UBO et Moniteur Belge",
        "nl": "De regels over het UBO-register en het Belgisch Staatsblad raadplegen",
        "de": "Die Regeln zum UBO-Register und zum Belgischen Staatsblatt aufrufen",
        "en": "Open the rules on the UBO Register and the Belgian Official Gazette",
    },
    "ld_cal_dialog": {
        "fr": "Calendrier et Échéancier Réglementaire Belge",
        "nl": "Belgische Wettelijke Kalender en Deadlines",
        "de": "Belgischer Gesetzlicher Kalender und Fristenplan",
        "en": "Belgian Regulatory Calendar and Schedule",
    },
    "ld_cal_header": {
        "fr": "<b>Calendrier et Échéancier des Formalités Légales et Fiscales</b>",
        "nl": "<b>Kalender en Deadlines van de Wettelijke en Fiscale Formaliteiten</b>",
        "de": "<b>Kalender und Fristenplan der Gesetzlichen und Steuerlichen Formalitäten</b>",
        "en": "<b>Calendar and Schedule of Legal and Tax Formalities</b>",
    },
    "ld_cal_subtitle": {
        "fr": "<i>Suivi des obligations réglementaires belges pour Nano-ASBL (Assemblées, Greffe, TVA, IPM, UBO). "
        "Double-cliquez sur une ligne pour faire défiler son statut (À réaliser, Effectuée, Dispensée).</i>",
        "nl": "<i>Opvolging van de Belgische wettelijke verplichtingen voor Nano-VZW's (Vergaderingen, Griffie, btw, RPB, UBO). "
        "Dubbelklik op een rij om de status te laten doorlopen (Uit te voeren, Uitgevoerd, Vrijgesteld).</i>",
        "de": "<i>Überwachung der belgischen gesetzlichen Pflichten für Nano-WBO (Versammlungen, Kanzlei, MwSt., IPM, UBO). "
        "Doppelklicken Sie auf eine Zeile, um den Status durchzuschalten (Zu erledigen, Erledigt, Befreit).</i>",
        "en": "<i>Follow-up of the Belgian regulatory obligations for Nano-NPOs (Assemblies, Registry, VAT, IPM, UBO). "
        "Double-click a row to cycle its status (To do, Done, Exempt).</i>",
    },
    "ld_col_due": {"fr": "Date Limite", "nl": "Uiterste Datum", "de": "Frist", "en": "Due Date"},
    "ld_col_title": {
        "fr": "Formalité / Obligation Légale",
        "nl": "Formaliteit / Wettelijke Verplichting",
        "de": "Formalität / Gesetzliche Pflicht",
        "en": "Formality / Legal Obligation",
    },
    "ld_col_recipient": {
        "fr": "Destinataire / Organisme",
        "nl": "Ontvanger / Instantie",
        "de": "Empfänger / Behörde",
        "en": "Recipient / Body",
    },
    "ld_col_status": {
        "fr": "Statut Réglementaire",
        "nl": "Wettelijke Status",
        "de": "Gesetzlicher Status",
        "en": "Regulatory Status",
    },
    "ld_col_status_short": {"fr": "Statut", "nl": "Status", "de": "Status", "en": "Status"},
    "ld_cal_empty": {
        "fr": "Aucune échéance réglementaire définie.",
        "nl": "Geen wettelijke deadline vastgelegd.",
        "de": "Keine gesetzliche Frist festgelegt.",
        "en": "No regulatory deadline defined.",
    },
    "ld_add_button": {"fr": "Nouvelle échéance", "nl": "Nieuwe deadline", "de": "Neue Frist", "en": "New deadline"},
    "ld_add_tooltip": {
        "fr": "Ajouter une échéance personnalisée",
        "nl": "Een aangepaste deadline toevoegen",
        "de": "Eine eigene Frist hinzufügen",
        "en": "Add a custom deadline",
    },
    "ld_add_title": {"fr": "Nouvelle Échéance", "nl": "Nieuwe Deadline", "de": "Neue Frist", "en": "New Deadline"},
    "ld_add_prompt_title": {
        "fr": "Intitulé de la formalité / obligation :",
        "nl": "Naam van de formaliteit / verplichting:",
        "de": "Bezeichnung der Formalität / Pflicht:",
        "en": "Name of the formality / obligation:",
    },
    "ld_add_prompt_date": {
        "fr": "Date limite (JJ/MM, ex. 15/10) :",
        "nl": "Uiterste datum (DD/MM, bv. 15/10):",
        "de": "Frist (TT/MM, z. B. 15/10):",
        "en": "Due date (DD/MM, e.g. 15/10):",
    },
    "ld_add_prompt_recipient": {
        "fr": "Destinataire / Organisme (ex. Commune, Bailleur) :",
        "nl": "Ontvanger / Instantie (bv. Gemeente, Subsidiegever):",
        "de": "Empfänger / Behörde (z. B. Gemeinde, Geldgeber):",
        "en": "Recipient / Body (e.g. Municipality, Funder):",
    },
    "ld_overdue_dialog": {
        "fr": "Rappel des Échéances Légales en Retard",
        "nl": "Herinnering aan Achterstallige Wettelijke Deadlines",
        "de": "Erinnerung an Überfällige Gesetzliche Fristen",
        "en": "Reminder of Overdue Legal Deadlines",
    },
    "ld_overdue_header": {
        "fr": "<b>Rappel des Échéances Légales en Retard — Exercice {year}</b>",
        "nl": "<b>Herinnering aan Achterstallige Wettelijke Deadlines — Boekjaar {year}</b>",
        "de": "<b>Erinnerung an Überfällige Gesetzliche Fristen — Geschäftsjahr {year}</b>",
        "en": "<b>Reminder of Overdue Legal Deadlines — Fiscal Year {year}</b>",
    },
    "ld_overdue_subtitle": {
        "fr": "<i>Attention : <b>{count} formalité(s) réglementaire(s)</b> présente(nt) une date dépassée et n'a/ont pas été marquée(s) comme effectuée(s).</i>",
        "nl": "<i>Opgelet: <b>{count} wettelijke formaliteit(en)</b> heeft/hebben een overschreden datum en is/zijn niet als uitgevoerd gemarkeerd.</i>",
        "de": "<i>Achtung: <b>{count} gesetzliche Formalität(en)</b> hat/haben ein überschrittenes Datum und wurde(n) nicht als erledigt markiert.</i>",
        "en": "<i>Warning: <b>{count} regulatory formality/formalities</b> has/have passed the due date and has/have not been marked as done.</i>",
    },
    "ld_open_calendar": {
        "fr": "Ouvrir le calendrier",
        "nl": "Kalender openen",
        "de": "Kalender öffnen",
        "en": "Open calendar",
    },
    "ld_open_calendar_tooltip": {
        "fr": "Ouvrir le calendrier complet des échéances",
        "nl": "De volledige kalender van de deadlines openen",
        "de": "Den vollständigen Fristenkalender öffnen",
        "en": "Open the full calendar of deadlines",
    },
    "ld_ignore": {"fr": "Ignorer", "nl": "Negeren", "de": "Ignorieren", "en": "Ignore"},
    "ld_ignore_tooltip": {
        "fr": "Ignorer ce rappel pour l'instant",
        "nl": "Deze herinnering voorlopig negeren",
        "de": "Diese Erinnerung vorerst ignorieren",
        "en": "Ignore this reminder for now",
    },
    "ld_org_purpose_hint": {
        "fr": "ex. Organisation d'activités culturelles et sportives",
        "nl": "bv. Organisatie van culturele en sportieve activiteiten",
        "de": "z. B. Organisation kultureller und sportlicher Aktivitäten",
        "en": "e.g. Organization of cultural and sports activities",
    },
    "ld_action_org": {
        "fr": "modification des coordonnées de l'ASBL",
        "nl": "wijziging van de gegevens van de VZW",
        "de": "Änderung der Angaben der WBO",
        "en": "editing the details of the NPO",
    },
    "ld_action_calendar": {
        "fr": "consultation de l'échéancier",
        "nl": "raadpleging van de kalender",
        "de": "Einsicht in den Fristenplan",
        "en": "viewing the legal calendar",
    },
    "ld_all_done": {
        "fr": "Toutes formalités à jour",
        "nl": "Alle formaliteiten in orde",
        "de": "Alle Formalitäten erledigt",
        "en": "All formalities up to date",
    },
    "ld_date_invalid_title": {"fr": "Date invalide", "nl": "Ongeldige datum", "de": "Ungültiges Datum", "en": "Invalid date"},
    "ld_date_invalid": {
        "fr": "Saisissez la date limite au format JJ/MM (ex. 15/10).",
        "nl": "Voer de uiterste datum in als DD/MM (bv. 15/10).",
        "de": "Geben Sie die Frist im Format TT/MM ein (z. B. 15/10).",
        "en": "Enter the due date in the DD/MM format (e.g. 15/10).",
    },
    # Legal calendar — stored codes of the standard deadlines
    "ld_status_todo": {"fr": "À réaliser", "nl": "Uit te voeren", "de": "Zu erledigen", "en": "To do"},
    "ld_status_todo_priority": {
        "fr": "À réaliser (Prioritaire)",
        "nl": "Uit te voeren (Prioritair)",
        "de": "Zu erledigen (Vorrangig)",
        "en": "To do (Priority)",
    },
    "ld_status_done": {
        "fr": "Effectuée / Conforme",
        "nl": "Uitgevoerd / Conform",
        "de": "Erledigt / Konform",
        "en": "Done / Compliant",
    },
    "ld_status_exempt": {
        "fr": "Dispensée",
        "nl": "Vrijgesteld",
        "de": "Befreit",
        "en": "Exempt",
    },
    "ld_delete_tooltip": {
        "fr": "Supprimer l'échéance personnalisée sélectionnée",
        "nl": "De geselecteerde aangepaste deadline verwijderen",
        "de": "Die ausgewählte eigene Frist löschen",
        "en": "Delete the selected custom deadline",
    },
    "ld_delete_title": {
        "fr": "Suppression d'une échéance",
        "nl": "Verwijdering van een deadline",
        "de": "Löschen einer Frist",
        "en": "Deletion of a deadline",
    },
    "ld_select_to_delete": {
        "fr": "Veuillez cliquer sur une échéance dans le tableau pour la sélectionner avant de supprimer.",
        "nl": "Klik op een deadline in de tabel om ze te selecteren vóór het verwijderen.",
        "de": "Klicken Sie vor dem Löschen auf eine Frist in der Tabelle, um sie auszuwählen.",
        "en": "Click a deadline in the table to select it before deleting.",
    },
    "ld_delete_standard": {
        "fr": "Les échéances légales standard ne peuvent pas être supprimées. Seules les échéances personnalisées le peuvent.",
        "nl": "De standaard wettelijke deadlines kunnen niet worden verwijderd. Alleen aangepaste deadlines kunnen dat.",
        "de": "Die gesetzlichen Standardfristen können nicht gelöscht werden. Nur eigene Fristen können gelöscht werden.",
        "en": "The standard legal deadlines cannot be deleted. Only custom deadlines can.",
    },
    "ld_delete_confirm": {
        "fr": "Voulez-vous supprimer l'échéance personnalisée '{title}' ?",
        "nl": "Wilt u de aangepaste deadline '{title}' verwijderen?",
        "de": "Möchten Sie die eigene Frist '{title}' löschen?",
        "en": "Do you want to delete the custom deadline '{title}'?",
    },
    "ld_title_ipm_return": {
        "fr": "Déclaration Taxe sur le Patrimoine (IPM)",
        "nl": "Aangifte taks op het vermogen (RPB)",
        "de": "Erklärung Vermögenssteuer (IPM)",
        "en": "Patrimony Tax Return (IPM)",
    },
    "ld_title_vat_listing": {
        "fr": "Listing Clients TVA (Franchise Art. 56bis)",
        "nl": "Klantenlisting btw (Vrijstelling Art. 56bis)",
        "de": "MwSt.-Kundenliste (Befreiung Art. 56bis)",
        "en": "VAT Customer Listing (Franchise Art. 56bis)",
    },
    "ld_title_general_assembly": {
        "fr": "AG Ordinaire d'Approbation des Comptes",
        "nl": "Gewone AV voor goedkeuring van de rekeningen",
        "de": "Ordentliche GV zur Genehmigung der Konten",
        "en": "Ordinary AG for Approval of the Accounts",
    },
    "ld_title_annual_accounts_filing": {
        "fr": "Dépôt Comptes Annuels (Annexe 8 PDF)",
        "nl": "Neerlegging jaarrekening (Bijlage 8 PDF)",
        "de": "Hinterlegung Jahresabschluss (Anlage 8 PDF)",
        "en": "Filing of Annual Accounts (Annex 8 PDF)",
    },
    "ld_title_ubo_confirmation": {
        "fr": "Confirmation Annuelle Registre UBO",
        "nl": "Jaarlijkse bevestiging UBO-register",
        "de": "Jährliche Bestätigung UBO-Register",
        "en": "Annual UBO Register Confirmation",
    },
    "ld_recipient_fps_finance": {"fr": "SPF Finances", "nl": "FOD Financiën", "de": "FÖD Finanzen", "en": "FPS Finance"},
    "ld_recipient_fps_finance_vat": {
        "fr": "SPF Finances (TVA)",
        "nl": "FOD Financiën (btw)",
        "de": "FÖD Finanzen (MwSt.)",
        "en": "FPS Finance (VAT)",
    },
    "ld_recipient_members_assembly": {"fr": "Membres / AG", "nl": "Leden / AV", "de": "Mitglieder / GV", "en": "Members / AG"},
    "ld_recipient_enterprise_court_registry": {
        "fr": "Greffe Tribunal Entreprise",
        "nl": "Griffie Ondernemingsrechtbank",
        "de": "Kanzlei Unternehmensgericht",
        "en": "Enterprise Court Registry",
    },
    "ld_recipient_ubo_register": {
        "fr": "Registre UBO / Myminfin",
        "nl": "UBO-register / Myminfin",
        "de": "UBO-Register / Myminfin",
        "en": "UBO Register / Myminfin",
    },
    "ld_recipient_gazette_ubo": {
        "fr": "JustAct / Moniteur Belge et Registre UBO",
        "nl": "JustAct / Belgisch Staatsblad en UBO-register",
        "de": "JustAct / Belgisches Staatsblatt und UBO-Register",
        "en": "JustAct / Belgian Official Gazette and UBO Register",
    },
    "ld_recipient_administration": {"fr": "Administration", "nl": "Administratie", "de": "Verwaltung", "en": "Administration"},
    "ld_recipient_internal": {"fr": "Interne", "nl": "Intern", "de": "Intern", "en": "Internal"},
    # Fiscal year wizard and fiscal year requirement dialog
    "fw_default_action": {"fr": "cette action", "nl": "deze actie", "de": "diese Aktion", "en": "this action"},
    "fw_required_dialog": {
        "fr": "Exercice Comptable Requis",
        "nl": "Boekjaar Vereist",
        "de": "Geschäftsjahr Erforderlich",
        "en": "Fiscal Year Required",
    },
    "fw_required_header": {
        "fr": "<b>Aucun exercice comptable ouvert</b>",
        "nl": "<b>Geen boekjaar geopend</b>",
        "de": "<b>Kein Geschäftsjahr geöffnet</b>",
        "en": "<b>No fiscal year open</b>",
    },
    "fw_required_text": {
        "fr": "L'action <b>'{action}'</b> nécessite un exercice comptable actif (.asbel).<br><br>"
        "Voulez-vous ouvrir un exercice existant ou en créer un nouveau ?",
        "nl": "De actie <b>'{action}'</b> vereist een actief boekjaar (.asbel).<br><br>Wilt u een bestaand boekjaar openen of een nieuw aanmaken?",
        "de": "Die Aktion <b>'{action}'</b> erfordert ein aktives Geschäftsjahr (.asbel).<br><br>"
        "Möchten Sie ein vorhandenes Geschäftsjahr öffnen oder ein neues anlegen?",
        "en": "The action <b>'{action}'</b> requires an active fiscal year (.asbel).<br><br>Do you want to open an existing fiscal year or create a new one?",
    },
    "fw_frozen_text": {
        "fr": "<b>L'exercice comptable est actuellement GELÉ (lecture seule).</b><br><br>"
        "L'action <b>'{action}'</b> est bloquée pour préserver l'intégrité de cet exercice clôturé.<br><br>"
        "Pour effectuer cette modification, veuillez d'abord dégeler l'exercice via l'entrée "
        "<b>'Exercice gelé'</b> du menu <b>Fichier</b> dans la barre supérieure.",
        "nl": "<b>Het boekjaar is momenteel BEVROREN (alleen-lezen).</b><br><br>"
        "De actie <b>'{action}'</b> is geblokkeerd om de integriteit van dit afgesloten boekjaar te bewaren.<br><br>"
        "Om deze wijziging door te voeren, moet u het boekjaar eerst ontdooien via de optie "
        "<b>'Boekjaar bevroren'</b> in het menu <b>Bestand</b> in de bovenste balk.",
        "de": "<b>Das Geschäftsjahr ist derzeit EINGEFROREN (nur Lesen).</b><br><br>"
        "Die Aktion <b>'{action}'</b> ist gesperrt, um die Integrität dieses abgeschlossenen Geschäftsjahres zu wahren.<br><br>"
        "Um diese Änderung vorzunehmen, tauen Sie das Geschäftsjahr bitte zuerst über den Eintrag "
        "<b>'Jahr eingefroren'</b> im Menü <b>Datei</b> in der oberen Leiste auf.",
        "en": "<b>The fiscal year is currently FROZEN (read-only).</b><br><br>"
        "The action <b>'{action}'</b> is blocked to preserve the integrity of this closed fiscal year.<br><br>"
        "To make this change, please first unfreeze the fiscal year with the "
        "<b>'Fiscal year frozen'</b> entry of the <b>File</b> menu in the top bar.",
    },
    "fw_wizard_dialog": {
        "fr": "Assistant de Création d'un Nouvel Exercice",
        "nl": "Wizard voor het Aanmaken van een Nieuw Boekjaar",
        "de": "Assistent zur Erstellung eines Neuen Geschäftsjahres",
        "en": "New Fiscal Year Creation Wizard",
    },
    "fw_wizard_header": {
        "fr": "<b>Assistant de Création d'un Nouvel Exercice (.asbel)</b>",
        "nl": "<b>Wizard voor het Aanmaken van een Nieuw Boekjaar (.asbel)</b>",
        "de": "<b>Assistent zur Erstellung eines Neuen Geschäftsjahres (.asbel)</b>",
        "en": "<b>New Fiscal Year Creation Wizard (.asbel)</b>",
    },
    "fw_wizard_subtitle": {
        "fr": "<i>Préparez l'exercice comptable de la nouvelle année. Vous pouvez reporter les données et choisir individuellement les fichiers annexes à importer.</i>",
        "nl": "<i>Bereid het boekjaar van het nieuwe jaar voor. U kunt de gegevens overdragen en afzonderlijk kiezen welke bijlagen u wilt importeren.</i>",
        "de": "<i>Bereiten Sie das Geschäftsjahr des neuen Jahres vor. Sie können die Daten übernehmen und die zu importierenden Anlagen einzeln auswählen.</i>",
        "en": "<i>Prepare the fiscal year of the new year. You can carry the data over and choose individually the annex files to import.</i>",
    },
    "fw_group_year": {
        "fr": "1. Année du nouvel exercice",
        "nl": "1. Jaar van het nieuwe boekjaar",
        "de": "1. Jahr des neuen Geschäftsjahres",
        "en": "1. Year of the new fiscal year",
    },
    "fw_field_year": {
        "fr": "Année de l'exercice comptable :",
        "nl": "Jaar van het boekjaar:",
        "de": "Jahr des Geschäftsjahres:",
        "en": "Year of the fiscal year:",
    },
    "fw_group_mode": {
        "fr": "2. Mode de démarrage de l'exercice",
        "nl": "2. Startwijze van het boekjaar",
        "de": "2. Startmodus des Geschäftsjahres",
        "en": "2. Starting mode of the fiscal year",
    },
    "fw_mode_import": {
        "fr": "Reporter et reprendre les données d'un exercice précédent (Recommandé)",
        "nl": "Gegevens van een vorig boekjaar overdragen en overnemen (Aanbevolen)",
        "de": "Daten eines vorherigen Geschäftsjahres übernehmen (Empfohlen)",
        "en": "Carry over and resume the data of a previous fiscal year (Recommended)",
    },
    "fw_mode_blank": {
        "fr": "Démarrer un exercice totalement vierge (Nouvelle ASBL)",
        "nl": "Een volledig leeg boekjaar starten (Nieuwe VZW)",
        "de": "Ein völlig leeres Geschäftsjahr starten (Neue WBO)",
        "en": "Start a completely blank fiscal year (New NPO)",
    },
    "fw_group_balances": {
        "fr": "Déclaration des soldes initiaux au 01/01",
        "nl": "Opgave van de beginsaldi op 01/01",
        "de": "Angabe der Anfangssalden zum 01/01",
        "en": "Declaration of the opening balances on 01/01",
    },
    "fw_field_bank": {
        "fr": "Solde initial Banque au 01/01 (€) :",
        "nl": "Beginsaldo Bank op 01/01 (€):",
        "de": "Anfangssaldo Bank zum 01/01 (€):",
        "en": "Opening Bank balance on 01/01 (€):",
    },
    "fw_field_cash": {
        "fr": "Solde initial Caisse espèces au 01/01 (€) :",
        "nl": "Beginsaldo Kas contant op 01/01 (€):",
        "de": "Anfangssaldo Barkasse zum 01/01 (€):",
        "en": "Opening Cash balance on 01/01 (€):",
    },
    "fw_group_items": {
        "fr": "3. Éléments et métadonnées à reporter",
        "nl": "3. Over te dragen elementen en metadata",
        "de": "3. Zu übernehmende Elemente und Metadaten",
        "en": "3. Items and metadata to carry over",
    },
    "fw_check_meta": {
        "fr": "Coordonnées de l'ASBL et Métadonnées (Nom, BCE, IBAN)",
        "nl": "Gegevens van de VZW en Metadata (Naam, KBO, IBAN)",
        "de": "Angaben der WBO und Metadaten (Name, ZDU, IBAN)",
        "en": "NPO details and Metadata (Name, CBE, IBAN)",
    },
    "fw_check_balance": {
        "fr": "Report à Nouveau du solde de trésorerie (Banque et Caisse) au 01/01",
        "nl": "Overdracht van het kassaldo (Bank en Kas) op 01/01",
        "de": "Saldovortrag der Finanzmittel (Bank und Kasse) zum 01/01",
        "en": "Carry-over of the treasury balance (Bank and Cash) on 01/01",
    },
    "fw_check_members": {
        "fr": "Registre des Membres et Cotisations",
        "nl": "Register van de Leden en Bijdragen",
        "de": "Register der Mitglieder und Beiträge",
        "en": "Register of Members and Dues",
    },
    "fw_check_governance": {
        "fr": "Modèles et PV de Gouvernance",
        "nl": "Sjablonen en Notulen van het Bestuur",
        "de": "Vorlagen und Protokolle der Governance",
        "en": "Governance Templates and Minutes",
    },
    "fw_check_fixed_assets": {
        "fr": "Registre des immobilisations (valeurs résiduelles reportées au 01/01)",
        "nl": "Register van de vaste activa (restwaarden overgedragen naar 01/01)",
        "de": "Anlagenregister (Restwerte zum 01/01 übernommen)",
        "en": "Fixed assets register (residual values carried over to 01/01)",
    },
    "fw_group_reasons": {
        "fr": "Motifs et sous-catégories d'opérations",
        "nl": "Redenen en subcategorieën van verrichtingen",
        "de": "Motive und Unterkategorien der Vorgänge",
        "en": "Transaction reasons and subcategories",
    },
    "fw_field_reasons": {"fr": "Liste de départ :", "nl": "Startlijst:", "de": "Startliste:", "en": "Starting list:"},
    "fw_reasons_source": {
        "fr": "Reprendre ceux de l'exercice précédent",
        "nl": "Die van het vorige boekjaar overnemen",
        "de": "Die des vorherigen Geschäftsjahres übernehmen",
        "en": "Carry over those of the previous fiscal year",
    },
    "fw_reasons_default": {
        "fr": "Motifs par défaut",
        "nl": "Standaardredenen",
        "de": "Standardmotive",
        "en": "Default reasons",
    },
    "fw_reasons_preset": {
        "fr": "Mon modèle : {name}",
        "nl": "Mijn sjabloon: {name}",
        "de": "Meine Vorlage: {name}",
        "en": "My preset: {name}",
    },
    "fw_check_presets": {
        "fr": "Modèles d'importation bancaire personnalisés (CSV)",
        "nl": "Aangepaste sjablonen voor bankimport (CSV)",
        "de": "Benutzerdefinierte Vorlagen für den Bankimport (CSV)",
        "en": "Custom bank import presets (CSV)",
    },
    "fw_group_annexes": {
        "fr": "4. Sélection des fichiers annexes et pièces à importer",
        "nl": "4. Selectie van de te importeren bijlagen en stukken",
        "de": "4. Auswahl der zu importierenden Anlagen und Belege",
        "en": "4. Selection of the annex files and documents to import",
    },
    "fw_source_label": {"fr": "Exercice source :", "nl": "Bronboekjaar:", "de": "Quellgeschäftsjahr:", "en": "Source fiscal year:"},
    "fw_no_year": {
        "fr": "Aucun exercice actuellement ouvert",
        "nl": "Momenteel geen boekjaar geopend",
        "de": "Derzeit kein Geschäftsjahr geöffnet",
        "en": "No fiscal year currently open",
    },
    "fw_browse_tooltip": {
        "fr": "Sélectionner un autre conteneur .asbel comme source",
        "nl": "Een andere .asbel-container als bron selecteren",
        "de": "Einen anderen .asbel-Container als Quelle auswählen",
        "en": "Select another .asbel container as the source",
    },
    "fw_annexes_info": {
        "fr": "<b>Fichiers annexes et documents joints détectés (hors pièces justificatives) :</b>",
        "nl": "<b>Gedetecteerde bijlagen en bijgevoegde documenten (excl. bewijsstukken):</b>",
        "de": "<b>Erkannte Anlagen und beigefügte Dokumente (ohne Belege):</b>",
        "en": "<b>Detected annex files and attached documents (excluding supporting documents):</b>",
    },
    "fw_select_all": {"fr": "Tout sélectionner", "nl": "Alles selecteren", "de": "Alle auswählen", "en": "Select all"},
    "fw_select_none": {"fr": "Tout désélectionner", "nl": "Niets selecteren", "de": "Keine auswählen", "en": "Select none"},
    "fw_no_source": {
        "fr": "Aucun exercice source sélectionné",
        "nl": "Geen bronboekjaar geselecteerd",
        "de": "Kein Quellgeschäftsjahr ausgewählt",
        "en": "No source fiscal year selected",
    },
    "fw_no_annexes": {
        "fr": "Aucune pièce ou document annexe trouvé dans l'exercice source",
        "nl": "Geen stuk of bijlage gevonden in het bronboekjaar",
        "de": "Kein Beleg oder keine Anlage im Quellgeschäftsjahr gefunden",
        "en": "No document or annex found in the source fiscal year",
    },
    "fw_source_unreadable": {
        "fr": "Impossible de lire les fichiers de cet exercice source",
        "nl": "De bestanden van dit bronboekjaar kunnen niet worden gelezen",
        "de": "Die Dateien dieses Quellgeschäftsjahres können nicht gelesen werden",
        "en": "Unable to read the files of this source fiscal year",
    },
    "fw_pick_source": {
        "fr": "Sélectionner un exercice source (.asbel)",
        "nl": "Een bronboekjaar selecteren (.asbel)",
        "de": "Ein Quellgeschäftsjahr auswählen (.asbel)",
        "en": "Select a source fiscal year (.asbel)",
    },
    "fw_source_required_title": {
        "fr": "Fichier Source Requis",
        "nl": "Bronbestand Vereist",
        "de": "Quelldatei Erforderlich",
        "en": "Source File Required",
    },
    "fw_source_required": {
        "fr": "Veuillez sélectionner un exercice source (.asbel) pour le report de données.",
        "nl": "Selecteer een bronboekjaar (.asbel) voor de overdracht van gegevens.",
        "de": "Wählen Sie ein Quellgeschäftsjahr (.asbel) für die Datenübernahme aus.",
        "en": "Please select a source fiscal year (.asbel) to carry the data over.",
    },
    "fw_save_dialog": {
        "fr": "Enregistrer le nouvel exercice {year}",
        "nl": "Het nieuwe boekjaar {year} opslaan",
        "de": "Das neue Geschäftsjahr {year} speichern",
        "en": "Save the new fiscal year {year}",
    },
    "fw_container_filter": {
        "fr": "Conteneurs d'exercice ASB€L (*.asbel)",
        "nl": "ASB€L-boekjaarcontainers (*.asbel)",
        "de": "ASB€L-Geschäftsjahrcontainer (*.asbel)",
        "en": "ASB€L fiscal year containers (*.asbel)",
    },
    "fw_created_title": {
        "fr": "Nouvel Exercice Créé",
        "nl": "Nieuw Boekjaar Aangemaakt",
        "de": "Neues Geschäftsjahr Erstellt",
        "en": "New Fiscal Year Created",
    },
    "fw_created": {
        "fr": "<b>Nouvel exercice {year} créé et chargé avec succès !</b><br><br>"
        "<b>Fichier conteneur :</b> {file}<br>"
        "{count} fichier(s) annexe(s) et pièce(s) sélectionné(s) ont été importé(s).",
        "nl": "<b>Nieuw boekjaar {year} succesvol aangemaakt en geladen!</b><br><br>"
        "<b>Containerbestand:</b> {file}<br>"
        "{count} geselecteerde bijlage(n) en stuk(ken) zijn geïmporteerd.",
        "de": "<b>Neues Geschäftsjahr {year} erfolgreich erstellt und geladen!</b><br><br>"
        "<b>Containerdatei:</b> {file}<br>"
        "{count} ausgewählte Anlage(n) und Beleg(e) wurden importiert.",
        "en": "<b>New fiscal year {year} created and loaded successfully!</b><br><br>"
        "<b>Container file:</b> {file}<br>"
        "{count} selected annex file(s) and document(s) were imported.",
    },
    "fw_create_failed": {
        "fr": "Impossible de créer l'exercice : {error}",
        "nl": "Het boekjaar kon niet worden aangemaakt: {error}",
        "de": "Das Geschäftsjahr konnte nicht erstellt werden: {error}",
        "en": "Unable to create the fiscal year: {error}",
    },
    "fw_create": {
        "fr": "Créer l'exercice",
        "nl": "Boekjaar aanmaken",
        "de": "Jahr erstellen",
        "en": "Create fiscal year",
    },
    "fw_create_tooltip": {
        "fr": "Créer le conteneur du nouvel exercice (.asbel)",
        "nl": "De container van het nieuwe boekjaar aanmaken (.asbel)",
        "de": "Den Container des neuen Geschäftsjahres erstellen (.asbel)",
        "en": "Create the container of the new fiscal year (.asbel)",
    },
    # Detail dialogs (supporting document viewer and detail sheets)
    "dt_sheet_default": {"fr": "Fiche Détaillée", "nl": "Gedetailleerde Fiche", "de": "Detailkarte", "en": "Detail Record"},
    "dt_sheet_entry": {
        "fr": "Détails de l'Écriture Comptable",
        "nl": "Details van de Boeking",
        "de": "Details des Buchungseintrags",
        "en": "Accounting Entry Details",
    },
    "dt_sheet_member": {
        "fr": "Fiche Membre et Cotisation",
        "nl": "Ledenfiche en Bijdrage",
        "de": "Mitgliedskarte und Beitrag",
        "en": "Member and Dues Record",
    },
    "dt_sheet_sale": {
        "fr": "Fiche Bon de Commande / Vente",
        "nl": "Fiche Bestelbon / Verkoop",
        "de": "Karte Bestellschein / Verkauf",
        "en": "Order Form / Sale Record",
    },
    "dt_sheet_governance": {
        "fr": "Fiche Procès-Verbal et Publication",
        "nl": "Fiche Notulen en Publicatie",
        "de": "Karte Protokoll und Veröffentlichung",
        "en": "Minutes and Publication Record",
    },
    "dt_sheet_regulatory": {
        "fr": "Fiche Simulation Réglementaire",
        "nl": "Fiche Wettelijke Simulatie",
        "de": "Karte Gesetzliche Simulation",
        "en": "Regulatory Simulation Record",
    },
    "dt_field_label": {"fr": "{label} :", "nl": "{label}:", "de": "{label}:", "en": "{label}:"},
    "dt_field_entry_id": {"fr": "Identifiant", "nl": "Identificatie", "de": "Kennung", "en": "Identifier"},
    "dt_field_pcmn_code": {"fr": "Compte PCMN", "nl": "PCMN-rekening", "de": "PCMN-Konto", "en": "PCMN account"},
    "dt_field_supporting_doc": {
        "fr": "Pièce justificative",
        "nl": "Bewijsstuk",
        "de": "Beleg",
        "en": "Supporting document",
    },
    "dt_field_name": {"fr": "Nom", "nl": "Naam", "de": "Name", "en": "Name"},
    "dt_field_address": {"fr": "Adresse postale", "nl": "Postadres", "de": "Postanschrift", "en": "Postal address"},
    "dt_field_admission_date": {
        "fr": "Date d'admission",
        "nl": "Datum van toelating",
        "de": "Aufnahmedatum",
        "en": "Admission date",
    },
    "dt_field_dues_amount": {
        "fr": "Montant de la cotisation (€)",
        "nl": "Bedrag van de bijdrage (€)",
        "de": "Beitragsbetrag (€)",
        "en": "Dues amount (€)",
    },
    "dt_field_dues_status": {
        "fr": "Statut de la cotisation",
        "nl": "Status van de bijdrage",
        "de": "Beitragsstatus",
        "en": "Dues status",
    },
    "dt_field_kind": {"fr": "Nature de l'acte", "nl": "Aard van de akte", "de": "Art des Aktes", "en": "Nature of the act"},
    "dt_field_body": {"fr": "Organe", "nl": "Orgaan", "de": "Organ", "en": "Body"},
    "dt_field_file_name": {"fr": "Fichier", "nl": "Bestand", "de": "Datei", "en": "File"},
    "dt_field_resolutions": {"fr": "Résolutions", "nl": "Besluiten", "de": "Beschlüsse", "en": "Resolutions"},
    "dt_field_ceiling": {
        "fr": "Plafond légal",
        "nl": "Wettelijk plafond",
        "de": "Gesetzliche Obergrenze",
        "en": "Legal ceiling",
    },
    "dt_field_description": {"fr": "Description", "nl": "Beschrijving", "de": "Beschreibung", "en": "Description"},
    "dt_field_campaign": {"fr": "Campagne", "nl": "Campagne", "de": "Aktion", "en": "Campaign"},
    "dt_field_form_status": {
        "fr": "Statut du bon de commande",
        "nl": "Status van de bestelbon",
        "de": "Status des Bestellscheins",
        "en": "Order form status",
    },
    "dt_field_items": {
        "fr": "Quantités commandées",
        "nl": "Bestelde hoeveelheden",
        "de": "Bestellmengen",
        "en": "Ordered quantities",
    },
    "dt_field_received_amount": {
        "fr": "Montant reçu (€)",
        "nl": "Ontvangen bedrag (€)",
        "de": "Erhaltener Betrag (€)",
        "en": "Received amount (€)",
    },
    "dt_doc_title": {"fr": "Pièce Justificative", "nl": "Bewijsstuk", "de": "Beleg", "en": "Supporting Document"},
    "dt_doc_none": {
        "fr": "Aucune pièce justificative physique n'est rattachée à cette écriture.",
        "nl": "Aan deze inschrijving is geen fysiek bewijsstuk gekoppeld.",
        "de": "Diesem Eintrag ist kein physischer Beleg zugeordnet.",
        "en": "No physical supporting document is attached to this entry.",
    },
    "dt_doc_dialog": {"fr": "Document : {name}", "nl": "Document: {name}", "de": "Dokument: {name}", "en": "Document: {name}"},
    "dt_doc_header": {
        "fr": "<b>Document archivé :</b> {name}",
        "nl": "<b>Gearchiveerd document:</b> {name}",
        "de": "<b>Archiviertes Dokument:</b> {name}",
        "en": "<b>Archived document:</b> {name}",
    },
    "dt_doc_meta": {
        "fr": "<b>Taille :</b> {size} Ko &nbsp;|&nbsp; <b>Fichier :</b> {name}",
        "nl": "<b>Grootte:</b> {size} kB &nbsp;|&nbsp; <b>Bestand:</b> {name}",
        "de": "<b>Größe:</b> {size} KB &nbsp;|&nbsp; <b>Datei:</b> {name}",
        "en": "<b>Size:</b> {size} KB &nbsp;|&nbsp; <b>File:</b> {name}",
    },
    "dt_doc_read_failed": {
        "fr": "Impossible de lire le contenu texte : {error}",
        "nl": "De tekstinhoud kan niet worden gelezen: {error}",
        "de": "Der Textinhalt kann nicht gelesen werden: {error}",
        "en": "Unable to read the text content: {error}",
    },
    "dt_doc_binary": {
        "fr": "<br><div style='padding:20px; '><b>Document PDF / Archive Binaire :</b> {name}<br><br>"
        "Ce document est archivé en toute sécurité dans l'exercice comptable .asbel.<br>"
        "Format : {format} ({size} Ko)</div>",
        "nl": "<br><div style='padding:20px; '><b>PDF-document / Binair archief:</b> {name}<br><br>"
        "Dit document is veilig gearchiveerd in het .asbel-boekjaar.<br>"
        "Formaat: {format} ({size} kB)</div>",
        "de": "<br><div style='padding:20px; '><b>PDF-Dokument / Binärarchiv:</b> {name}<br><br>"
        "Dieses Dokument ist sicher im .asbel-Geschäftsjahr archiviert.<br>"
        "Format: {format} ({size} KB)</div>",
        "en": "<br><div style='padding:20px; '><b>PDF document / Binary archive:</b> {name}<br><br>"
        "This document is safely archived in the .asbel fiscal year.<br>"
        "Format: {format} ({size} KB)</div>",
    },
    "dt_open_button": {
        "fr": "Ouvrir le document",
        "nl": "Document openen",
        "de": "Dokument öffnen",
        "en": "Open document",
    },
    "dt_open_tooltip": {
        "fr": "Ouvrir / Visualiser dans l'application système",
        "nl": "Openen / Bekijken in de systeemtoepassing",
        "de": "In der Systemanwendung öffnen / anzeigen",
        "en": "Open / View in the system application",
    },
    "dt_doc_missing": {
        "fr": "<br><div style='padding:20px;  color:var(--danger, #dc2626);'>"
        "<b>Pièce justificative non trouvée :</b> '{name}'<br><br>"
        "L'écriture est bien enregistrée en comptabilité, mais le fichier joint "
        "n'a pas pu être localisé dans le conteneur d'exercice .asbel.</div>",
        "nl": "<br><div style='padding:20px;  color:var(--danger, #dc2626);'>"
        "<b>Bewijsstuk niet gevonden:</b> '{name}'<br><br>"
        "De inschrijving is wel in de boekhouding geregistreerd, maar het bijgevoegde bestand "
        "kon niet worden gevonden in de .asbel-boekjaarcontainer.</div>",
        "de": "<br><div style='padding:20px;  color:var(--danger, #dc2626);'>"
        "<b>Beleg nicht gefunden:</b> '{name}'<br><br>"
        "Der Eintrag ist zwar in der Buchhaltung erfasst, aber die beigefügte Datei "
        "konnte im .asbel-Geschäftsjahrcontainer nicht gefunden werden.</div>",
        "en": "<br><div style='padding:20px;  color:var(--danger, #dc2626);'>"
        "<b>Supporting document not found:</b> '{name}'<br><br>"
        "The entry is recorded in the accounts, but the attached file "
        "could not be located in the .asbel fiscal year container.</div>",
    },
    "dt_view_doc": {"fr": "Voir la pièce", "nl": "Bewijsstuk tonen", "de": "Beleg anzeigen", "en": "View document"},
    "dt_view_doc_tooltip": {
        "fr": "Visualiser la pièce justificative",
        "nl": "Het bewijsstuk bekijken",
        "de": "Den Beleg anzeigen",
        "en": "View the supporting document",
    },
    "dt_delete_tooltip": {
        "fr": "Supprimer cet élément",
        "nl": "Dit element verwijderen",
        "de": "Dieses Element löschen",
        "en": "Delete this item",
    },
    "dt_delete_confirm": {
        "fr": "<b>Êtes-vous sûr de vouloir supprimer définitivement cet élément ?</b><br><br>Cette action ne peut pas être annulée.",
        "nl": "<b>Weet u zeker dat u dit element definitief wilt verwijderen?</b><br><br>Deze actie kan niet ongedaan worden gemaakt.",
        "de": "<b>Sind Sie sicher, dass Sie dieses Element endgültig löschen möchten?</b><br><br>Diese Aktion kann nicht rückgängig gemacht werden.",
        "en": "<b>Are you sure you want to permanently delete this item?</b><br><br>This action cannot be undone.",
    },
    # Budget dialog
    "bd_window": {
        "fr": "ASB€L — Budget Prévisionnel de l'Exercice",
        "nl": "ASB€L — Begroting van het Boekjaar",
        "de": "ASB€L — Haushaltsplan des Geschäftsjahres",
        "en": "ASB€L — Fiscal Year Forecast Budget",
    },
    "bd_header": {
        "fr": "<b>Saisie du Budget Prévisionnel</b>",
        "nl": "<b>Invoer van de Begroting</b>",
        "de": "<b>Erfassung des Haushaltsplans</b>",
        "en": "<b>Forecast Budget Entry</b>",
    },
    "bd_hint": {
        "fr": "Indiquez le montant prévu pour chaque compte. Un montant à 0 signifie que le compte n'est pas budgété.",
        "nl": "Geef het geplande bedrag voor elke rekening op. Een bedrag van 0 betekent dat de rekening niet begroot is.",
        "de": "Geben Sie den geplanten Betrag für jedes Konto an. Ein Betrag von 0 bedeutet, dass das Konto nicht budgetiert ist.",
        "en": "Enter the planned amount for each account. An amount of 0 means that the account is not budgeted.",
    },
    "bd_col_label": {"fr": "Libellé", "nl": "Omschrijving", "de": "Bezeichnung", "en": "Label"},
    "bd_col_type": {"fr": "Type", "nl": "Type", "de": "Art", "en": "Type"},
    "bd_col_amount": {
        "fr": "Montant prévu (€)",
        "nl": "Gepland bedrag (€)",
        "de": "Geplanter Betrag (€)",
        "en": "Planned amount (€)",
    },
    "bd_totals": {
        "fr": "<b>Recettes prévues :</b> {income} | <b>Dépenses prévues :</b> {expense} | <b>Solde prévisionnel :</b> {balance}",
        "nl": "<b>Geplande ontvangsten:</b> {income} | <b>Geplande uitgaven:</b> {expense} | <b>Verwacht saldo:</b> {balance}",
        "de": "<b>Geplante Einnahmen:</b> {income} | <b>Geplante Ausgaben:</b> {expense} | <b>Voraussichtlicher Saldo:</b> {balance}",
        "en": "<b>Planned income:</b> {income} | <b>Planned expenses:</b> {expense} | <b>Forecast balance:</b> {balance}",
    },
    "bd_saved": {
        "fr": "<b>Budget prévisionnel enregistré avec succès !</b>",
        "nl": "<b>Begroting succesvol opgeslagen!</b>",
        "de": "<b>Haushaltsplan erfolgreich gespeichert!</b>",
        "en": "<b>Forecast budget saved successfully!</b>",
    },
    # Generic messages and dialogs (messages.py)
    "ms_dup_title": {
        "fr": "Doublons d'Importation Détectés",
        "nl": "Gedetecteerde Dubbele Imports",
        "de": "Erkannte Import-Duplikate",
        "en": "Import Duplicates Detected",
    },
    "ms_dup_all": {
        "fr": "<b>Doublons d'importation identifiés :</b><br><br>"
        "Les <b>{count} opération(s)</b> de ce fichier existent déjà à l'identique dans votre Livre-Journal.<br><br>"
        "Rien n'a été importé.",
        "nl": "<b>Dubbele imports vastgesteld:</b><br><br>"
        "De <b>{count} verrichting(en)</b> van dit bestand bestaan reeds identiek in uw Dagboek.<br><br>"
        "Er is niets geïmporteerd.",
        "de": "<b>Import-Duplikate erkannt:</b><br><br>"
        "Die <b>{count} Vorgang/Vorgänge</b> dieser Datei existieren bereits identisch in Ihrem Journal.<br><br>"
        "Es wurde nichts importiert.",
        "en": "<b>Import duplicates identified:</b><br><br>"
        "The <b>{count} transaction(s)</b> of this file already exist identically in your Journal.<br><br>"
        "Nothing was imported.",
    },
    "ms_dup_partial": {
        "fr": "<b>Des doublons ont été identifiés dans le fichier :</b><br><br>"
        "• <b>{new_count} nouvelle(s) opération(s)</b> inédite(s)<br>"
        "• <b>{duplicate_count} doublon(s)</b> déjà présent(s) dans le journal<br><br>"
        "Voulez-vous <b>ignorer les {duplicate_count} doublon(s)</b> et n'importer que les "
        "<b>{new_count} nouvelle(s) écriture(s)</b> ?",
        "nl": "<b>In het bestand zijn dubbels vastgesteld:</b><br><br>"
        "• <b>{new_count} nieuwe verrichting(en)</b> die nog niet bestaan<br>"
        "• <b>{duplicate_count} dubbel(s)</b> die al in het dagboek staan<br><br>"
        "Wilt u <b>de {duplicate_count} dubbel(s) negeren</b> en enkel de "
        "<b>{new_count} nieuwe inschrijving(en)</b> importeren?",
        "de": "<b>In der Datei wurden Duplikate erkannt:</b><br><br>"
        "• <b>{new_count} neue Vorgänge</b>, die noch nicht existieren<br>"
        "• <b>{duplicate_count} Duplikat(e)</b>, bereits im Journal vorhanden<br><br>"
        "Möchten Sie <b>die {duplicate_count} Duplikat(e) ignorieren</b> und nur die "
        "<b>{new_count} neuen Einträge</b> importieren?",
        "en": "<b>Duplicates were identified in the file:</b><br><br>"
        "• <b>{new_count} new transaction(s)</b> not yet recorded<br>"
        "• <b>{duplicate_count} duplicate(s)</b> already present in the journal<br><br>"
        "Do you want to <b>ignore the {duplicate_count} duplicate(s)</b> and import only the "
        "<b>{new_count} new entry/entries</b>?",
    },
    "ms_layout_model_1": {
        "fr": "Modèle 1 (2 coupons par page A4 Paysage)",
        "nl": "Model 1 (2 coupons per A4-pagina Liggend)",
        "de": "Modell 1 (2 Abschnitte pro A4-Seite Querformat)",
        "en": "Model 1 (2 coupons per A4 Landscape page)",
    },
    "ms_layout_model_2": {
        "fr": "Modèle 2 (1 coupon par page A4 Paysage)",
        "nl": "Model 2 (1 coupon per A4-pagina Liggend)",
        "de": "Modell 2 (1 Abschnitt pro A4-Seite Querformat)",
        "en": "Model 2 (1 coupon per A4 Landscape page)",
    },
    "ms_layout_model_3": {
        "fr": "Modèle 3 (1 bon par page A4, recto : votre fichier, verso : partie générée)",
        "nl": "Model 3 (1 bon per A4-pagina, voorzijde: uw bestand, achterzijde: gegenereerd deel)",
        "de": "Modell 3 (1 Schein pro A4-Seite, Vorderseite: Ihre Datei, Rückseite: erzeugter Teil)",
        "en": "Model 3 (1 form per A4 page, front: your file, back: generated part)",
    },
    "ms_layout_window": {
        "fr": "ASB€L — Schéma Explicatif : {title}",
        "nl": "ASB€L — Verklarend Schema: {title}",
        "de": "ASB€L — Erläuterndes Schema: {title}",
        "en": "ASB€L — Explanatory Diagram: {title}",
    },
    "ms_layout_header": {
        "fr": "<b>Schéma Explicatif de Disposition — {title}</b>",
        "nl": "<b>Verklarend Indelingsschema — {title}</b>",
        "de": "<b>Erläuterndes Anordnungsschema — {title}</b>",
        "en": "<b>Explanatory Layout Diagram — {title}</b>",
    },
    "ms_layout_desc": {
        "fr": "Ce schéma illustre l'organisation des zones (Descriptif et Bon de commande à découper) "
        "à prévoir lors de la création de votre fichier modèle PDF de fond.",
        "nl": "Dit schema toont de indeling van de zones (Beschrijving en uit te knippen bestelbon) "
        "waarmee u rekening moet houden bij het maken van uw PDF-achtergrondsjabloon.",
        "de": "Dieses Schema zeigt die Anordnung der Bereiche (Beschreibung und abzutrennender Bestellschein), "
        "die Sie bei der Erstellung Ihrer PDF-Hintergrundvorlage vorsehen müssen.",
        "en": "This diagram shows the layout of the areas (Description and order form to cut out) to plan for when creating your background PDF template.",
    },
    "ms_layout_load_failed": {
        "fr": "Impossible de charger le visuel du schéma.",
        "nl": "De afbeelding van het schema kan niet worden geladen.",
        "de": "Die Grafik des Schemas kann nicht geladen werden.",
        "en": "Unable to load the diagram image.",
    },
    "ms_layout_missing": {
        "fr": "L'image du schéma explicatif '{name}' est introuvable.",
        "nl": "De afbeelding van het verklarend schema '{name}' is niet gevonden.",
        "de": "Die Grafik des erläuternden Schemas '{name}' wurde nicht gefunden.",
        "en": "The explanatory diagram image '{name}' was not found.",
    },
    # Print manager
    "pm_not_found_title": {
        "fr": "Document Introuvable",
        "nl": "Document Niet Gevonden",
        "de": "Dokument Nicht Gefunden",
        "en": "Document Not Found",
    },
    "pm_not_found": {
        "fr": "Le fichier PDF <b>'{name}'</b> n'existe pas ou ne peut pas être lu.",
        "nl": "Het PDF-bestand <b>'{name}'</b> bestaat niet of kan niet worden gelezen.",
        "de": "Die PDF-Datei <b>'{name}'</b> existiert nicht oder kann nicht gelesen werden.",
        "en": "The PDF file <b>'{name}'</b> does not exist or cannot be read.",
    },
    "pm_opened": {
        "fr": "Document '{name}' ouvert dans la visionneuse PDF",
        "nl": "Document '{name}' geopend in de PDF-viewer",
        "de": "Dokument '{name}' im PDF-Betrachter geöffnet",
        "en": "Document '{name}' opened in the PDF viewer",
    },
    "pm_open_failed_title": {
        "fr": "Erreur d'Ouverture",
        "nl": "Openingsfout",
        "de": "Öffnungsfehler",
        "en": "Opening Error",
    },
    "pm_open_failed": {
        "fr": "Impossible d'ouvrir le document PDF :<br>{error}",
        "nl": "Het PDF-document kan niet worden geopend:<br>{error}",
        "de": "Das PDF-Dokument kann nicht geöffnet werden:<br>{error}",
        "en": "Unable to open the PDF document:<br>{error}",
    },
    "pm_print_default": {"fr": "Impression ASB€L", "nl": "Afdruk ASB€L", "de": "Druck ASB€L", "en": "ASB€L Printing"},
    "pm_print_heading": {"fr": "Impression", "nl": "Afdrukken", "de": "Drucken", "en": "Printing"},
    "pm_print_unavailable": {
        "fr": "Le module d'impression n'est pas disponible dans cet environnement.",
        "nl": "De afdrukmodule is niet beschikbaar in deze omgeving.",
        "de": "Das Druckmodul ist in dieser Umgebung nicht verfügbar.",
        "en": "The printing module is not available in this environment.",
    },
    "pm_print_sent": {
        "fr": "Impression envoyée à l'imprimante avec succès !",
        "nl": "Afdruk succesvol naar de printer gestuurd!",
        "de": "Druck erfolgreich an den Drucker gesendet!",
        "en": "Print job sent to the printer successfully!",
    },
    "pm_print_failed_title": {
        "fr": "Erreur d'Impression",
        "nl": "Afdrukfout",
        "de": "Druckfehler",
        "en": "Printing Error",
    },
    "pm_print_failed": {
        "fr": "L'impression a échoué :<br>{error}",
        "nl": "Het afdrukken is mislukt:<br>{error}",
        "de": "Der Druck ist fehlgeschlagen:<br>{error}",
        "en": "Printing failed:<br>{error}",
    },
    "pm_preview_default": {
        "fr": "Prévisualisation d'impression",
        "nl": "Afdrukvoorbeeld",
        "de": "Druckvorschau",
        "en": "Print preview",
    },
    "pm_preview_heading": {"fr": "Prévisualisation", "nl": "Voorbeeld", "de": "Vorschau", "en": "Preview"},
    "pm_preview_unavailable": {
        "fr": "La prévisualisation d'impression n'est pas disponible dans cet environnement.",
        "nl": "Het afdrukvoorbeeld is niet beschikbaar in deze omgeving.",
        "de": "Die Druckvorschau ist in dieser Umgebung nicht verfügbar.",
        "en": "The print preview is not available in this environment.",
    },
    "pm_preview_failed_title": {
        "fr": "Erreur de Prévisualisation",
        "nl": "Voorbeeldfout",
        "de": "Vorschaufehler",
        "en": "Preview Error",
    },
    "pm_preview_failed": {
        "fr": "Impossible d'afficher la prévisualisation :<br>{error}",
        "nl": "Het voorbeeld kan niet worden getoond:<br>{error}",
        "de": "Die Vorschau kann nicht angezeigt werden:<br>{error}",
        "en": "Unable to display the preview:<br>{error}",
    },
    "pm_report_failed_title": {
        "fr": "Erreur de Génération",
        "nl": "Generatiefout",
        "de": "Erstellungsfehler",
        "en": "Generation Error",
    },
    "pm_report_failed": {
        "fr": "Impossible de générer le rapport '{name}' :<br>{error}",
        "nl": "Het rapport '{name}' kan niet worden gegenereerd:<br>{error}",
        "de": "Der Bericht '{name}' kann nicht erstellt werden:<br>{error}",
        "en": "Unable to generate the report '{name}':<br>{error}",
    },
    # Export manager
    "ex_csv_title": {"fr": "Exportation CSV", "nl": "CSV-export", "de": "CSV-Export", "en": "CSV Export"},
    "ex_excel_title": {"fr": "Exportation Excel", "nl": "Excel-export", "de": "Excel-Export", "en": "Excel Export"},
    "ex_none": {
        "fr": "Aucune donnée à exporter.",
        "nl": "Geen gegevens om te exporteren.",
        "de": "Keine Daten zum Exportieren.",
        "en": "No data to export.",
    },
    "ex_csv_done": {
        "fr": "Exportation CSV réussie ({count} ligne(s)) : {name}",
        "nl": "CSV-export geslaagd ({count} rij(en)): {name}",
        "de": "CSV-Export erfolgreich ({count} Zeile(n)): {name}",
        "en": "CSV export successful ({count} row(s)): {name}",
    },
    "ex_failed_title": {
        "fr": "Erreur d'Exportation",
        "nl": "Exportfout",
        "de": "Exportfehler",
        "en": "Export Error",
    },
    "ex_csv_failed": {
        "fr": "Impossible d'enregistrer le fichier CSV :<br>{error}",
        "nl": "Het CSV-bestand kan niet worden opgeslagen:<br>{error}",
        "de": "Die CSV-Datei kann nicht gespeichert werden:<br>{error}",
        "en": "Unable to save the CSV file:<br>{error}",
    },
    "ex_excel_done": {
        "fr": "Classeur Excel généré avec succès : {name}",
        "nl": "Excel-werkmap succesvol aangemaakt: {name}",
        "de": "Excel-Arbeitsmappe erfolgreich erstellt: {name}",
        "en": "Excel workbook generated successfully: {name}",
    },
    "ex_clip_title": {"fr": "Presse-papier", "nl": "Klembord", "de": "Zwischenablage", "en": "Clipboard"},
    "ex_clip_none": {
        "fr": "Aucune donnée à copier.",
        "nl": "Geen gegevens om te kopiëren.",
        "de": "Keine Daten zum Kopieren.",
        "en": "No data to copy.",
    },
    "ex_clip_done": {
        "fr": "{count} ligne(s) copiée(s) dans le presse-papier !",
        "nl": "{count} rij(en) naar het klembord gekopieerd!",
        "de": "{count} Zeile(n) in die Zwischenablage kopiert!",
        "en": "{count} row(s) copied to the clipboard!",
    },
    # Table manager
    "tb_empty": {
        "fr": "Aucune donnée disponible.",
        "nl": "Geen gegevens beschikbaar.",
        "de": "Keine Daten verfügbar.",
        "en": "No data available.",
    },
    # Regulatory tools screen
    "rt_subtitle": {
        "fr": "<b>Calculateurs Réglementaires Belges :</b>",
        "nl": "<b>Belgische Wettelijke Calculators:</b>",
        "de": "<b>Belgische Gesetzliche Rechner:</b>",
        "en": "<b>Belgian Regulatory Calculators:</b>",
    },
    "rt_vat_tooltip": {
        "fr": "Vérifier le seuil de franchise de TVA des petites entreprises (art. 56bis)",
        "nl": "De btw-vrijstellingsdrempel voor kleine ondernemingen controleren (art. 56bis)",
        "de": "Die MwSt.-Befreiungsschwelle für Kleinunternehmen prüfen (Art. 56bis)",
        "en": "Check the VAT franchise threshold for small businesses (art. 56bis)",
    },
    "rt_heritage_tooltip": {
        "fr": "Simuler la taxe annuelle sur le patrimoine (IPM)",
        "nl": "De jaarlijkse taks op het vermogen (RPB) simuleren",
        "de": "Die jährliche Vermögenssteuer (IPM) simulieren",
        "en": "Simulate the annual patrimony tax (IPM)",
    },
    "rt_col_module": {
        "fr": "Module / Outil Réglementaire",
        "nl": "Module / Wettelijk Hulpmiddel",
        "de": "Modul / Rechtliches Werkzeug",
        "en": "Module / Regulatory Tool",
    },
    "rt_col_ceiling": {"fr": "Plafond Légal", "nl": "Wettelijk Plafond", "de": "Gesetzliche Obergrenze", "en": "Legal Ceiling"},
    "rt_col_description": {
        "fr": "Description / Base de calcul",
        "nl": "Beschrijving / Berekeningsbasis",
        "de": "Beschreibung / Berechnungsgrundlage",
        "en": "Description / Calculation Basis",
    },
    "rt_col_amount": {
        "fr": "Seuil / Montant (€)",
        "nl": "Drempel / Bedrag (€)",
        "de": "Schwelle / Betrag (€)",
        "en": "Threshold / Amount (€)",
    },
    "rt_col_status": {
        "fr": "Conformité Légale",
        "nl": "Wettelijke Conformiteit",
        "de": "Gesetzliche Konformität",
        "en": "Legal Compliance",
    },
    "rt_tool_vat": {
        "fr": "Régime Franchise TVA (Art. 56bis)",
        "nl": "Btw-Vrijstellingsregeling (Art. 56bis)",
        "de": "MwSt.-Befreiungsregelung (Art. 56bis)",
        "en": "VAT Franchise Scheme (Art. 56bis)",
    },
    "rt_tool_heritage": {
        "fr": "Taxe sur le Patrimoine (IPM)",
        "nl": "Taks op het Vermogen (RPB)",
        "de": "Vermögenssteuer (IPM)",
        "en": "Patrimony Tax (IPM)",
    },
    "rt_desc_vat": {
        "fr": "Chiffre d'affaires annuel soumis (recettes de l'exercice)",
        "nl": "Jaaromzet (ontvangsten van het boekjaar)",
        "de": "Jahresumsatz (Einnahmen des Geschäftsjahres)",
        "en": "Annual turnover (income of the fiscal year)",
    },
    "rt_desc_heritage": {
        "fr": "Avoir net global (soldes initiaux + résultat de l'exercice)",
        "nl": "Globaal nettovermogen (beginsaldi + resultaat van het boekjaar)",
        "de": "Gesamtes Nettovermögen (Anfangssalden + Ergebnis des Geschäftsjahres)",
        "en": "Overall net assets (opening balances + result of the fiscal year)",
    },
    "rt_per_year": {"fr": "{amount} / an", "nl": "{amount} / jaar", "de": "{amount} / Jahr", "en": "{amount} / year"},
    "rt_tool_assets": {
        "fr": "Amortissements et Immobilisations",
        "nl": "Afschrijvingen en Vaste Activa",
        "de": "Abschreibungen und Anlagevermögen",
        "en": "Depreciation and Fixed Assets",
    },
    "rt_desc_assets": {
        "fr": "Valeur résiduelle des biens amortissables au 31/12",
        "nl": "Restwaarde van de afschrijfbare goederen op 31/12",
        "de": "Restwert der abschreibbaren Güter zum 31.12.",
        "en": "Residual value of the depreciable assets on 31/12",
    },
    "rt_status_assets": {
        "fr": "{count} bien(s) — dotation de l'exercice : {depreciation}",
        "nl": "{count} goed(eren) — afschrijving van het boekjaar: {depreciation}",
        "de": "{count} Gut/Güter — Abschreibung des Geschäftsjahres: {depreciation}",
        "en": "{count} asset(s) — depreciation of the year: {depreciation}",
    },
    "rt_assets_button": {"fr": "Immobilisations", "nl": "Vaste activa", "de": "Anlagevermögen", "en": "Fixed assets"},
    "rt_assets_tooltip": {
        "fr": "Tenir le registre des biens amortissables et suivre leur valeur résiduelle",
        "nl": "Het register van de afschrijfbare goederen bijhouden en hun restwaarde opvolgen",
        "de": "Das Register der abschreibbaren Güter führen und ihren Restwert verfolgen",
        "en": "Keep the register of the depreciable assets and follow their residual value",
    },
    "rt_assets_window": {
        "fr": "Registre des Immobilisations",
        "nl": "Register van de Vaste Activa",
        "de": "Anlagenregister",
        "en": "Fixed Assets Register",
    },
    "rt_assets_header": {
        "fr": "Registre des immobilisations — Exercice {year}",
        "nl": "Register van de vaste activa — Boekjaar {year}",
        "de": "Anlagenregister — Geschäftsjahr {year}",
        "en": "Fixed assets register — Fiscal year {year}",
    },
    "rt_assets_hint": {
        "fr": "Chaque bien est amorti de façon linéaire, au prorata des mois (le mois d'acquisition compte en entier). "
        "La valeur résiduelle au 31/12 alimente l'Annexe 7 ; l'achat du bien doit aussi être encodé comme dépense dans le journal.",
        "nl": "Elk goed wordt lineair afgeschreven, pro rata per maand (de aankoopmaand telt volledig mee). "
        "De restwaarde op 31/12 voedt Bijlage 7; de aankoop van het goed moet ook als uitgave in het dagboek worden ingevoerd.",
        "de": "Jedes Gut wird linear und monatsanteilig abgeschrieben (der Anschaffungsmonat zählt voll). "
        "Der Restwert zum 31.12. fließt in Anlage 7 ein; der Kauf des Guts muss auch als Ausgabe im Journal erfasst werden.",
        "en": "Each asset is depreciated straight-line, prorated by month (the acquisition month counts in full). "
        "The residual value on 31/12 feeds Annex 7; the purchase of the asset must also be entered as an expense in the journal.",
    },
    "rt_assets_col_name": {"fr": "Bien", "nl": "Goed", "de": "Gut", "en": "Asset"},
    "rt_assets_col_date": {"fr": "Acquisition", "nl": "Aankoop", "de": "Anschaffung", "en": "Acquisition"},
    "rt_assets_col_value": {
        "fr": "Valeur d'acquisition (€)",
        "nl": "Aanschaffingswaarde (€)",
        "de": "Anschaffungswert (€)",
        "en": "Acquisition value (€)",
    },
    "rt_assets_col_years": {"fr": "Durée (ans)", "nl": "Duur (jaar)", "de": "Dauer (Jahre)", "en": "Period (years)"},
    "rt_assets_col_depreciation": {
        "fr": "Dotation de l'exercice (€)",
        "nl": "Afschrijving boekjaar (€)",
        "de": "Abschreibung Geschäftsjahr (€)",
        "en": "Depreciation of the year (€)",
    },
    "rt_assets_col_residual": {
        "fr": "Valeur résiduelle au 31/12 (€)",
        "nl": "Restwaarde op 31/12 (€)",
        "de": "Restwert zum 31.12. (€)",
        "en": "Residual value on 31/12 (€)",
    },
    "rt_assets_empty": {
        "fr": "Aucun bien enregistré. Utilisez « Ajouter » pour encoder un bien amortissable.",
        "nl": "Geen goed geregistreerd. Gebruik «Toevoegen» om een afschrijfbaar goed in te voeren.",
        "de": "Kein Gut erfasst. Verwenden Sie „Hinzufügen“, um ein abschreibbares Gut zu erfassen.",
        "en": 'No asset recorded. Use "Add" to enter a depreciable asset.',
    },
    "rt_assets_totals": {
        "fr": "<b>Au 01/01 :</b> {opening} | <b>Acquisitions :</b> {acquisitions} | "
        "<b>Dotation de l'exercice :</b> {depreciation} | <b>Valeur résiduelle au 31/12 :</b> {closing}",
        "nl": "<b>Op 01/01:</b> {opening} | <b>Aankopen:</b> {acquisitions} | "
        "<b>Afschrijving boekjaar:</b> {depreciation} | <b>Restwaarde op 31/12:</b> {closing}",
        "de": "<b>Am 01/01:</b> {opening} | <b>Anschaffungen:</b> {acquisitions} | "
        "<b>Abschreibung Geschäftsjahr:</b> {depreciation} | <b>Restwert zum 31/12:</b> {closing}",
        "en": "<b>On 01/01:</b> {opening} | <b>Acquisitions:</b> {acquisitions} | "
        "<b>Depreciation of the year:</b> {depreciation} | <b>Residual value on 31/12:</b> {closing}",
    },
    "rt_assets_action": {
        "fr": "modification du registre des immobilisations",
        "nl": "wijziging van het register van de vaste activa",
        "de": "Änderung des Anlagenregisters",
        "en": "editing the fixed assets register",
    },
    "rt_assets_save_failed": {
        "fr": "Impossible d'enregistrer le registre des immobilisations.",
        "nl": "Het register van de vaste activa kon niet worden opgeslagen.",
        "de": "Das Anlagenregister konnte nicht gespeichert werden.",
        "en": "Unable to save the fixed assets register.",
    },
    "rt_assets_select": {
        "fr": "Veuillez cliquer sur un bien dans le tableau pour le sélectionner.",
        "nl": "Klik op een goed in de tabel om het te selecteren.",
        "de": "Klicken Sie auf ein Gut in der Tabelle, um es auszuwählen.",
        "en": "Click an asset in the table to select it.",
    },
    "rt_assets_delete_title": {
        "fr": "Suppression d'un bien",
        "nl": "Verwijdering van een goed",
        "de": "Löschen eines Guts",
        "en": "Deletion of an asset",
    },
    "rt_assets_delete_confirm": {
        "fr": "Voulez-vous supprimer le bien '{name}' du registre ?",
        "nl": "Wilt u het goed '{name}' uit het register verwijderen?",
        "de": "Möchten Sie das Gut '{name}' aus dem Register löschen?",
        "en": "Do you want to delete the asset '{name}' from the register?",
    },
    "rt_asset_form_window": {
        "fr": "Fiche d'un Bien Amortissable",
        "nl": "Fiche van een Afschrijfbaar Goed",
        "de": "Karte eines Abschreibbaren Guts",
        "en": "Depreciable Asset Record",
    },
    "rt_asset_form_header": {
        "fr": "Bien amortissable",
        "nl": "Afschrijfbaar goed",
        "de": "Abschreibbares Gut",
        "en": "Depreciable asset",
    },
    "rt_asset_field_name": {"fr": "Désignation :", "nl": "Benaming:", "de": "Bezeichnung:", "en": "Name:"},
    "rt_asset_field_date": {
        "fr": "Date d'acquisition :",
        "nl": "Datum van aankoop:",
        "de": "Anschaffungsdatum:",
        "en": "Acquisition date:",
    },
    "rt_asset_name_required": {
        "fr": "La désignation du bien est obligatoire.",
        "nl": "De benaming van het goed is verplicht.",
        "de": "Die Bezeichnung des Guts ist erforderlich.",
        "en": "The name of the asset is required.",
    },
    "rt_asset_date_invalid": {
        "fr": "Saisissez la date d'acquisition au format AAAA-MM-JJ.",
        "nl": "Voer de datum van aankoop in als JJJJ-MM-DD.",
        "de": "Geben Sie das Anschaffungsdatum im Format JJJJ-MM-TT ein.",
        "en": "Enter the acquisition date in the YYYY-MM-DD format.",
    },
    "rt_exempt_ceiling": {
        "fr": "{amount} exonéré",
        "nl": "{amount} vrijgesteld",
        "de": "{amount} befreit",
        "en": "{amount} exempt",
    },
    "rt_status_exempt": {
        "fr": "Exonéré (Avoir inférieur à {threshold})",
        "nl": "Vrijgesteld (Vermogen lager dan {threshold})",
        "de": "Befreit (Vermögen unter {threshold})",
        "en": "Exempt (Assets below {threshold})",
    },
    "rt_status_tax_due": {
        "fr": "Taxe due : {amount}",
        "nl": "Verschuldigde taks: {amount}",
        "de": "Geschuldete Steuer: {amount}",
        "en": "Tax due: {amount}",
    },
    "rt_vat_exceeded": {
        "fr": "Seuil dépassé : régime normal de TVA obligatoire",
        "nl": "Drempel overschreden: normale btw-regeling verplicht",
        "de": "Schwelle überschritten: Normalregelung der MwSt. Pflicht",
        "en": "Threshold exceeded: normal VAT scheme mandatory",
    },
    "rt_vat_ok": {
        "fr": "Sous le seuil : franchise de TVA applicable",
        "nl": "Onder de drempel: btw-vrijstelling van toepassing",
        "de": "Unter der Schwelle: MwSt.-Befreiung anwendbar",
        "en": "Below the threshold: VAT franchise applicable",
    },
    "rt_empty_table": {
        "fr": "Aucun exercice ouvert. Ouvrez un exercice .asbel pour afficher les calculs.",
        "nl": "Geen boekjaar geopend. Open een .asbel-boekjaar om de berekeningen te tonen.",
        "de": "Kein Geschäftsjahr geöffnet. Öffnen Sie ein .asbel-Geschäftsjahr, um die Berechnungen anzuzeigen.",
        "en": "No fiscal year open. Open an .asbel fiscal year to display the calculations.",
    },
    "rt_vat_window": {
        "fr": "Calculateur Régime Franchise TVA (Art. 56bis)",
        "nl": "Calculator Btw-Vrijstellingsregeling (Art. 56bis)",
        "de": "Rechner MwSt.-Befreiungsregelung (Art. 56bis)",
        "en": "VAT Franchise Scheme Calculator (Art. 56bis)",
    },
    "rt_vat_header": {
        "fr": "Seuil de Franchise TVA Petite Entreprise",
        "nl": "Btw-Vrijstellingsdrempel Kleine Onderneming",
        "de": "MwSt.-Befreiungsschwelle Kleinunternehmen",
        "en": "VAT Franchise Threshold for Small Businesses",
    },
    "rt_vat_turnover": {
        "fr": "Chiffre d'affaires annuel soumis :",
        "nl": "Onderworpen jaaromzet:",
        "de": "Steuerpflichtiger Jahresumsatz:",
        "en": "Annual taxable turnover:",
    },
    "rt_result_title": {
        "fr": "Résultat de la vérification :",
        "nl": "Resultaat van de controle:",
        "de": "Ergebnis der Prüfung:",
        "en": "Result of the check:",
    },
    "rt_legal_ceiling": {
        "fr": "Plafond légal :",
        "nl": "Wettelijk plafond:",
        "de": "Gesetzliche Obergrenze:",
        "en": "Legal ceiling:",
    },
    "rt_status_label": {"fr": "Statut :", "nl": "Status:", "de": "Status:", "en": "Status:"},
    "rt_heritage_window": {
        "fr": "Calculateur Taxe sur le Patrimoine (IPM)",
        "nl": "Calculator Taks op het Vermogen (RPB)",
        "de": "Rechner Vermögenssteuer (IPM)",
        "en": "Patrimony Tax Calculator (IPM)",
    },
    "rt_heritage_header": {
        "fr": "Simulation de la Taxe sur le Patrimoine (IPM)",
        "nl": "Simulatie van de Taks op het Vermogen (RPB)",
        "de": "Simulation der Vermögenssteuer (IPM)",
        "en": "Patrimony Tax Simulation (IPM)",
    },
    "rt_heritage_assets": {
        "fr": "Avoir net global au 31/12 :",
        "nl": "Globaal nettovermogen op 31/12:",
        "de": "Gesamtes Nettovermögen zum 31.12.:",
        "en": "Overall net assets on 31/12:",
    },
    "rt_heritage_status": {"fr": "Statut IPM :", "nl": "RPB-status:", "de": "IPM-Status:", "en": "IPM status:"},
    "rt_heritage_exempt": {
        "fr": "Exonéré de Taxe sur le Patrimoine (Avoir inférieur à {threshold})",
        "nl": "Vrijgesteld van de Taks op het Vermogen (Vermogen lager dan {threshold})",
        "de": "Von der Vermögenssteuer befreit (Vermögen unter {threshold})",
        "en": "Exempt from the Patrimony Tax (Assets below {threshold})",
    },
    "rt_tax_due_label": {
        "fr": "Taxe due =",
        "nl": "Verschuldigde taks =",
        "de": "Geschuldete Steuer =",
        "en": "Tax due =",
    },
    "rt_tax_rate": {
        "fr": "(taux par tranches de 0,15 %, 0,30 % et 0,45 % au-delà de {threshold})",
        "nl": "(tarief per schijf van 0,15 %, 0,30 % en 0,45 % boven {threshold})",
        "de": "(gestaffelte Sätze von 0,15 %, 0,30 % und 0,45 % über {threshold})",
        "en": "(bracket rates of 0.15 %, 0.30 % and 0.45 % above {threshold})",
    },
    "rt_dep_value": {
        "fr": "Valeur d'acquisition (€) :",
        "nl": "Aanschaffingswaarde (€):",
        "de": "Anschaffungswert (€):",
        "en": "Acquisition value (€):",
    },
    "rt_dep_duration": {
        "fr": "Durée d'amortissement :",
        "nl": "Afschrijvingsduur:",
        "de": "Abschreibungsdauer:",
        "en": "Depreciation period:",
    },
    "rt_years_suffix": {"fr": " ans", "nl": " jaar", "de": " Jahre", "en": " years"},
    "rt_help_vat": {"fr": "Guide TVA", "nl": "Btw-gids", "de": "MwSt.-Leitfaden", "en": "VAT guide"},
    "rt_help_vat_tooltip": {
        "fr": "Consulter le guide du régime de franchise TVA",
        "nl": "De gids van de btw-vrijstellingsregeling raadplegen",
        "de": "Den Leitfaden zur MwSt.-Befreiungsregelung aufrufen",
        "en": "Open the guide to the VAT franchise scheme",
    },
    "rt_help_ipm": {"fr": "Guide IPM", "nl": "RPB-gids", "de": "IPM-Leitfaden", "en": "IPM guide"},
    "rt_help_ipm_tooltip": {
        "fr": "Consulter le guide de la taxe sur le patrimoine",
        "nl": "De gids van de taks op het vermogen raadplegen",
        "de": "Den Leitfaden zur Vermögenssteuer aufrufen",
        "en": "Open the guide to the patrimony tax",
    },
    # Reports screen
    "reports_subtitle": {
        "fr": "<b>Édition des Documents Légalement Requis :</b>",
        "nl": "<b>Opmaak van de Wettelijk Vereiste Documenten:</b>",
        "de": "<b>Erstellung der Gesetzlich Vorgeschriebenen Dokumente:</b>",
        "en": "<b>Legally Required Documents:</b>",
    },
    "budget_enter": {
        "fr": "Saisir le budget",
        "nl": "Begroting invoeren",
        "de": "Haushalt erfassen",
        "en": "Enter budget",
    },
    "budget_enter_tooltip": {
        "fr": "Saisir le budget prévisionnel de l'exercice",
        "nl": "De begroting van het boekjaar invoeren",
        "de": "Den Haushaltsplan des Geschäftsjahres erfassen",
        "en": "Enter the forecast budget of the fiscal year",
    },
    "budget_pdf": {
        "fr": "Budget PDF",
        "nl": "Begroting PDF",
        "de": "Haushalt PDF",
        "en": "Budget PDF",
    },
    "budget_forecast_title": {"fr": "Budget Prévisionnel", "nl": "Begroting", "de": "Haushaltsplan", "en": "Forecast Budget"},
    "budget_missing": {
        "fr": "Aucun budget prévisionnel n'est saisi pour cet exercice. Utilisez « {button} ».",
        "nl": "Voor dit boekjaar is geen begroting ingevoerd. Gebruik «{button}».",
        "de": "Für dieses Geschäftsjahr wurde kein Haushaltsplan erfasst. Verwenden Sie „{button}“.",
        "en": 'No forecast budget has been entered for this fiscal year. Use "{button}".',
    },
    "report_col_title": {
        "fr": "Titre du Rapport / Document",
        "nl": "Titel van het Rapport / Document",
        "de": "Titel des Berichts / Dokuments",
        "en": "Report / Document Title",
    },
    "report_col_date": {"fr": "Date Génération", "nl": "Aanmaakdatum", "de": "Erstellungsdatum", "en": "Generation Date"},
    "report_col_description": {
        "fr": "Description / Format",
        "nl": "Beschrijving / Formaat",
        "de": "Beschreibung / Format",
        "en": "Description / Format",
    },
    "report_col_amount": {"fr": "Montant Clé (€)", "nl": "Sleutelbedrag (€)", "de": "Schlüsselbetrag (€)", "en": "Key Amount (€)"},
    "report_col_status": {"fr": "Statut Impression", "nl": "Afdrukstatus", "de": "Druckstatus", "en": "Print Status"},
    "report_status_current": {"fr": "À jour", "nl": "Actueel", "de": "Aktuell", "en": "Up to date"},
    "report_status_outdated": {"fr": "À régénérer", "nl": "Opnieuw genereren", "de": "Neu erstellen", "en": "To regenerate"},
    "reports_empty": {
        "fr": "Aucun rapport généré pour cet exercice.",
        "nl": "Voor dit boekjaar is geen rapport gegenereerd.",
        "de": "Für dieses Geschäftsjahr wurde kein Bericht erstellt.",
        "en": "No report has been generated for this fiscal year.",
    },
    "report_title_annex_8": {
        "fr": "Annexe 8 — Recettes et Dépenses PDF",
        "nl": "Bijlage 8 — Ontvangsten en Uitgaven PDF",
        "de": "Anlage 8 — Einnahmen und Ausgaben PDF",
        "en": "Annex 8 — Income and Expenses PDF",
    },
    "report_title_annex_7": {
        "fr": "Annexe 7 — État du Patrimoine PDF",
        "nl": "Bijlage 7 — Staat van het Vermogen PDF",
        "de": "Anlage 7 — Vermögensaufstellung PDF",
        "en": "Annex 7 — Statement of Assets PDF",
    },
    "report_title_journal": {"fr": "Livre-Journal Annuel PDF", "nl": "Jaarlijks Dagboek PDF", "de": "Jahresjournal PDF", "en": "Annual Journal PDF"},
    "report_title_budget": {"fr": "Budget Prévisionnel PDF", "nl": "Begroting PDF", "de": "Haushaltsplan PDF", "en": "Forecast Budget PDF"},
    "report_desc_annex_8": {
        "fr": "Compte de résultats légal A4 Portrait (PCMN)",
        "nl": "Wettelijke resultatenrekening A4 Staand (PCMN)",
        "de": "Gesetzliche Erfolgsrechnung A4 Hochformat (PCMN)",
        "en": "Legal income statement A4 Portrait (PCMN)",
    },
    "report_desc_annex_7": {
        "fr": "Bilan synthétique simplifié A4 Portrait",
        "nl": "Vereenvoudigde synthetische balans A4 Staand",
        "de": "Vereinfachte Kurzbilanz A4 Hochformat",
        "en": "Simplified summary balance sheet A4 Portrait",
    },
    "report_desc_journal": {
        "fr": "Chronologie complète A4 Paysage",
        "nl": "Volledige chronologie A4 Liggend",
        "de": "Vollständige Chronologie A4 Querformat",
        "en": "Full chronology A4 Landscape",
    },
    "report_desc_budget": {
        "fr": "Recettes et dépenses prévues par compte A4 Portrait",
        "nl": "Geplande ontvangsten en uitgaven per rekening A4 Staand",
        "de": "Geplante Einnahmen und Ausgaben je Konto A4 Hochformat",
        "en": "Planned income and expenses per account A4 Portrait",
    },
    "report_action_journal": {
        "fr": "Génération du Livre-Journal PDF",
        "nl": "Dagboek PDF genereren",
        "de": "Journal-PDF erstellen",
        "en": "Generating the Journal PDF",
    },
    "report_action_annex_8": {
        "fr": "Génération Annexe 8 PDF",
        "nl": "Bijlage 8 PDF genereren",
        "de": "Anlage 8 PDF erstellen",
        "en": "Generating Annex 8 PDF",
    },
    "report_action_annex_7": {
        "fr": "Génération Annexe 7 PDF",
        "nl": "Bijlage 7 PDF genereren",
        "de": "Anlage 7 PDF erstellen",
        "en": "Generating Annex 7 PDF",
    },
    "report_action_budget": {
        "fr": "Génération du Budget Prévisionnel",
        "nl": "Begroting genereren",
        "de": "Haushaltsplan erstellen",
        "en": "Generating the Forecast Budget",
    },
    "report_dialog_journal": {
        "fr": "Sélectionner l'emplacement de sauvegarde du Livre-Journal PDF",
        "nl": "Kies waar het Dagboek PDF wordt opgeslagen",
        "de": "Speicherort für das Journal-PDF wählen",
        "en": "Choose where to save the Journal PDF",
    },
    "report_dialog_annex_8": {
        "fr": "Sélectionner l'emplacement de sauvegarde de l'Annexe 8 PDF",
        "nl": "Kies waar Bijlage 8 PDF wordt opgeslagen",
        "de": "Speicherort für Anlage 8 PDF wählen",
        "en": "Choose where to save the Annex 8 PDF",
    },
    "report_dialog_annex_7": {
        "fr": "Sélectionner l'emplacement de sauvegarde de l'Annexe 7 PDF",
        "nl": "Kies waar Bijlage 7 PDF wordt opgeslagen",
        "de": "Speicherort für Anlage 7 PDF wählen",
        "en": "Choose where to save the Annex 7 PDF",
    },
    "report_dialog_budget": {
        "fr": "Sélectionner l'emplacement de sauvegarde du Budget Prévisionnel PDF",
        "nl": "Kies waar de Begroting PDF wordt opgeslagen",
        "de": "Speicherort für den Haushaltsplan-PDF wählen",
        "en": "Choose where to save the Forecast Budget PDF",
    },
    "report_name_journal": {"fr": "Livre-Journal PDF", "nl": "Dagboek PDF", "de": "Journal PDF", "en": "Journal PDF"},
    "report_name_annex_8": {"fr": "Annexe 8 PDF", "nl": "Bijlage 8 PDF", "de": "Anlage 8 PDF", "en": "Annex 8 PDF"},
    "report_name_annex_7": {"fr": "Annexe 7 PDF", "nl": "Bijlage 7 PDF", "de": "Anlage 7 PDF", "en": "Annex 7 PDF"},
    "report_name_budget": {"fr": "Budget PDF", "nl": "Begroting PDF", "de": "Haushaltsplan PDF", "en": "Budget PDF"},
    "report_done_journal": {
        "fr": "Livre-Journal PDF sauvegardé avec succès !",
        "nl": "Dagboek PDF succesvol opgeslagen!",
        "de": "Journal-PDF erfolgreich gespeichert!",
        "en": "Journal PDF saved successfully!",
    },
    "report_done_annex_8": {
        "fr": "Rapport Annexe 8 PDF sauvegardé avec succès !",
        "nl": "Rapport Bijlage 8 PDF succesvol opgeslagen!",
        "de": "Bericht Anlage 8 PDF erfolgreich gespeichert!",
        "en": "Annex 8 PDF report saved successfully!",
    },
    "report_done_annex_7": {
        "fr": "Rapport Annexe 7 PDF sauvegardé avec succès !",
        "nl": "Rapport Bijlage 7 PDF succesvol opgeslagen!",
        "de": "Bericht Anlage 7 PDF erfolgreich gespeichert!",
        "en": "Annex 7 PDF report saved successfully!",
    },
    "report_done_budget": {
        "fr": "Budget Prévisionnel PDF sauvegardé avec succès !",
        "nl": "Begroting PDF succesvol opgeslagen!",
        "de": "Haushaltsplan-PDF erfolgreich gespeichert!",
        "en": "Forecast Budget PDF saved successfully!",
    },
    "report_failed": {
        "fr": "Impossible de générer le PDF : {error}",
        "nl": "Het PDF-bestand kon niet worden gegenereerd: {error}",
        "de": "Das PDF konnte nicht erstellt werden: {error}",
        "en": "Unable to generate the PDF: {error}",
    },
    "pdf_files_filter": {"fr": "Fichiers PDF (*.pdf)", "nl": "PDF-bestanden (*.pdf)", "de": "PDF-Dateien (*.pdf)", "en": "PDF files (*.pdf)"},
    "location": {"fr": "Emplacement :", "nl": "Locatie:", "de": "Speicherort:", "en": "Location:"},
    "error": {"fr": "Erreur", "nl": "Fout", "de": "Fehler", "en": "Error"},
    # Help center (HelpManager) — interface labels
    "help_dialog_title": {
        "fr": "Guide Réglementaire et Aide Contextuelle ASB€L",
        "nl": "Regelgevingsgids en Contextuele Hulp ASB€L",
        "de": "Rechtsleitfaden und Kontexthilfe ASB€L",
        "en": "ASB€L Regulatory Guide and Contextual Help",
    },
    "help_center_header": {
        "fr": "Centre d'Aide et Guides Réglementaires des ASBL",
        "nl": "Helpcentrum en Regelgevingsgidsen voor VZW's",
        "de": "Hilfezentrum und Rechtsleitfäden für WBO",
        "en": "Help Center and Regulatory Guides for NPOs",
    },
    "help_view_shortcuts": {
        "fr": "Tous les raccourcis",
        "nl": "Alle sneltoetsen",
        "de": "Alle Tastenkürzel",
        "en": "All shortcuts",
    },
    "help_button_default": {"fr": "Aide ?", "nl": "Hulp ?", "de": "Hilfe ?", "en": "Help ?"},
    "help_user_manual": {"fr": "Manuel utilisateur", "nl": "Handleiding", "de": "Benutzerhandbuch", "en": "User manual"},
    "help_user_manual_tooltip": {
        "fr": "Ouvrir le manuel utilisateur complet dans votre navigateur",
        "nl": "De volledige handleiding openen in uw browser",
        "de": "Das vollständige Benutzerhandbuch in Ihrem Browser öffnen",
        "en": "Open the complete user manual in your web browser",
    },
    "help_manual_missing": {
        "fr": "Le fichier du manuel utilisateur est introuvable. Réinstallez ASB€L.",
        "nl": "Het bestand van de handleiding is niet gevonden. Installeer ASB€L opnieuw.",
        "de": "Die Datei des Benutzerhandbuchs wurde nicht gefunden. Installieren Sie ASB€L erneut.",
        "en": "The user manual file was not found. Reinstall ASB€L.",
    },
    "help_manual_open_failed": {
        "fr": "Impossible d'ouvrir le manuel utilisateur avec l'application par défaut du système.",
        "nl": "De handleiding kon niet worden geopend met de standaardtoepassing van het systeem.",
        "de": "Das Benutzerhandbuch konnte nicht mit der Standardanwendung des Systems geöffnet werden.",
        "en": "Unable to open the user manual with the default application of the system.",
    },
    "help_button_tooltip": {
        "fr": "Consulter l'aide contextuelle",
        "nl": "Contextuele hulp raadplegen",
        "de": "Kontexthilfe aufrufen",
        "en": "Open contextual help",
    },
    # Help center — General guide
    "help_title_guide_general": {
        "fr": "Guide Général de Gestion des Nano-ASBL",
        "nl": "Algemene Beheergids voor Nano-VZW's",
        "de": "Allgemeiner Verwaltungsleitfaden für Nano-WBO",
        "en": "General Management Guide for Nano-NPOs",
    },
    "help_content_guide_general": {
        "fr": """
<h3><b>Présentation Générale d'ASB€L</b></h3>
<p><b>ASB€L</b> est une application complète et 100% hors-ligne conçue spécifiquement pour simplifier la comptabilité en partie simple et les obligations administratives des petites associations belges (Nano-ASBL / CSA).</p>
<hr>
<h4><b>Principes Clés de la Comptabilité Simplifiée Belge :</b></h4>
<ul>
  <li><b>Livre-Journal Chronologique :</b> Enregistre toutes les opérations financières (recettes et dépenses) par ordre de date.</li>
  <li><b>Pièces Justificatives Obligatoires :</b> Chaque recette ou dépense doit correspondre à une facture, un reçu, une souche bancaire ou une fiche justificative.</li>
  <li><b>Annexes Légales Annuelles (AR CSA) :</b>
    <ul>
      <li><b>Annexe 8 :</b> Compte de résultats (synthèse des recettes et dépenses de l'exercice).</li>
      <li><b>Annexe 7 :</b> État du patrimoine (situation des avoirs banques, caisses, créances et dettes).</li>
    </ul>
  </li>
</ul>
<p><i><b>Astuce :</b> toutes vos données sont stockées localement dans des conteneurs sécurisés <b>.asbel</b>. Aucune donnée ne quitte votre ordinateur.</i></p>
""",
        "nl": """
<h3><b>Algemene Voorstelling van ASB€L</b></h3>
<p><b>ASB€L</b> is een volledige applicatie die 100% offline werkt en speciaal ontworpen is om de enkelvoudige boekhouding en de administratieve verplichtingen van kleine Belgische verenigingen (Nano-VZW / WVV) te vereenvoudigen.</p>
<hr>
<h4><b>Kernprincipes van de Vereenvoudigde Belgische Boekhouding:</b></h4>
<ul>
  <li><b>Chronologisch Dagboek:</b> Registreert alle financiële verrichtingen (ontvangsten en uitgaven) in volgorde van datum.</li>
  <li><b>Verplichte Bewijsstukken:</b> Elke ontvangst of uitgave moet overeenstemmen met een factuur, een ontvangstbewijs, een bankstrook of een bewijsstuk.</li>
  <li><b>Jaarlijkse Wettelijke Bijlagen (KB WVV):</b>
    <ul>
      <li><b>Bijlage 8:</b> Resultatenrekening (overzicht van de ontvangsten en uitgaven van het boekjaar).</li>
      <li><b>Bijlage 7:</b> Staat van het vermogen (toestand van bank, kas, schuldvorderingen en schulden).</li>
    </ul>
  </li>
</ul>
<p><i><b>Tip:</b> al uw gegevens worden lokaal opgeslagen in beveiligde <b>.asbel</b>-containers. Geen enkel gegeven verlaat uw computer.</i></p>
""",
        "de": """
<h3><b>Allgemeine Vorstellung von ASB€L</b></h3>
<p><b>ASB€L</b> ist eine vollständige, zu 100% offline arbeitende Anwendung, die speziell entwickelt wurde, um die einfache Buchführung und die Verwaltungspflichten kleiner belgischer Vereinigungen (Nano-WBO / GVG) zu vereinfachen.</p>
<hr>
<h4><b>Grundprinzipien der Vereinfachten Belgischen Buchführung:</b></h4>
<ul>
  <li><b>Chronologisches Journal:</b> Erfasst alle finanziellen Vorgänge (Einnahmen und Ausgaben) in der Reihenfolge des Datums.</li>
  <li><b>Pflichtbelege:</b> Jede Einnahme oder Ausgabe muss einer Rechnung, einer Quittung, einem Bankbeleg oder einem Begleitdokument entsprechen.</li>
  <li><b>Jährliche Gesetzliche Anlagen (KE GVG):</b>
    <ul>
      <li><b>Anlage 8:</b> Erfolgsrechnung (Übersicht der Einnahmen und Ausgaben des Geschäftsjahres).</li>
      <li><b>Anlage 7:</b> Vermögensaufstellung (Stand von Bank, Kasse, Forderungen und Verbindlichkeiten).</li>
    </ul>
  </li>
</ul>
<p><i><b>Tipp:</b> Alle Ihre Daten werden lokal in gesicherten <b>.asbel</b>-Containern gespeichert. Keine Daten verlassen Ihren Computer.</i></p>
""",
        "en": """
<h3><b>General Overview of ASB€L</b></h3>
<p><b>ASB€L</b> is a complete, 100% offline application designed specifically to simplify single-entry bookkeeping and the administrative duties of small Belgian associations (Nano-NPO / CSA).</p>
<hr>
<h4><b>Key Principles of Belgian Simplified Accounting:</b></h4>
<ul>
  <li><b>Chronological Journal:</b> Records all financial transactions (income and expenses) in date order.</li>
  <li><b>Mandatory Supporting Documents:</b> Every income or expense must match an invoice, a receipt, a bank slip or a supporting voucher.</li>
  <li><b>Annual Legal Annexes (Royal Decree CSA):</b>
    <ul>
      <li><b>Annex 8:</b> Income statement (summary of the income and expenses of the fiscal year).</li>
      <li><b>Annex 7:</b> Statement of assets (situation of bank accounts, cash, receivables and debts).</li>
    </ul>
  </li>
</ul>
<p><i><b>Tip:</b> all your data is stored locally in secure <b>.asbel</b> containers. No data ever leaves your computer.</i></p>
""",
    },
    # Help center — Dashboard
    "help_title_tableau_bord": {
        "fr": "Module Tableau de Bord",
        "nl": "Module Dashboard",
        "de": "Modul Dashboard",
        "en": "Dashboard Module",
    },
    "help_content_tableau_bord": {
        "fr": """
<h3><b>Tableau de Bord</b></h3>
<p>Vue d'ensemble de l'exercice actif, dès l'ouverture d'un conteneur <b>.asbel</b>.</p>
<ul>
  <li><b>Cartes de synthèse :</b> solde de la banque, solde de la caisse et trésorerie totale, avec le résultat net de l'exercice.</li>
  <li><b>Prochaine échéance :</b> la prochaine formalité légale à accomplir. Les formalités en retard sont signalées avec leur nombre.</li>
  <li><b>Dernières écritures :</b> les opérations les plus récentes du Livre-Journal.</li>
  <li><b>Import d'extrait bancaire :</b> importez directement un fichier CSV ou TXT de votre banque depuis le tableau de bord.</li>
</ul>
""",
        "nl": """
<h3><b>Dashboard</b></h3>
<p>Overzicht van het actieve boekjaar, zodra een <b>.asbel</b>-container is geopend.</p>
<ul>
  <li><b>Samenvattingskaarten:</b> saldo van de bank, saldo van de kas en totale treasury, met het nettoresultaat van het boekjaar.</li>
  <li><b>Eerstvolgende deadline:</b> de eerstvolgende wettelijke formaliteit. Formaliteiten met achterstand worden met hun aantal gemeld.</li>
  <li><b>Laatste inschrijvingen:</b> de meest recente verrichtingen van het Dagboek.</li>
  <li><b>Import van bankuittreksel:</b> importeer rechtstreeks een CSV- of TXT-bestand van uw bank vanuit het dashboard.</li>
</ul>
""",
        "de": """
<h3><b>Dashboard</b></h3>
<p>Überblick über das aktive Geschäftsjahr, sobald ein <b>.asbel</b>-Container geöffnet ist.</p>
<ul>
  <li><b>Übersichtskarten:</b> Banksaldo, Kassensaldo und gesamte Finanzmittel mit dem Nettoergebnis des Geschäftsjahres.</li>
  <li><b>Nächste Fälligkeit:</b> die nächste gesetzliche Formalität. Überfällige Formalitäten werden mit ihrer Anzahl angezeigt.</li>
  <li><b>Letzte Einträge:</b> die jüngsten Vorgänge des Journals.</li>
  <li><b>Import von Kontoauszügen:</b> Importieren Sie direkt vom Dashboard aus eine CSV- oder TXT-Datei Ihrer Bank.</li>
</ul>
""",
        "en": """
<h3><b>Dashboard</b></h3>
<p>Overview of the active fiscal year, as soon as an <b>.asbel</b> container is open.</p>
<ul>
  <li><b>Summary cards:</b> bank balance, cash balance and total treasury, with the net result of the fiscal year.</li>
  <li><b>Next deadline:</b> the next legal formality to complete. Overdue formalities are reported with their count.</li>
  <li><b>Recent entries:</b> the latest transactions of the Journal.</li>
  <li><b>Bank statement import:</b> import a CSV or TXT file from your bank directly from the dashboard.</li>
</ul>
""",
    },
    # Help center — Journal
    "help_title_journal": {
        "fr": "Module Livre-Journal",
        "nl": "Module Dagboek",
        "de": "Modul Journal",
        "en": "Journal Module",
    },
    "help_content_journal": {
        "fr": """
<h3><b>Livre-Journal des Recettes et Dépenses</b></h3>
<p>Le cœur de la comptabilité simplifiée : chaque opération est enregistrée avec sa date, son tiers, son motif et son compte PCMN.</p>
<ul>
  <li><b>Saisie :</b> utilisez « Saisie caisse/banque » (Ctrl+N). Le motif choisi adapte la liste des sous-catégories et propose un compte PCMN.</li>
  <li><b>Import d'extrait :</b> importez un CSV de votre banque. Les modèles d'import (Beobank, Belfius, BNP Paribas Fortis, KBC, ING, Argenta ou personnalisé) fixent la correspondance des colonnes. Les doublons sont détectés avant l'import.</li>
  <li><b>Pièces justificatives :</b> glissez un fichier sur une ligne pour le rattacher. « Pièces manquantes » liste les écritures sans pièce.</li>
  <li><b>Recherche et filtres :</b> Ctrl+F, par mot-clé, période, montant, motif ou compte, avec export PDF du résultat.</li>
  <li><b>Renumérotation :</b> remet les numéros d'ordre en séquence chronologique, et les pièces suivent.</li>
</ul>
<p><i>Un exercice gelé est en lecture seule : dégelez-le dans le menu Fichier pour modifier le journal.</i></p>
""",
        "nl": """
<h3><b>Dagboek van Ontvangsten en Uitgaven</b></h3>
<p>Het hart van de vereenvoudigde boekhouding: elke verrichting wordt geregistreerd met datum, tegenpartij, reden en PCMN-rekening.</p>
<ul>
  <li><b>Invoer:</b> gebruik «Invoer kas/bank» (Ctrl+N). De gekozen reden past de lijst van subcategorieën aan en stelt een PCMN-rekening voor.</li>
  <li><b>Import van uittreksel:</b> importeer een CSV van uw bank. De importsjablonen (Beobank, Belfius, BNP Paribas Fortis, KBC, ING, Argenta of aangepast) leggen de koppeling van de kolommen vast. Dubbels worden vóór de import opgespoord.</li>
  <li><b>Bewijsstukken:</b> sleep een bestand op een rij om het te koppelen. «Ontbrekende stukken» toont de inschrijvingen zonder bewijsstuk.</li>
  <li><b>Zoeken en filters:</b> Ctrl+F, op trefwoord, periode, bedrag, reden of rekening, met PDF-export van het resultaat.</li>
  <li><b>Hernummering:</b> zet de volgnummers in chronologische volgorde, de stukken volgen mee.</li>
</ul>
<p><i>Een bevroren boekjaar is alleen-lezen: ontdooi het in het menu Bestand om het dagboek te wijzigen.</i></p>
""",
        "de": """
<h3><b>Einnahmen- und Ausgabenbuch</b></h3>
<p>Das Herzstück der vereinfachten Buchführung: Jeder Vorgang wird mit Datum, Partei, Motiv und PCMN-Konto erfasst.</p>
<ul>
  <li><b>Erfassung:</b> Verwenden Sie „Kasse/Bank erfassen“ (Strg+N). Das gewählte Motiv passt die Liste der Unterkategorien an und schlägt ein PCMN-Konto vor.</li>
  <li><b>Import von Auszügen:</b> Importieren Sie eine CSV-Datei Ihrer Bank. Die Importvorlagen (Beobank, Belfius, BNP Paribas Fortis, KBC, ING, Argenta oder benutzerdefiniert) legen die Zuordnung der Spalten fest. Duplikate werden vor dem Import erkannt.</li>
  <li><b>Belege:</b> Ziehen Sie eine Datei auf eine Zeile, um sie zuzuordnen. „Fehlende Belege“ listet die Einträge ohne Beleg auf.</li>
  <li><b>Suche und Filter:</b> Strg+F, nach Stichwort, Zeitraum, Betrag, Motiv oder Konto, mit PDF-Export des Ergebnisses.</li>
  <li><b>Neunummerierung:</b> bringt die laufenden Nummern in chronologische Reihenfolge, die Belege folgen.</li>
</ul>
<p><i>Ein eingefrorenes Geschäftsjahr ist schreibgeschützt: Tauen Sie es im Menü Datei auf, um das Journal zu ändern.</i></p>
""",
        "en": """
<h3><b>Income and Expense Journal</b></h3>
<p>The core of simplified accounting: every transaction is recorded with its date, counterparty, reason and PCMN account.</p>
<ul>
  <li><b>Entry:</b> use "Cash/bank entry" (Ctrl+N). The chosen reason adapts the list of subcategories and suggests a PCMN account.</li>
  <li><b>Statement import:</b> import a CSV from your bank. The import presets (Beobank, Belfius, BNP Paribas Fortis, KBC, ING, Argenta or custom) define the column mapping. Duplicates are detected before the import.</li>
  <li><b>Supporting documents:</b> drag a file onto a row to attach it. "Missing vouchers" lists the entries without a document.</li>
  <li><b>Search and filters:</b> Ctrl+F, by keyword, period, amount, reason or account, with a PDF export of the result.</li>
  <li><b>Renumbering:</b> puts the sequence numbers back in chronological order, and the documents follow.</li>
</ul>
<p><i>A frozen fiscal year is read-only: unfreeze it in the File menu to edit the journal.</i></p>
""",
    },
    # Help center — Members
    "help_title_membres": {
        "fr": "Module Membres et Cotisations",
        "nl": "Module Leden en Bijdragen",
        "de": "Modul Mitglieder und Beiträge",
        "en": "Members and Dues Module",
    },
    "help_content_membres": {
        "fr": """
<h3><b>Membres et Registre des Cotisations</b></h3>
<p>Tenez le registre officiel des membres et suivez le paiement des cotisations.</p>
<ul>
  <li><b>Fiche membre :</b> nom, qualité (membre effectif, administrateur, président, trésorier, secrétaire, membre adhérent ou d'honneur), contacts, date d'admission, montant et statut de la cotisation.</li>
  <li><b>Appel de cotisation :</b> ouvre un e-mail prérempli pour le membre sélectionné (montant, IBAN et communication structurée). Le paiement est reconnu automatiquement dans le journal grâce à cette communication. Un montant à 0 € bloque l'envoi.</li>
  <li><b>Registre des membres :</b> génère le registre officiel en PDF.</li>
  <li><b>Export des contacts :</b> exporte la liste au format CSV.</li>
  <li><b>Départ d'un membre :</b> à la suppression d'un administrateur ou d'un membre effectif, ASB€L propose d'ajouter un rappel (Moniteur belge et Registre UBO) à l'échéancier légal.</li>
</ul>
""",
        "nl": """
<h3><b>Leden en Bijdragenregister</b></h3>
<p>Houd het officiële ledenregister bij en volg de betaling van de bijdragen op.</p>
<ul>
  <li><b>Ledenfiche:</b> naam, hoedanigheid (werkend lid, bestuurder, voorzitter, penningmeester, secretaris, toegetreden lid of erelid), contactgegevens, datum van toelating, bedrag en status van de bijdrage.</li>
  <li><b>Bijdrageverzoek:</b> opent een vooraf ingevulde e-mail voor het geselecteerde lid (bedrag, IBAN en gestructureerde mededeling). De betaling wordt via die mededeling automatisch in het dagboek herkend. Een bedrag van 0 € blokkeert de verzending.</li>
  <li><b>Ledenregister:</b> genereert het officiële register als PDF.</li>
  <li><b>Export van contacten:</b> exporteert de lijst als CSV.</li>
  <li><b>Vertrek van een lid:</b> bij het verwijderen van een bestuurder of werkend lid stelt ASB€L voor een herinnering (Staatsblad en UBO-register) aan de wettelijke kalender toe te voegen.</li>
</ul>
""",
        "de": """
<h3><b>Mitglieder und Beitragsregister</b></h3>
<p>Führen Sie das offizielle Mitgliederregister und verfolgen Sie die Zahlung der Beiträge.</p>
<ul>
  <li><b>Mitgliedskarte:</b> Name, Eigenschaft (ordentliches Mitglied, Verwalter, Vorsitzender, Schatzmeister, Schriftführer, beitretendes Mitglied oder Ehrenmitglied), Kontaktdaten, Aufnahmedatum, Betrag und Status des Beitrags.</li>
  <li><b>Beitragsaufruf:</b> öffnet eine vorausgefüllte E-Mail für das ausgewählte Mitglied (Betrag, IBAN und strukturierte Mitteilung). Die Zahlung wird anhand dieser Mitteilung automatisch im Journal erkannt. Ein Betrag von 0 € blockiert den Versand.</li>
  <li><b>Mitgliederregister:</b> erstellt das offizielle Register als PDF.</li>
  <li><b>Kontakte exportieren:</b> exportiert die Liste im CSV-Format.</li>
  <li><b>Austritt eines Mitglieds:</b> Beim Löschen eines Verwalters oder ordentlichen Mitglieds schlägt ASB€L vor, eine Erinnerung (Staatsblatt und UBO-Register) im gesetzlichen Fristenkalender hinzuzufügen.</li>
</ul>
""",
        "en": """
<h3><b>Members and Dues Register</b></h3>
<p>Keep the official member register and follow the payment of dues.</p>
<ul>
  <li><b>Member record:</b> name, status (effective member, director, chairperson, treasurer, secretary, associate or honorary member), contact details, admission date, dues amount and status.</li>
  <li><b>Dues call:</b> opens a prefilled e-mail for the selected member (amount, IBAN and structured communication). The payment is recognised automatically in the journal through this communication. An amount of 0 € blocks the sending.</li>
  <li><b>Member register:</b> generates the official register as a PDF.</li>
  <li><b>Contact export:</b> exports the list as a CSV file.</li>
  <li><b>Member departure:</b> when a director or an effective member is deleted, ASB€L offers to add a reminder (Gazette and UBO Register) to the legal calendar.</li>
</ul>
""",
    },
    # Help center — Campaigns
    "help_title_campagnes": {
        "fr": "Module Campagnes de Vente",
        "nl": "Module Verkoopcampagnes",
        "de": "Modul Verkaufsaktionen",
        "en": "Sales Campaigns Module",
    },
    "help_content_campagnes": {
        "fr": """
<h3><b>Campagnes de Vente et Précommandes</b></h3>
<p>Organisez une vente avec bons de commande, paiement par virement et rapprochement automatique.</p>
<ul>
  <li><b>Lancer une campagne :</b> choisissez un fichier CSV de participants, définissez le catalogue (produits et prix), le modèle de mise en page et votre PDF de fond. ASB€L génère un bon par participant, avec une communication structurée (VCS) unique et un code QR de paiement SEPA.</li>
  <li><b>Rapprocher les paiements :</b> les virements importés dans le Livre-Journal sont associés aux commandes grâce à leur VCS.</li>
  <li><b>Synthèse fournisseur :</b> totalise les commandes à transmettre au fournisseur.</li>
  <li><b>Clôturer la campagne :</b> génère un bilan PDF, rattaché comme pièce justificative aux écritures liées.</li>
  <li><b>Export et import nomades :</b> « Export Nomade » crée un fichier <b>.pasbel</b> avec les campagnes en cours et la session du comptoir. Ouvrez-le avec « Ouvrir » sur un autre appareil pour encoder des commandes (seuls les campagnes et le comptoir y sont disponibles), puis ramenez-le et fusionnez-le avec « Import Nomade ». Il doit concerner le même exercice.</li>
</ul>
""",
        "nl": """
<h3><b>Verkoopcampagnes en Voorbestellingen</b></h3>
<p>Organiseer een verkoop met bestelbonnen, betaling per overschrijving en automatische afstemming.</p>
<ul>
  <li><b>Een campagne starten:</b> kies een CSV-bestand met deelnemers, bepaal de catalogus (producten en prijzen), het opmaaksjabloon en uw PDF-achtergrond. ASB€L genereert een bon per deelnemer, met een unieke gestructureerde mededeling (OGM) en een SEPA-QR-betaalcode.</li>
  <li><b>Betalingen afstemmen:</b> de in het Dagboek geïmporteerde overschrijvingen worden via hun OGM aan de bestellingen gekoppeld.</li>
  <li><b>Besteloverzicht:</b> telt de bestellingen op die aan de leverancier moeten worden bezorgd.</li>
  <li><b>De campagne afsluiten:</b> genereert een PDF-balans, als bewijsstuk gekoppeld aan de bijbehorende inschrijvingen.</li>
  <li><b>Mobiele export en import:</b> «Mobiele Export» maakt een <b>.pasbel</b>-bestand met de lopende campagnes en de kassasessie. Open het met «Openen» op een ander toestel om bestellingen in te voeren (alleen de campagnes en de kassa zijn daar beschikbaar), neem het daarna mee terug en voeg het samen met «Mobiele Import». Het moet hetzelfde boekjaar betreffen.</li>
</ul>
""",
        "de": """
<h3><b>Verkaufsaktionen und Vorbestellungen</b></h3>
<p>Organisieren Sie einen Verkauf mit Bestellscheinen, Zahlung per Überweisung und automatischem Abgleich.</p>
<ul>
  <li><b>Eine Aktion starten:</b> Wählen Sie eine CSV-Datei der Teilnehmer, legen Sie den Katalog (Produkte und Preise), die Layoutvorlage und Ihr PDF-Hintergrundmuster fest. ASB€L erstellt für jeden Teilnehmer einen Schein mit eindeutiger strukturierter Mitteilung und SEPA-QR-Zahlungscode.</li>
  <li><b>Zahlungen abgleichen:</b> Die ins Journal importierten Überweisungen werden anhand ihrer strukturierten Mitteilung den Bestellungen zugeordnet.</li>
  <li><b>Lieferantenübersicht:</b> summiert die an den Lieferanten weiterzugebenden Bestellungen.</li>
  <li><b>Die Aktion abschließen:</b> erstellt eine PDF-Bilanz, die als Beleg den zugehörigen Einträgen zugeordnet wird.</li>
  <li><b>Mobiler Export und Import:</b> „Mobiler Export“ erstellt eine <b>.pasbel</b>-Datei mit den laufenden Aktionen und der Kassensitzung. Öffnen Sie sie mit „Öffnen“ auf einem anderen Gerät, um Bestellungen zu erfassen (dort sind nur Aktionen und Kasse verfügbar), bringen Sie sie zurück und führen Sie sie mit „Mobiler Import“ zusammen. Sie muss dasselbe Geschäftsjahr betreffen.</li>
</ul>
""",
        "en": """
<h3><b>Sales Campaigns and Pre-orders</b></h3>
<p>Organize a sale with order forms, payment by bank transfer and automatic reconciliation.</p>
<ul>
  <li><b>Launch a campaign:</b> choose a participants CSV file, define the catalog (products and prices), the layout template and your background PDF. ASB€L generates one form per participant, with a unique structured reference (VCS) and a SEPA payment QR code.</li>
  <li><b>Reconcile payments:</b> the transfers imported into the Journal are matched to the orders through their VCS.</li>
  <li><b>Supplier summary:</b> totals the orders to send to the supplier.</li>
  <li><b>Close the campaign:</b> generates a PDF report, attached as a supporting document to the related entries.</li>
  <li><b>Nomad export and import:</b> "Nomad Export" creates a <b>.pasbel</b> file with the running campaigns and the counter session. Open it with "Open" on another device to enter orders (only the campaigns and the counter are available there), then bring it back and merge it with "Nomad Import". It must belong to the same fiscal year.</li>
</ul>
""",
    },
    # Help center — Counter
    "help_title_comptoir": {
        "fr": "Module Comptoir Caisse",
        "nl": "Module Kassa",
        "de": "Modul Kasse",
        "en": "Cash Counter Module",
    },
    "help_content_comptoir": {
        "fr": """
<h3><b>Comptoir Caisse et Ventes Directes</b></h3>
<p>Encaissez les ventes d'un événement (bar, marché, stand) puis clôturez la caisse.</p>
<ul>
  <li><b>Ouvrir le comptoir :</b> indiquez l'événement et le fond de caisse initial, puis choisissez une formule.
    <ul>
      <li><b>Formule A (tickets / buvette) :</b> encaissement ultra-rapide. Les espèces sont comptées le soir, le code QR SEPA sert aux paiements électroniques.</li>
      <li><b>Formule B (produits / marché) :</b> catalogue d'articles, panier et paiement en espèces, par QR SEPA ou par carte.</li>
    </ul>
  </li>
  <li><b>Clôture et comptage :</b> saisissez le décompte des billets et pièces. ASB€L génère une feuille de caisse PDF, qui sert de pièce justificative.</li>
  <li><b>Rapprochement :</b> la clôture se fait le jour de l'événement. Plus tard, une fois les opérations bancaires importées dans le journal, « Rapprocher Paiements » relie les paiements QR (par leur communication structurée) et le versement des espèces ou des cartes (par leur montant exact) aux écritures, et leur joint la feuille de caisse.</li>
  <li><b>Supprimer :</b> retire une ligne ou réinitialise toute la session.</li>
  <li><b>Export et import nomades :</b> encodez des ventes sur un autre appareil avec un fichier <b>.pasbel</b> (créé par « Export Nomade » depuis l'exercice principal, ouvert avec « Ouvrir »), puis fusionnez-le avec « Import Nomade ». Les tickets encodés sur l'autre appareil sont ajoutés à l'exercice, et sa session n'est reprise que si aucune session n'est ouverte.</li>
</ul>
""",
        "nl": """
<h3><b>Kassa en Directe Verkoop</b></h3>
<p>Inn de verkopen van een evenement (bar, markt, stand) en sluit daarna de kassa af.</p>
<ul>
  <li><b>De kassa openen:</b> geef het evenement en het beginkasgeld op en kies een formule.
    <ul>
      <li><b>Formule A (tickets / drankstand):</b> ultrasnelle inning. Het cash geld wordt 's avonds geteld, de SEPA-QR-code dient voor elektronische betalingen.</li>
      <li><b>Formule B (producten / markt):</b> artikelcatalogus, winkelmandje en betaling in cash, met SEPA-QR of met kaart.</li>
    </ul>
  </li>
  <li><b>Afsluiting en telling:</b> voer de telling van de biljetten en munten in. ASB€L genereert een kasblad als PDF, dat als bewijsstuk dient.</li>
  <li><b>Afstemming:</b> de afsluiting gebeurt op de dag van het evenement. Later, zodra de bankverrichtingen in het dagboek zijn geïmporteerd, koppelt «Betalingen Afstemmen» de QR-betalingen (via hun gestructureerde mededeling) en de storting van cash of kaarten (via hun exacte bedrag) aan de inschrijvingen en voegt het kasblad eraan toe.</li>
  <li><b>Verwijderen:</b> wist één rij of herstelt de hele sessie.</li>
  <li><b>Mobiele export en import:</b> voer verkopen in op een ander toestel met een <b>.pasbel</b>-bestand (aangemaakt met «Mobiele Export» vanuit het hoofdboekjaar, geopend met «Openen») en voeg het daarna samen met «Mobiele Import». De op het andere toestel ingevoerde tickets worden aan het boekjaar toegevoegd, en zijn sessie wordt alleen overgenomen als er geen sessie geopend is.</li>
</ul>
""",
        "de": """
<h3><b>Kasse und Direktverkauf</b></h3>
<p>Kassieren Sie die Verkäufe einer Veranstaltung (Bar, Markt, Stand) und schließen Sie danach die Kasse ab.</p>
<ul>
  <li><b>Die Kasse öffnen:</b> Geben Sie die Veranstaltung und den Anfangsbestand an und wählen Sie eine Formel.
    <ul>
      <li><b>Formel A (Tickets / Getränkestand):</b> ultraschnelles Kassieren. Das Bargeld wird abends gezählt, der SEPA-QR-Code dient für elektronische Zahlungen.</li>
      <li><b>Formel B (Produkte / Markt):</b> Artikelkatalog, Warenkorb und Zahlung bar, per SEPA-QR oder mit Karte.</li>
    </ul>
  </li>
  <li><b>Abschluss und Zählung:</b> Erfassen Sie die Zählung der Scheine und Münzen. ASB€L erstellt ein Kassenblatt als PDF, das als Beleg dient.</li>
  <li><b>Abgleich:</b> Der Abschluss erfolgt am Tag der Veranstaltung. Später, sobald die Bankvorgänge ins Journal importiert sind, verknüpft „Zahlungen Abgleichen“ die QR-Zahlungen (über ihre strukturierte Mitteilung) und die Einzahlung von Bargeld oder Karten (über ihren genauen Betrag) mit den Einträgen und fügt ihnen das Kassenblatt bei.</li>
  <li><b>Löschen:</b> entfernt eine Zeile oder setzt die gesamte Sitzung zurück.</li>
  <li><b>Mobiler Export und Import:</b> Erfassen Sie Verkäufe auf einem anderen Gerät mit einer <b>.pasbel</b>-Datei (mit „Mobiler Export“ im Haupt-Geschäftsjahr erstellt und mit „Öffnen“ geöffnet) und führen Sie sie danach mit „Mobiler Import“ zusammen. Die auf dem anderen Gerät erfassten Tickets werden dem Geschäftsjahr hinzugefügt, und seine Sitzung wird nur übernommen, wenn keine Sitzung geöffnet ist.</li>
</ul>
""",
        "en": """
<h3><b>Cash Counter and Direct Sales</b></h3>
<p>Collect the sales of an event (bar, market, stand), then close the counter.</p>
<ul>
  <li><b>Open the counter:</b> enter the event and the initial cash float, then choose a formula.
    <ul>
      <li><b>Formula A (tickets / refreshment bar):</b> ultra-fast collection. Cash is counted in the evening, the SEPA QR code is used for electronic payments.</li>
      <li><b>Formula B (products / market):</b> catalog of items, basket and payment by cash, SEPA QR or card.</li>
    </ul>
  </li>
  <li><b>Closing and count:</b> enter the count of banknotes and coins. ASB€L generates a cash sheet PDF, which serves as a supporting document.</li>
  <li><b>Reconciliation:</b> the closing is done on the day of the event. Later, once the bank operations are imported into the journal, "Reconcile Payments" links the QR payments (through their structured reference) and the deposit of cash or cards (through their exact amount) to the entries, and attaches the cash sheet to them.</li>
  <li><b>Delete:</b> removes one row or resets the whole session.</li>
  <li><b>Nomad export and import:</b> enter sales on another device with a <b>.pasbel</b> file (created with "Nomad Export" from the main fiscal year, opened with "Open"), then merge it with "Nomad Import". The tickets entered on the other device are added to the fiscal year, and its session is only adopted when no session is open.</li>
</ul>
""",
    },
    # Help center — Governance
    "help_title_gouvernance": {
        "fr": "Module Gouvernance et AG",
        "nl": "Module Bestuur en AV",
        "de": "Modul Governance und GV",
        "en": "Governance and AG Module",
    },
    "help_content_gouvernance": {
        "fr": """
<h3><b>Gouvernance, Assemblées Générales et Formalités</b></h3>
<p>Rédigez et conservez les procès-verbaux de vos réunions, et suivez vos obligations légales.</p>
<ul>
  <li><b>Convocation AG :</b> choisissez la nature de la séance (AG ordinaire, AG extraordinaire, conseil d'administration, bureau), la date, le lieu et l'ordre du jour. Un e-mail est préparé dans votre messagerie pour tous les membres, en copie cachée, et la convocation est enregistrée.</li>
  <li><b>Règles de vote :</b> majorité et quorum requis pour chaque type de point, à adapter à vos statuts.</li>
  <li><b>Rédaction PV d'AG :</b> à partir d'une convocation enregistrée. Présences (avec mandataires), votes par point (pour, contre, abstentions), résultat calculé selon les règles de vote, clôture et annexes. ASB€L génère le PV en PDF, archivé avec l'acte.</li>
  <li><b>Échéances légales :</b> le calendrier des formalités (AG, dépôt des comptes, TVA, IPM, UBO). Double-cliquez sur une ligne pour changer son statut, ou ajoutez vos propres échéances.</li>
  <li><b>Moniteur belge et UBO :</b> la procédure de publication sur JustAct et la confirmation annuelle du registre UBO sont décrites dans le guide « Registre UBO et Publication au Moniteur Belge ».</li>
</ul>
""",
        "nl": """
<h3><b>Bestuur, Algemene Vergaderingen en Formaliteiten</b></h3>
<p>Stel de notulen van uw vergaderingen op en bewaar ze, en volg uw wettelijke verplichtingen op.</p>
<ul>
  <li><b>Oproeping AV:</b> kies de aard van de zitting (gewone AV, buitengewone AV, raad van bestuur, bureau), de datum, de plaats en de agenda. In uw e-mailprogramma wordt een e-mail voorbereid voor alle leden, in blinde kopie, en de oproeping wordt opgeslagen.</li>
  <li><b>Stemregels:</b> vereiste meerderheid en quorum voor elk soort punt, aan te passen aan uw statuten.</li>
  <li><b>AV-notulen opstellen:</b> vanuit een opgeslagen oproeping. Aanwezigheden (met volmachthouders), stemmen per punt (voor, tegen, onthoudingen), resultaat berekend volgens de stemregels, afsluiting en bijlagen. ASB€L genereert de notulen als PDF, gearchiveerd met de akte.</li>
  <li><b>Wettelijke kalender:</b> de kalender van de formaliteiten (AV, neerlegging van de rekeningen, btw, RPB, UBO). Dubbelklik op een rij om de status te wijzigen, of voeg uw eigen deadlines toe.</li>
  <li><b>Staatsblad en UBO:</b> de publicatieprocedure via JustAct en de jaarlijkse bevestiging van het UBO-register staan beschreven in de gids «UBO-register en Publicatie in het Belgisch Staatsblad».</li>
</ul>
""",
        "de": """
<h3><b>Governance, Generalversammlungen und Formalitäten</b></h3>
<p>Verfassen und bewahren Sie die Protokolle Ihrer Sitzungen und verfolgen Sie Ihre gesetzlichen Pflichten.</p>
<ul>
  <li><b>Einladung GV:</b> Wählen Sie die Art der Sitzung (ordentliche GV, außerordentliche GV, Verwaltungsrat, Büro), das Datum, den Ort und die Tagesordnung. In Ihrem E-Mail-Programm wird eine E-Mail für alle Mitglieder vorbereitet (als Blindkopie), und die Einladung wird gespeichert.</li>
  <li><b>Stimmregeln:</b> erforderliche Mehrheit und Quorum für jede Art von Punkt, an Ihre Satzung anzupassen.</li>
  <li><b>GV-Protokoll:</b> ausgehend von einer gespeicherten Einladung. Anwesenheit (mit Bevollmächtigten), Stimmen je Punkt (dafür, dagegen, Enthaltungen), nach den Stimmregeln berechnetes Ergebnis, Schluss und Anlagen. ASB€L erstellt das Protokoll als PDF, archiviert mit dem Akt.</li>
  <li><b>Gesetzl. Kalender:</b> der Kalender der Formalitäten (GV, Hinterlegung der Konten, MwSt., IPM, UBO). Doppelklicken Sie auf eine Zeile, um den Status zu ändern, oder fügen Sie eigene Fristen hinzu.</li>
  <li><b>Staatsblatt und UBO:</b> Das Veröffentlichungsverfahren über JustAct und die jährliche Bestätigung des UBO-Registers sind im Leitfaden „UBO-Register und Veröffentlichung im Belgischen Staatsblatt“ beschrieben.</li>
</ul>
""",
        "en": """
<h3><b>Governance, General Assemblies and Formalities</b></h3>
<p>Draft and keep the minutes of your meetings, and follow your legal obligations.</p>
<ul>
  <li><b>AG notice:</b> choose the nature of the meeting (ordinary AG, extraordinary AG, board of directors, bureau), the date, the place and the agenda. An e-mail is prepared in your mail application for all the members, as blind copy, and the notice is recorded.</li>
  <li><b>Voting rules:</b> majority and quorum required for each kind of point, to be adapted to your articles.</li>
  <li><b>Draft AG minutes:</b> from a recorded notice. Attendance (with proxy holders), votes per point (for, against, abstentions), outcome computed from the voting rules, closing and annexes. ASB€L generates the minutes as a PDF, archived with the act.</li>
  <li><b>Legal calendar:</b> the calendar of formalities (AG, filing of accounts, VAT, IPM, UBO). Double-click a row to change its status, or add your own deadlines.</li>
  <li><b>Gazette and UBO:</b> the JustAct publication procedure and the annual confirmation of the UBO register are described in the guide "UBO Register and Publication in the Belgian Official Gazette".</li>
</ul>
""",
    },
    # Help center — Documents
    "help_title_documents": {
        "fr": "Module Documents et Archives",
        "nl": "Module Documenten en Archief",
        "de": "Modul Dokumente und Archiv",
        "en": "Documents and Archive Module",
    },
    "help_content_documents": {
        "fr": """
<h3><b>Archivage et Documents Officiels</b></h3>
<p>Conservez les pièces de l'exercice dans le conteneur <b>.asbel</b>, classées par catégorie.</p>
<ul>
  <li><b>Joindre un document :</b> bouton dédié, ou glisser-déposer d'un fichier. Choisissez sa catégorie et ajoutez une note.</li>
  <li><b>Catégories :</b> pièces justificatives, statuts et Moniteur, extraits bancaires, membres et cotisations, rapports et annexes, divers. Vous pouvez en ajouter, les renommer ou les supprimer.</li>
  <li><b>Sauvegarde cloud :</b> crée une copie externe chiffrée (AES-256) du conteneur <b>.asbel</b>, protégée par un mot de passe de votre choix, à déposer sur le support de votre choix. Sans ce mot de passe, la copie est irrécupérable. Pour la restaurer, ouvrez-la avec « Ouvrir » du menu <b>Fichier</b>.</li>
  <li><b>Supprimer :</b> retire définitivement le document sélectionné de l'archive.</li>
</ul>
""",
        "nl": """
<h3><b>Archivering en Officiële Documenten</b></h3>
<p>Bewaar de stukken van het boekjaar in de <b>.asbel</b>-container, ingedeeld per categorie.</p>
<ul>
  <li><b>Een document toevoegen:</b> via de knop of door een bestand te slepen en neer te zetten. Kies de categorie en voeg een nota toe.</li>
  <li><b>Categorieën:</b> bewijsstukken, statuten en Staatsblad, bankuittreksels, leden en bijdragen, rapporten en bijlagen, diversen. U kunt ze toevoegen, hernoemen of verwijderen.</li>
  <li><b>Cloud back-up:</b> maakt een versleutelde (AES-256) externe kopie van de <b>.asbel</b>-container, beschermd met een wachtwoord naar keuze, die u op het medium van uw keuze kunt plaatsen. Zonder dit wachtwoord is de kopie onherstelbaar. Om ze te herstellen, opent u ze met «Openen» in het menu <b>Bestand</b>.</li>
  <li><b>Verwijderen:</b> verwijdert het geselecteerde document definitief uit het archief.</li>
</ul>
""",
        "de": """
<h3><b>Archivierung und Offizielle Dokumente</b></h3>
<p>Bewahren Sie die Belege des Geschäftsjahres im <b>.asbel</b>-Container auf, nach Kategorien geordnet.</p>
<ul>
  <li><b>Ein Dokument anhängen:</b> über die Schaltfläche oder per Drag and Drop. Wählen Sie die Kategorie und fügen Sie eine Notiz hinzu.</li>
  <li><b>Kategorien:</b> Belege, Satzung und Staatsblatt, Kontoauszüge, Mitglieder und Beiträge, Berichte und Anlagen, Sonstiges. Sie können Kategorien hinzufügen, umbenennen oder löschen.</li>
  <li><b>Cloud-Sicherung:</b> erstellt eine verschlüsselte (AES-256) externe Kopie des <b>.asbel</b>-Containers, geschützt durch ein Passwort Ihrer Wahl, die Sie auf einem Datenträger Ihrer Wahl ablegen können. Ohne dieses Passwort ist die Kopie nicht wiederherstellbar. Zum Wiederherstellen öffnen Sie sie mit „Öffnen“ im Menü <b>Datei</b>.</li>
  <li><b>Löschen:</b> entfernt das ausgewählte Dokument endgültig aus dem Archiv.</li>
</ul>
""",
        "en": """
<h3><b>Archiving and Official Documents</b></h3>
<p>Keep the documents of the fiscal year in the <b>.asbel</b> container, filed by category.</p>
<ul>
  <li><b>Attach a document:</b> with the button, or by dragging and dropping a file. Choose its category and add a note.</li>
  <li><b>Categories:</b> supporting documents, articles and Gazette, bank statements, members and dues, reports and annexes, miscellaneous. You can add, rename or delete categories.</li>
  <li><b>Cloud backup:</b> creates an encrypted (AES-256) external copy of the <b>.asbel</b> container, protected by a password of your choice, to store on the medium of your choice. Without this password, the copy is unrecoverable. To restore it, open it with "Open" in the <b>File</b> menu.</li>
  <li><b>Delete:</b> permanently removes the selected document from the archive.</li>
</ul>
""",
    },
    # Help center — Reports
    "help_title_rapports": {
        "fr": "Module Rapports PDF",
        "nl": "Module PDF Rapporten",
        "de": "Modul PDF Berichte",
        "en": "PDF Reports Module",
    },
    "help_content_rapports": {
        "fr": """
<h3><b>Rapports et Annexes Légales PDF</b></h3>
<p>Générez les documents à présenter à l'Assemblée Générale et à déposer au greffe.</p>
<ul>
  <li><b>Livre-Journal PDF :</b> chronologie complète de l'exercice, en A4 paysage.</li>
  <li><b>Annexe 8 :</b> compte de résultats (recettes et dépenses par compte PCMN).</li>
  <li><b>Annexe 7 :</b> état du patrimoine (avoirs en banque et en caisse, créances, dettes et report à nouveau).</li>
  <li><b>Budget prévisionnel :</b> « Saisir le budget » enregistre les montants prévus par compte, puis « Budget PDF » produit le document pour l'Assemblée.</li>
</ul>
<p><i>La colonne « Statut Impression » indique si un rapport est à jour ou à régénérer après une modification du journal.</i></p>
""",
        "nl": """
<h3><b>PDF-rapporten en Wettelijke Bijlagen</b></h3>
<p>Genereer de documenten die aan de Algemene Vergadering worden voorgelegd en bij de griffie worden neergelegd.</p>
<ul>
  <li><b>Dagboek PDF:</b> volledige chronologie van het boekjaar, in A4 liggend.</li>
  <li><b>Bijlage 8:</b> resultatenrekening (ontvangsten en uitgaven per PCMN-rekening).</li>
  <li><b>Bijlage 7:</b> staat van het vermogen (tegoeden op bank en in kas, vorderingen, schulden en overdracht).</li>
  <li><b>Begroting:</b> «Begroting invoeren» registreert de geplande bedragen per rekening, daarna levert «Begroting PDF» het document voor de Vergadering.</li>
</ul>
<p><i>De kolom «Afdrukstatus» geeft aan of een rapport actueel is of opnieuw moet worden gegenereerd na een wijziging van het dagboek.</i></p>
""",
        "de": """
<h3><b>PDF-Berichte und Gesetzliche Anlagen</b></h3>
<p>Erstellen Sie die Dokumente, die der Hauptversammlung vorzulegen und bei der Kanzlei zu hinterlegen sind.</p>
<ul>
  <li><b>Journal PDF:</b> vollständige Chronologie des Geschäftsjahres, im A4-Querformat.</li>
  <li><b>Anlage 8:</b> Erfolgsrechnung (Einnahmen und Ausgaben je PCMN-Konto).</li>
  <li><b>Anlage 7:</b> Vermögensaufstellung (Guthaben bei Bank und in der Kasse, Forderungen, Verbindlichkeiten und Vortrag).</li>
  <li><b>Haushaltsplan:</b> „Haushalt erfassen“ speichert die geplanten Beträge je Konto, danach erstellt „Haushalt PDF“ das Dokument für die Versammlung.</li>
</ul>
<p><i>Die Spalte „Druckstatus“ zeigt an, ob ein Bericht aktuell ist oder nach einer Änderung des Journals neu erstellt werden muss.</i></p>
""",
        "en": """
<h3><b>PDF Reports and Legal Annexes</b></h3>
<p>Generate the documents to present to the General Assembly and to file with the registry.</p>
<ul>
  <li><b>Journal PDF:</b> full chronology of the fiscal year, in A4 landscape.</li>
  <li><b>Annex 8:</b> income statement (income and expenses by PCMN account).</li>
  <li><b>Annex 7:</b> statement of assets (bank and cash holdings, receivables, debts and carryover).</li>
  <li><b>Forecast budget:</b> "Enter budget" records the planned amounts per account, then "Budget PDF" produces the document for the Assembly.</li>
</ul>
<p><i>The "Print Status" column shows whether a report is up to date or must be regenerated after a change in the journal.</i></p>
""",
    },
    # Help center — Settings
    "help_title_parametres": {
        "fr": "Module Paramètres et Thème",
        "nl": "Module Instellingen",
        "de": "Modul Einstellungen",
        "en": "Settings Module",
    },
    "help_content_parametres": {
        "fr": """
<h3><b>Paramètres et Apparence</b></h3>
<p>Ces préférences sont propres à votre ordinateur et valables pour tous les exercices.</p>
<ul>
  <li><b>Langue :</b> français, néerlandais, allemand ou anglais. L'acronyme de l'association s'adapte (ASBL, VZW, WBO, NPO). Les textes par défaut créés ensuite suivent la langue choisie.</li>
  <li><b>Thème :</b> clair, sombre ou haute lisibilité (contraste renforcé).</li>
  <li><b>Échelle des polices :</b> normale, grande ou très grande.</li>
  <li><b>Densité d'affichage :</b> confortable, ou compacte pour gagner de la place verticalement.</li>
  <li><b>Rappels d'échéance :</b> affiche, à l'ouverture d'un exercice, les formalités légales en retard.</li>
  <li><b>Raccourcis :</b> affiche la liste complète des raccourcis clavier.</li>
</ul>
""",
        "nl": """
<h3><b>Instellingen en Weergave</b></h3>
<p>Deze voorkeuren gelden voor uw computer en voor alle boekjaren.</p>
<ul>
  <li><b>Taal:</b> Frans, Nederlands, Duits of Engels. Het acroniem van de vereniging past zich aan (ASBL, VZW, WBO, NPO). De daarna aangemaakte standaardteksten volgen de gekozen taal.</li>
  <li><b>Thema:</b> licht, donker of hoge leesbaarheid (versterkt contrast).</li>
  <li><b>Lettergrootte:</b> normaal, groot of zeer groot.</li>
  <li><b>Weergavedichtheid:</b> comfortabel, of compact om verticale ruimte te winnen.</li>
  <li><b>Deadlineherinneringen:</b> toont bij het openen van een boekjaar de wettelijke formaliteiten met achterstand.</li>
  <li><b>Sneltoetsen:</b> toont de volledige lijst van de sneltoetsen.</li>
</ul>
""",
        "de": """
<h3><b>Einstellungen und Erscheinungsbild</b></h3>
<p>Diese Einstellungen gelten für Ihren Computer und für alle Geschäftsjahre.</p>
<ul>
  <li><b>Sprache:</b> Französisch, Niederländisch, Deutsch oder Englisch. Das Akronym der Vereinigung passt sich an (ASBL, VZW, WBO, NPO). Danach erstellte Standardtexte folgen der gewählten Sprache.</li>
  <li><b>Thema:</b> hell, dunkel oder hohe Lesbarkeit (verstärkter Kontrast).</li>
  <li><b>Schriftgröße:</b> normal, groß oder sehr groß.</li>
  <li><b>Anzeigedichte:</b> komfortabel oder kompakt, um vertikalen Platz zu sparen.</li>
  <li><b>Fristerinnerungen:</b> zeigt beim Öffnen eines Geschäftsjahres die überfälligen gesetzlichen Formalitäten an.</li>
  <li><b>Tastenkürzel:</b> zeigt die vollständige Liste der Tastaturkürzel an.</li>
</ul>
""",
        "en": """
<h3><b>Settings and Appearance</b></h3>
<p>These preferences belong to your computer and apply to all fiscal years.</p>
<ul>
  <li><b>Language:</b> French, Dutch, German or English. The acronym of the association adapts (ASBL, VZW, WBO, NPO). Default texts created afterwards follow the chosen language.</li>
  <li><b>Theme:</b> light, dark or high legibility (reinforced contrast).</li>
  <li><b>Font scale:</b> normal, large or extra large.</li>
  <li><b>Display density:</b> comfortable, or compact to save vertical space.</li>
  <li><b>Deadline reminders:</b> shows the overdue legal formalities when a fiscal year is opened.</li>
  <li><b>Shortcuts:</b> shows the full list of keyboard shortcuts.</li>
</ul>
""",
    },
    # Help center — Shortcuts
    "help_title_raccourcis": {
        "fr": "Raccourcis Clavier et Navigation Rapide",
        "nl": "Sneltoetsen en Snelle Navigatie",
        "de": "Tastaturkürzel und Schnellnavigation",
        "en": "Keyboard Shortcuts and Quick Navigation",
    },
    "help_content_raccourcis": {
        "fr": """
<h3><b>Raccourcis Clavier Principaux d'ASB€L</b></h3>
<p>Gagnez un temps précieux lors de vos encodages grâce aux combinaisons de touches ci-dessous :</p>
<ul>
  <li><b>Ctrl + N :</b> Créer / Encoder immédiatement une nouvelle écriture ou fiche dans le module actif.</li>
  <li><b>Ctrl + F :</b> Ouvrir la recherche globale et les filtres avancés du Livre-Journal.</li>
  <li><b>Ctrl + S :</b> Enregistrer l'exercice actif dans son conteneur <b>.asbel</b>. Pour changer de nom ou d'emplacement, utilisez « Exporter » dans le menu <b>Fichier</b>.</li>
  <li><b>Ctrl + O :</b> Ouvrir et charger un conteneur d'exercice <b>.asbel</b>.</li>
  <li><b>Ctrl + Shift + N :</b> Lancer l'assistant de création d'un nouvel exercice comptable.</li>
  <li><b>F1 ou Ctrl + H :</b> Ouvrir ce guide d'aide et le récapitulatif interactif.</li>
  <li><b>Ctrl + 1 à Ctrl + 0 :</b> Basculer directement vers les 10 modules d'ASB€L.</li>
</ul>
<p><i><b>Astuce :</b> cliquez sur le bouton « Tous les raccourcis » ci-dessous pour ouvrir la grille complète des raccourcis enregistrés.</i></p>
""",
        "nl": """
<h3><b>Belangrijkste Sneltoetsen van ASB€L</b></h3>
<p>Win kostbare tijd bij het invoeren dankzij de onderstaande toetsencombinaties:</p>
<ul>
  <li><b>Ctrl + N:</b> Onmiddellijk een nieuwe inschrijving of fiche aanmaken in de actieve module.</li>
  <li><b>Ctrl + F:</b> De algemene zoekfunctie en de geavanceerde filters van het Dagboek openen.</li>
  <li><b>Ctrl + S:</b> Het actieve boekjaar opslaan in zijn <b>.asbel</b>-container. Om van naam of locatie te veranderen, gebruikt u «Exporteren» in het menu <b>Bestand</b>.</li>
  <li><b>Ctrl + O:</b> Een <b>.asbel</b>-boekjaarcontainer openen en laden.</li>
  <li><b>Ctrl + Shift + N:</b> De wizard voor het aanmaken van een nieuw boekjaar starten.</li>
  <li><b>F1 of Ctrl + H:</b> Deze helpgids en het interactieve overzicht openen.</li>
  <li><b>Ctrl + 1 tot Ctrl + 0:</b> Rechtstreeks overschakelen naar de 10 modules van ASB€L.</li>
</ul>
<p><i><b>Tip:</b> klik hieronder op de knop «Alle sneltoetsen» om het volledige raster van de geregistreerde sneltoetsen te openen.</i></p>
""",
        "de": """
<h3><b>Wichtigste Tastaturkürzel von ASB€L</b></h3>
<p>Sparen Sie bei der Erfassung wertvolle Zeit dank der folgenden Tastenkombinationen:</p>
<ul>
  <li><b>Strg + N:</b> Sofort einen neuen Eintrag oder eine neue Karte im aktiven Modul anlegen.</li>
  <li><b>Strg + F:</b> Die globale Suche und die erweiterten Filter des Journals öffnen.</li>
  <li><b>Strg + S:</b> Das aktive Geschäftsjahr in seinem <b>.asbel</b>-Container speichern. Um Namen oder Ort zu ändern, verwenden Sie „Exportieren“ im Menü <b>Datei</b>.</li>
  <li><b>Strg + O:</b> Einen <b>.asbel</b>-Geschäftsjahrcontainer öffnen und laden.</li>
  <li><b>Strg + Umschalt + N:</b> Den Assistenten zur Erstellung eines neuen Geschäftsjahres starten.</li>
  <li><b>F1 oder Strg + H:</b> Diesen Hilfeleitfaden und die interaktive Übersicht öffnen.</li>
  <li><b>Strg + 1 bis Strg + 0:</b> Direkt zu den 10 Modulen von ASB€L wechseln.</li>
</ul>
<p><i><b>Tipp:</b> Klicken Sie unten auf die Schaltfläche „Alle Tastenkürzel“, um die vollständige Übersicht der registrierten Kürzel zu öffnen.</i></p>
""",
        "en": """
<h3><b>Main Keyboard Shortcuts in ASB€L</b></h3>
<p>Save valuable time when entering data with the key combinations below:</p>
<ul>
  <li><b>Ctrl + N:</b> Immediately create / enter a new entry or record in the active module.</li>
  <li><b>Ctrl + F:</b> Open the global search and the advanced filters of the Journal.</li>
  <li><b>Ctrl + S:</b> Save the active fiscal year in its <b>.asbel</b> container. To change the name or the location, use "Export" in the <b>File</b> menu.</li>
  <li><b>Ctrl + O:</b> Open and load an <b>.asbel</b> fiscal year container.</li>
  <li><b>Ctrl + Shift + N:</b> Start the wizard for creating a new fiscal year.</li>
  <li><b>F1 or Ctrl + H:</b> Open this help guide and the interactive summary.</li>
  <li><b>Ctrl + 1 to Ctrl + 0:</b> Switch directly to the 10 modules of ASB€L.</li>
</ul>
<p><i><b>Tip:</b> click the "All shortcuts" button below to open the full grid of registered shortcuts.</i></p>
""",
    },
    # Help center — VAT
    "help_title_tva": {
        "fr": "Régime de Franchise TVA (Art. 56bis)",
        "nl": "Btw-Vrijstellingsregeling (Art. 56bis)",
        "de": "MwSt.-Befreiungsregelung (Art. 56bis)",
        "en": "VAT Franchise Scheme (Art. 56bis)",
    },
    "help_content_tva": {
        "fr": """
<h3><b>Régime de Franchise pour Petites Entreprises et ASBL (Art. 56bis C.TVA)</b></h3>
<p>Le régime de franchise TVA permet aux petites ASBL de ne pas facturer de TVA à leurs membres ou clients et de ne pas déposer de déclarations trimestrielles.</p>
<hr>
<h4><b>Règles Réglementaires Belges :</b></h4>
<ul>
  <li><b>Seuil Légal :</b> Chiffre d'affaires annuel inférieur à <b>25 000,00 € / an</b>.</li>
  <li><b>Obligation d'Information :</b> Mention obligatoire sur les factures et reçus : <i>« Régime particulier de franchise des petites entreprises, TVA non applicable »</i>.</li>
  <li><b>Listing Annuel des Clients :</b> Déclaration annuelle (avant le 31 mars) récapitulant les assujettis belges ayant acheté pour plus de 250 € sur l'année.</li>
</ul>
<p><i><b>Attention :</b> en cas de dépassement du seuil de 25 000 €, l'ASBL doit immédiatement contacter son bureau TVA pour basculer sous le régime normal.</i></p>
""",
        "nl": """
<h3><b>Vrijstellingsregeling voor Kleine Ondernemingen en VZW's (Art. 56bis W.BTW)</b></h3>
<p>Dankzij de btw-vrijstellingsregeling hoeven kleine VZW's geen btw aan te rekenen aan hun leden of klanten en geen driemaandelijkse aangiften in te dienen.</p>
<hr>
<h4><b>Belgische Wettelijke Regels:</b></h4>
<ul>
  <li><b>Wettelijke Drempel:</b> Jaaromzet lager dan <b>25 000,00 € / jaar</b>.</li>
  <li><b>Informatieplicht:</b> Verplichte vermelding op facturen en ontvangstbewijzen: <i>«Bijzondere vrijstellingsregeling voor kleine ondernemingen, btw niet van toepassing»</i>.</li>
  <li><b>Jaarlijkse Klantenlisting:</b> Jaarlijkse aangifte (vóór 31 maart) met een overzicht van de Belgische btw-plichtigen die voor meer dan 250 € per jaar hebben aangekocht.</li>
</ul>
<p><i><b>Opgelet:</b> bij overschrijding van de drempel van 25 000 € moet de VZW onmiddellijk contact opnemen met haar btw-kantoor om over te stappen op de normale regeling.</i></p>
""",
        "de": """
<h3><b>Befreiungsregelung für Kleinunternehmen und WBO (Art. 56bis MwSt.-Gesetzbuch)</b></h3>
<p>Die MwSt.-Befreiungsregelung erlaubt es kleinen WBO, ihren Mitgliedern oder Kunden keine MwSt. in Rechnung zu stellen und keine vierteljährlichen Erklärungen einzureichen.</p>
<hr>
<h4><b>Belgische Gesetzliche Regeln:</b></h4>
<ul>
  <li><b>Gesetzliche Schwelle:</b> Jahresumsatz unter <b>25 000,00 € / Jahr</b>.</li>
  <li><b>Informationspflicht:</b> Pflichtangabe auf Rechnungen und Quittungen: <i>„Sonderregelung für Kleinunternehmen, MwSt. nicht anwendbar“</i>.</li>
  <li><b>Jährliche Kundenliste:</b> Jährliche Erklärung (vor dem 31. März) mit einer Übersicht der belgischen Steuerpflichtigen, die im Jahr für mehr als 250 € eingekauft haben.</li>
</ul>
<p><i><b>Achtung:</b> Bei Überschreitung der Schwelle von 25 000 € muss die WBO unverzüglich ihr MwSt.-Amt kontaktieren, um zur Normalregelung zu wechseln.</i></p>
""",
        "en": """
<h3><b>Franchise Scheme for Small Businesses and NPOs (Art. 56bis VAT Code)</b></h3>
<p>The VAT franchise scheme allows small NPOs not to charge VAT to their members or customers and not to file quarterly returns.</p>
<hr>
<h4><b>Belgian Regulatory Rules:</b></h4>
<ul>
  <li><b>Legal Threshold:</b> Annual turnover below <b>25,000.00 € / year</b>.</li>
  <li><b>Information Requirement:</b> Mandatory wording on invoices and receipts: <i>"Special franchise scheme for small businesses, VAT not applicable"</i>.</li>
  <li><b>Annual Customer Listing:</b> Annual return (before 31 March) summarizing the Belgian VAT-liable customers who purchased more than 250 € during the year.</li>
</ul>
<p><i><b>Warning:</b> if the 25,000 € threshold is exceeded, the NPO must immediately contact its VAT office to switch to the normal scheme.</i></p>
""",
    },
    # Help center — IPM (legal entities tax)
    "help_title_ipm": {
        "fr": "Taxe sur le Patrimoine des ASBL (IPM)",
        "nl": "Taks op het Vermogen van VZW's (RPB)",
        "de": "Vermögenssteuer der WBO (IPM)",
        "en": "Patrimony Tax for NPOs (IPM)",
    },
    "help_content_ipm": {
        "fr": """
<h3><b>Impôt des Personnes Morales (IPM) et Taxe sur le Patrimoine</b></h3>
<p>Toute ASBL belge résidente est soumise à la déclaration annuelle à l'Impôt des Personnes Morales (IPM) et à la taxe annuelle sur les avoirs de l'association.</p>
<hr>
<h4><b>Seuils et Exonération Légale :</b></h4>
<ul>
  <li><b>Seuil d'Exonération Légal :</b> valeur vénale des biens taxables au 1er janvier inférieure ou égale à <b>50 000,00 €</b>. Sous ce seuil, aucune taxe n'est due et aucune déclaration n'est à déposer.</li>
  <li><b>Taux de Taxe (par tranches, si patrimoine supérieur à 50 000 €) :</b>
    <ul>
      <li>De 0 € à 50 000 € : <b>0 %</b>.</li>
      <li>De 50 000,01 € à 250 000 € : <b>0,15 %</b> par an.</li>
      <li>De 250 000,01 € à 500 000 € : <b>0,30 %</b> par an.</li>
      <li>Au-delà de 500 000 € : <b>0,45 %</b> par an.</li>
    </ul>
  </li>
  <li><b>Réduction partielle (62,30 %) :</b> certains secteurs (soins de santé, enseignement, sport, culture, refuges pour animaux, archives) peuvent bénéficier, sous conditions, d'une base taxable ramenée à 37,70 %.</li>
  <li><b>Échéance Légale :</b> Déclaration à souscrire annuellement avant le 31 mars sur le portail Myminfin (SPF Finances).</li>
</ul>
""",
        "nl": """
<h3><b>Rechtspersonenbelasting (RPB) en Taks op het Vermogen</b></h3>
<p>Elke in België gevestigde VZW is onderworpen aan de jaarlijkse aangifte in de rechtspersonenbelasting (RPB) en aan de jaarlijkse taks op het vermogen van de vereniging.</p>
<hr>
<h4><b>Drempels en Wettelijke Vrijstelling:</b></h4>
<ul>
  <li><b>Wettelijke Vrijstellingsdrempel:</b> verkoopwaarde van de belastbare goederen op 1 januari kleiner dan of gelijk aan <b>50 000,00 €</b>. Onder deze drempel is er geen taks verschuldigd en moet er geen aangifte worden ingediend.</li>
  <li><b>Taksvoet (per schijf, indien het vermogen hoger is dan 50 000 €):</b>
    <ul>
      <li>Van 0 € tot 50 000 €: <b>0 %</b>.</li>
      <li>Van 50 000,01 € tot 250 000 €: <b>0,15 %</b> per jaar.</li>
      <li>Van 250 000,01 € tot 500 000 €: <b>0,30 %</b> per jaar.</li>
      <li>Boven 500 000 €: <b>0,45 %</b> per jaar.</li>
    </ul>
  </li>
  <li><b>Gedeeltelijke vermindering (62,30 %):</b> bepaalde sectoren (gezondheidszorg, onderwijs, sport, cultuur, dierenasielen, archieven) kunnen onder voorwaarden genieten van een belastbare basis die wordt teruggebracht tot 37,70 %.</li>
  <li><b>Wettelijke Termijn:</b> Jaarlijks in te dienen aangifte vóór 31 maart via het portaal Myminfin (FOD Financiën).</li>
</ul>
""",
        "de": """
<h3><b>Steuer der Juristischen Personen (IPM) und Vermögenssteuer</b></h3>
<p>Jede in Belgien ansässige WBO unterliegt der jährlichen Erklärung zur Steuer der juristischen Personen (IPM) und der jährlichen Steuer auf das Vermögen der Vereinigung.</p>
<hr>
<h4><b>Schwellen und Gesetzliche Befreiung:</b></h4>
<ul>
  <li><b>Gesetzliche Befreiungsschwelle:</b> Verkehrswert der steuerpflichtigen Güter am 1. Januar kleiner oder gleich <b>50 000,00 €</b>. Unterhalb dieser Schwelle ist keine Steuer geschuldet und keine Erklärung einzureichen.</li>
  <li><b>Steuersatz (gestaffelt, bei Vermögen über 50 000 €):</b>
    <ul>
      <li>Von 0 € bis 50 000 €: <b>0 %</b>.</li>
      <li>Von 50 000,01 € bis 250 000 €: <b>0,15 %</b> pro Jahr.</li>
      <li>Von 250 000,01 € bis 500 000 €: <b>0,30 %</b> pro Jahr.</li>
      <li>Über 500 000 €: <b>0,45 %</b> pro Jahr.</li>
    </ul>
  </li>
  <li><b>Teilweise Ermäßigung (62,30 %):</b> bestimmte Bereiche (Gesundheitswesen, Unterricht, Sport, Kultur, Tierheime, Archive) können unter Bedingungen eine auf 37,70 % reduzierte Besteuerungsgrundlage erhalten.</li>
  <li><b>Gesetzliche Frist:</b> Jährlich abzugebende Erklärung vor dem 31. März über das Portal Myminfin (FÖD Finanzen).</li>
</ul>
""",
        "en": """
<h3><b>Legal Entities Income Tax (IPM) and Patrimony Tax</b></h3>
<p>Every resident Belgian NPO must file the annual Legal Entities Income Tax (IPM) return and is subject to the annual tax on the association's assets.</p>
<hr>
<h4><b>Thresholds and Legal Exemption:</b></h4>
<ul>
  <li><b>Legal Exemption Threshold:</b> market value of the taxable assets on 1 January lower than or equal to <b>50,000.00 €</b>. Below this threshold, no tax is due and no return has to be filed.</li>
  <li><b>Tax Rate (by bracket, if patrimony exceeds 50,000 €):</b>
    <ul>
      <li>From 0 € to 50,000 €: <b>0 %</b>.</li>
      <li>From 50,000.01 € to 250,000 €: <b>0.15 %</b> per year.</li>
      <li>From 250,000.01 € to 500,000 €: <b>0.30 %</b> per year.</li>
      <li>Above 500,000 €: <b>0.45 %</b> per year.</li>
    </ul>
  </li>
  <li><b>Partial reduction (62.30 %):</b> certain sectors (healthcare, education, sport, culture, animal shelters, archives) may, under conditions, have their taxable base reduced to 37.70 %.</li>
  <li><b>Legal Deadline:</b> Return to be filed annually before 31 March on the Myminfin portal (FPS Finance).</li>
</ul>
""",
    },
    # Help center — UBO / Belgian Official Gazette
    "help_title_ubo": {
        "fr": "Registre UBO et Publication au Moniteur Belge",
        "nl": "UBO-register en Publicatie in het Belgisch Staatsblad",
        "de": "UBO-Register und Veröffentlichung im Belgischen Staatsblatt",
        "en": "UBO Register and Publication in the Belgian Official Gazette",
    },
    "help_content_ubo": {
        "fr": """
<h3><b>Formalités Légales : Registre UBO et Moniteur Belge</b></h3>
<p>Chaque changement dans l'administration ou la gouvernance d'une ASBL impose des démarches obligatoires auprès des autorités belges.</p>
<hr>
<h4><b>1. Registre UBO (Bénéficiaires Effectifs) :</b></h4>
<ul>
  <li>Toute ASBL doit encoder ses administrateurs et membres effectifs clés sur le registre UBO (SPF Finances).</li>
  <li><b>Confirmation Annuelle :</b> Confirmation obligatoire au moins une fois par an (avant le 31 décembre) sur Myminfin, même en l'absence de changement.</li>
  <li><b>Modification sous 30 jours :</b> Tout remplacement d'administrateur doit être mis à jour dans les 30 jours.</li>
</ul>
<h4><b>2. Publications au Moniteur Belge (dépôt électronique JustAct) :</b></h4>
<ul>
  <li>Toute modification de statuts, changement d'administrateur ou transfert de siège social se dépose en ligne sur la plateforme <b>JustAct</b> (https://justact-ctz.just.fgov.be/justact/). Aucun formulaire papier n'est nécessaire.</li>
  <li>Seul le dépôt des comptes annuels se fait encore auprès du greffe du Tribunal de l'Entreprise.</li>
</ul>
""",
        "nl": """
<h3><b>Wettelijke Formaliteiten: UBO-register en Belgisch Staatsblad</b></h3>
<p>Elke wijziging in het bestuur of de governance van een VZW brengt verplichte stappen met zich mee bij de Belgische overheid.</p>
<hr>
<h4><b>1. UBO-register (Uiteindelijke Begunstigden):</b></h4>
<ul>
  <li>Elke VZW moet haar bestuurders en belangrijkste effectieve leden registreren in het UBO-register (FOD Financiën).</li>
  <li><b>Jaarlijkse Bevestiging:</b> Verplichte bevestiging minstens één keer per jaar (vóór 31 december) via Myminfin, ook als er niets gewijzigd is.</li>
  <li><b>Wijziging binnen 30 dagen:</b> Elke vervanging van een bestuurder moet binnen 30 dagen worden bijgewerkt.</li>
</ul>
<h4><b>2. Publicaties in het Belgisch Staatsblad (elektronische neerlegging via JustAct):</b></h4>
<ul>
  <li>Elke statutenwijziging, bestuurderswissel of verplaatsing van de maatschappelijke zetel wordt online neergelegd via het platform <b>JustAct</b> (https://justact-ctz.just.fgov.be/justact/). Er is geen papieren formulier meer nodig.</li>
  <li>Enkel de neerlegging van de jaarrekening gebeurt nog bij de griffie van de Ondernemingsrechtbank.</li>
</ul>
""",
        "de": """
<h3><b>Gesetzliche Formalitäten: UBO-Register und Belgisches Staatsblatt</b></h3>
<p>Jede Änderung in der Verwaltung oder Governance einer WBO zieht verpflichtende Schritte bei den belgischen Behörden nach sich.</p>
<hr>
<h4><b>1. UBO-Register (Wirtschaftliche Eigentümer):</b></h4>
<ul>
  <li>Jede WBO muss ihre Verwalter und wichtigsten effektiven Mitglieder im UBO-Register (FÖD Finanzen) erfassen.</li>
  <li><b>Jährliche Bestätigung:</b> Pflichtbestätigung mindestens einmal pro Jahr (vor dem 31. Dezember) über Myminfin, auch wenn sich nichts geändert hat.</li>
  <li><b>Änderung innerhalb von 30 Tagen:</b> Jeder Wechsel eines Verwalters muss innerhalb von 30 Tagen aktualisiert werden.</li>
</ul>
<h4><b>2. Veröffentlichungen im Belgischen Staatsblatt (elektronische Einreichung über JustAct):</b></h4>
<ul>
  <li>Jede Satzungsänderung, jeder Verwalterwechsel oder jede Verlegung des Gesellschaftssitzes wird online über die Plattform <b>JustAct</b> eingereicht (https://justact-ctz.just.fgov.be/justact/). Ein Papierformular ist nicht mehr nötig.</li>
  <li>Nur die Hinterlegung des Jahresabschlusses erfolgt weiterhin bei der Kanzlei des Unternehmensgerichts.</li>
</ul>
""",
        "en": """
<h3><b>Legal Formalities: UBO Register and Belgian Official Gazette</b></h3>
<p>Every change in the administration or governance of an NPO requires mandatory steps with the Belgian authorities.</p>
<hr>
<h4><b>1. UBO Register (Ultimate Beneficial Owners):</b></h4>
<ul>
  <li>Every NPO must record its directors and key effective members in the UBO register (FPS Finance).</li>
  <li><b>Annual Confirmation:</b> Mandatory confirmation at least once a year (before 31 December) on Myminfin, even if nothing has changed.</li>
  <li><b>Update within 30 days:</b> Any replacement of a director must be updated within 30 days.</li>
</ul>
<h4><b>2. Publications in the Belgian Official Gazette (electronic filing via JustAct):</b></h4>
<ul>
  <li>Any amendment of the articles of association, change of director or transfer of the registered office is filed online on the <b>JustAct</b> platform (https://justact-ctz.just.fgov.be/justact/). No paper form is needed.</li>
  <li>Only the filing of the annual accounts is still done with the registry of the Enterprise Court.</li>
</ul>
""",
    },
    # Help center — Volunteers
    "help_title_volontaires": {
        "fr": "Défraiements et Indemnités des Volontaires",
        "nl": "Onkostenvergoedingen van Vrijwilligers",
        "de": "Aufwandsentschädigungen der Freiwilligen",
        "en": "Volunteer Expense Allowances",
    },
    "help_content_volontaires": {
        "fr": """
<h3><b>Plafonds Légaux des Défraiements Forfaitaires de Volontaires</b></h3>
<p>Les ASBL peuvent indemniser forfaitairement leurs volontaires bénévoles sans cotisations sociales ONSS ni précompte professionnel, à condition de respecter strictement les plafonds réglementaires.</p>
<hr>
<h4><b>Plafonds Applicables pour l'Exercice en Cours :</b></h4>
<ul>
  <li><b>Plafond Journalier :</b> Maximum <b>41,48 € / jour</b> par volontaire.</li>
  <li><b>Plafond Annuel Global :</b> Maximum <b>1 659,29 € / an</b> par volontaire (toutes associations confondues).</li>
  <li><b>Registre Obligatoire :</b> L'ASBL doit tenir la liste nominative des volontaires défrayés avec les dates et montants versés.</li>
</ul>
<p><i><b>Attention :</b> tout dépassement entraîne la soumission de la TOTALITÉ des défraiements aux cotisations sociales ONSS et à l'impôt !</i></p>
""",
        "nl": """
<h3><b>Wettelijke Plafonds voor Forfaitaire Onkostenvergoedingen van Vrijwilligers</b></h3>
<p>VZW's kunnen hun vrijwilligers forfaitair vergoeden zonder RSZ-bijdragen of bedrijfsvoorheffing, op voorwaarde dat de wettelijke plafonds strikt worden nageleefd.</p>
<hr>
<h4><b>Geldende Plafonds voor het Lopende Boekjaar:</b></h4>
<ul>
  <li><b>Dagplafond:</b> Maximum <b>41,48 € / dag</b> per vrijwilliger.</li>
  <li><b>Globaal Jaarplafond:</b> Maximum <b>1 659,29 € / jaar</b> per vrijwilliger (alle verenigingen samen).</li>
  <li><b>Verplicht Register:</b> De VZW moet de naamlijst bijhouden van de vergoede vrijwilligers met de data en de uitbetaalde bedragen.</li>
</ul>
<p><i><b>Opgelet:</b> bij elke overschrijding wordt het VOLLEDIGE bedrag van de vergoedingen onderworpen aan RSZ-bijdragen en belasting!</i></p>
""",
        "de": """
<h3><b>Gesetzliche Obergrenzen für Pauschale Aufwandsentschädigungen von Freiwilligen</b></h3>
<p>WBO können ihre ehrenamtlichen Freiwilligen pauschal entschädigen, ohne Sozialbeiträge (ONSS) und ohne Berufssteuervorabzug, sofern die gesetzlichen Obergrenzen strikt eingehalten werden.</p>
<hr>
<h4><b>Geltende Obergrenzen für das Laufende Geschäftsjahr:</b></h4>
<ul>
  <li><b>Tagesobergrenze:</b> Höchstens <b>41,48 € / Tag</b> pro Freiwilligem.</li>
  <li><b>Gesamte Jahresobergrenze:</b> Höchstens <b>1 659,29 € / Jahr</b> pro Freiwilligem (alle Vereinigungen zusammen).</li>
  <li><b>Pflichtregister:</b> Die WBO muss die namentliche Liste der entschädigten Freiwilligen mit den Daten und ausgezahlten Beträgen führen.</li>
</ul>
<p><i><b>Achtung:</b> Jede Überschreitung führt dazu, dass die GESAMTEN Entschädigungen den Sozialbeiträgen (ONSS) und der Steuer unterworfen werden!</i></p>
""",
        "en": """
<h3><b>Legal Ceilings for Flat-Rate Volunteer Expense Allowances</b></h3>
<p>NPOs may pay their volunteers a flat-rate allowance without ONSS social security contributions or withholding tax, provided the regulatory ceilings are strictly respected.</p>
<hr>
<h4><b>Ceilings Applicable to the Current Fiscal Year:</b></h4>
<ul>
  <li><b>Daily Ceiling:</b> Maximum <b>41.48 € / day</b> per volunteer.</li>
  <li><b>Overall Annual Ceiling:</b> Maximum <b>1,659.29 € / year</b> per volunteer (all associations combined).</li>
  <li><b>Mandatory Register:</b> The NPO must keep the named list of reimbursed volunteers with the dates and amounts paid.</li>
</ul>
<p><i><b>Warning:</b> any excess subjects the ENTIRE allowances to ONSS social security contributions and income tax!</i></p>
""",
    },
    # Help center — .asbel fiscal years
    "help_title_exercices": {
        "fr": "Gestion des Exercices Comptables (.asbel)",
        "nl": "Beheer van de Boekjaren (.asbel)",
        "de": "Verwaltung der Geschäftsjahre (.asbel)",
        "en": "Fiscal Year Management (.asbel)",
    },
    "help_content_exercices": {
        "fr": """
<h3><b>Fonctionnement des Conteneurs d'Exercice .asbel</b></h3>
<p>Chaque année comptable d'une ASBL fait l'objet d'un fichier conteneur autonome d'extension <b>.asbel</b>.</p>
<hr>
<h4><b>Fonctionnalités Principales :</b></h4>
<ul>
  <li><b>Archivage Autonome :</b> Le conteneur regroupe les écritures du journal, les fiches membres, les modèles CSV, la configuration et les pièces justificatives numérisées.</li>
  <li><b>Enregistrer et Exporter :</b> Le menu <b>Fichier</b> regroupe Nouveau, Ouvrir, <b>Enregistrer</b> (Ctrl+S, dans le conteneur actuel) et <b>Exporter</b> (sous un autre nom ou à un autre emplacement). L'exercice est aussi enregistré automatiquement à la fermeture de l'application.</li>
  <li><b>Gel d'Exercice (Lecture seule) :</b> Lorsque les comptes annuels sont approuvés en Assemblée Générale, geler l'exercice (menu <b>Fichier</b>) empêche toute modification accidentelle des écritures.</li>
  <li><b>Report à Nouveau Automatique :</b> Lors de la création de l'exercice N+1, l'assistant calcule automatiquement les soldes de clôture de banque et de caisse pour les reporter au 1er janvier.</li>
  <li><b>Fichier nomade (.pasbel) :</b> version allégée du conteneur, limitée aux campagnes et au comptoir, à transporter sur un autre appareil puis à fusionner dans l'exercice (voir les modules Campagnes et Comptoir). Il n'est pas chiffré.</li>
</ul>
""",
        "nl": """
<h3><b>Werking van de .asbel-Boekjaarcontainers</b></h3>
<p>Elk boekjaar van een VZW wordt opgeslagen in een zelfstandig containerbestand met de extensie <b>.asbel</b>.</p>
<hr>
<h4><b>Belangrijkste Functies:</b></h4>
<ul>
  <li><b>Zelfstandige Archivering:</b> De container bevat de inschrijvingen van het dagboek, de ledenfiches, de CSV-sjablonen, de configuratie en de gescande bewijsstukken.</li>
  <li><b>Opslaan en Exporteren:</b> Het menu <b>Bestand</b> bundelt Nieuw, Openen, <b>Opslaan</b> (Ctrl+S, in de huidige container) en <b>Exporteren</b> (onder een andere naam of op een andere locatie). Het boekjaar wordt ook automatisch opgeslagen wanneer de applicatie wordt gesloten.</li>
  <li><b>Boekjaar Bevriezen (Alleen-lezen):</b> Zodra de jaarrekening door de Algemene Vergadering is goedgekeurd, voorkomt het bevriezen van het boekjaar (menu <b>Bestand</b>) elke onbedoelde wijziging van de inschrijvingen.</li>
  <li><b>Automatische Overdracht:</b> Bij het aanmaken van boekjaar N+1 berekent de wizard automatisch de eindsaldi van bank en kas om ze over te dragen naar 1 januari.</li>
  <li><b>Nomadisch bestand (.pasbel):</b> afgeslankte versie van de container, beperkt tot de campagnes en de kassa, om op een ander toestel mee te nemen en daarna in het boekjaar samen te voegen (zie de modules Campagnes en Kassa). Het is niet versleuteld.</li>
</ul>
""",
        "de": """
<h3><b>Funktionsweise der .asbel-Geschäftsjahrcontainer</b></h3>
<p>Jedes Geschäftsjahr einer WBO wird in einer eigenständigen Containerdatei mit der Endung <b>.asbel</b> gespeichert.</p>
<hr>
<h4><b>Hauptfunktionen:</b></h4>
<ul>
  <li><b>Eigenständige Archivierung:</b> Der Container enthält die Journaleinträge, die Mitgliederkarten, die CSV-Vorlagen, die Konfiguration und die eingescannten Belege.</li>
  <li><b>Speichern und Exportieren:</b> Das Menü <b>Datei</b> bündelt Neu, Öffnen, <b>Speichern</b> (Strg+S, im aktuellen Container) und <b>Exportieren</b> (unter anderem Namen oder an einem anderen Ort). Das Geschäftsjahr wird beim Schließen der Anwendung außerdem automatisch gespeichert.</li>
  <li><b>Geschäftsjahr Einfrieren (Nur Lesen):</b> Sobald der Jahresabschluss von der Hauptversammlung genehmigt wurde, verhindert das Einfrieren des Geschäftsjahres (Menü <b>Datei</b>) jede versehentliche Änderung der Einträge.</li>
  <li><b>Automatischer Saldovortrag:</b> Beim Anlegen des Geschäftsjahres N+1 berechnet der Assistent automatisch die Schlusssalden von Bank und Kasse und überträgt sie auf den 1. Januar.</li>
  <li><b>Nomadendatei (.pasbel):</b> abgespeckte Version des Containers, beschränkt auf Aktionen und Kasse, die auf ein anderes Gerät mitgenommen und danach in das Geschäftsjahr zusammengeführt wird (siehe die Module Aktionen und Kasse). Sie ist nicht verschlüsselt.</li>
</ul>
""",
        "en": """
<h3><b>How the .asbel Fiscal Year Containers Work</b></h3>
<p>Each accounting year of an NPO is stored in a standalone container file with the <b>.asbel</b> extension.</p>
<hr>
<h4><b>Main Features:</b></h4>
<ul>
  <li><b>Standalone Archiving:</b> The container gathers the journal entries, member records, CSV templates, configuration and scanned supporting documents.</li>
  <li><b>Save and Export:</b> The <b>File</b> menu gathers New, Open, <b>Save</b> (Ctrl+S, in the current container) and <b>Export</b> (under another name or to another location). The fiscal year is also saved automatically when the application is closed.</li>
  <li><b>Fiscal Year Freeze (Read-only):</b> Once the annual accounts are approved by the General Assembly, freezing the fiscal year (<b>File</b> menu) prevents any accidental modification of the entries.</li>
  <li><b>Automatic Carry-over:</b> When creating fiscal year N+1, the wizard automatically calculates the closing balances of bank and cash and carries them over to 1 January.</li>
  <li><b>Nomad file (.pasbel):</b> a lightweight version of the container, limited to the campaigns and the counter, to carry to another device and then merge into the fiscal year (see the Campaigns and Counter modules). It is not encrypted.</li>
</ul>
""",
    },
    # Keyboard shortcuts (ShortcutManager) — dialog
    "sc_dialog_title": {"fr": "Raccourcis Clavier d'ASB€L", "nl": "Sneltoetsen van ASB€L", "de": "Tastaturkürzel von ASB€L", "en": "ASB€L Keyboard Shortcuts"},
    "sc_header": {
        "fr": "Raccourcis Clavier Officiels d'ASB€L",
        "nl": "Officiële Sneltoetsen van ASB€L",
        "de": "Offizielle Tastaturkürzel von ASB€L",
        "en": "Official ASB€L Keyboard Shortcuts",
    },
    "sc_subtitle": {
        "fr": "Naviguez encore plus rapidement au clavier dans l'ensemble des modules d'ASB€L.",
        "nl": "Navigeer nog sneller met het toetsenbord door alle modules van ASB€L.",
        "de": "Navigieren Sie noch schneller per Tastatur durch alle Module von ASB€L.",
        "en": "Navigate even faster with the keyboard across all ASB€L modules.",
    },
    "sc_col_keys": {"fr": "Combinaisons de touches", "nl": "Toetsencombinaties", "de": "Tastenkombinationen", "en": "Key Combinations"},
    "sc_col_action": {"fr": "Action / Fonctionnalité", "nl": "Actie / Functie", "de": "Aktion / Funktion", "en": "Action / Feature"},
    "sc_col_category": {"fr": "Catégorie", "nl": "Categorie", "de": "Kategorie", "en": "Category"},
    "sc_empty": {
        "fr": "Aucun raccourci enregistré actuellement.",
        "nl": "Momenteel geen sneltoetsen geregistreerd.",
        "de": "Derzeit sind keine Tastaturkürzel registriert.",
        "en": "No shortcuts currently registered.",
    },
    # Keyboard shortcuts — categories
    "sc_cat_exercise": {"fr": "Exercice Comptable", "nl": "Boekjaar", "de": "Geschäftsjahr", "en": "Fiscal Year"},
    "sc_cat_navigation": {"fr": "Navigation Modules", "nl": "Modulenavigatie", "de": "Modulnavigation", "en": "Module Navigation"},
    "sc_cat_quick": {"fr": "Actions Rapides", "nl": "Snelle Acties", "de": "Schnellaktionen", "en": "Quick Actions"},
    "sc_cat_help": {"fr": "Aide", "nl": "Hulp", "de": "Hilfe", "en": "Help"},
    "sc_cat_general": {"fr": "Général", "nl": "Algemeen", "de": "Allgemein", "en": "General"},
    # Keyboard shortcuts — descriptions
    "sc_desc_new_exercise": {
        "fr": "Créer un nouvel exercice comptable (.asbel)",
        "nl": "Een nieuw boekjaar aanmaken (.asbel)",
        "de": "Ein neues Geschäftsjahr anlegen (.asbel)",
        "en": "Create a new fiscal year (.asbel)",
    },
    "sc_desc_open_exercise": {
        "fr": "Ouvrir un conteneur d'exercice (.asbel)",
        "nl": "Een boekjaarcontainer openen (.asbel)",
        "de": "Einen Geschäftsjahrcontainer öffnen (.asbel)",
        "en": "Open a fiscal year container (.asbel)",
    },
    "sc_desc_save_exercise": {
        "fr": "Enregistrer l'exercice comptable (.asbel)",
        "nl": "Het boekjaar opslaan (.asbel)",
        "de": "Das Geschäftsjahr speichern (.asbel)",
        "en": "Save the fiscal year (.asbel)",
    },
    "sc_desc_switch_module": {
        "fr": "Basculer vers le module '{module}'",
        "nl": "Overschakelen naar module '{module}'",
        "de": "Zum Modul '{module}' wechseln",
        "en": "Switch to the '{module}' module",
    },
    "sc_desc_new_item": {
        "fr": "Créer/Encoder un nouvel élément dans la vue active",
        "nl": "Een nieuw item aanmaken in de actieve weergave",
        "de": "Ein neues Element in der aktiven Ansicht anlegen",
        "en": "Create / enter a new item in the active view",
    },
    "sc_desc_search": {
        "fr": "Rechercher et filtrer dans la vue active / Livre-Journal",
        "nl": "Zoeken en filteren in de actieve weergave / Dagboek",
        "de": "In der aktiven Ansicht / im Journal suchen und filtern",
        "en": "Search and filter in the active view / Journal",
    },
    "sc_desc_help_guide": {
        "fr": "Ouvrir le guide d'aide et les fiches réglementaires",
        "nl": "De helpgids en de regelgevingsfiches openen",
        "de": "Den Hilfeleitfaden und die Rechtsleitfäden öffnen",
        "en": "Open the help guide and the regulatory sheets",
    },
    # Main window
    "mw_window_title": {
        "fr": "ASB€L — Comptabilité et Gestion simplifiée des Nano-{acronym}",
        "nl": "ASB€L — Boekhouding en vereenvoudigd beheer voor Nano-{acronym}'s",
        "de": "ASB€L — Buchhaltung und vereinfachte Verwaltung für Nano-{acronym}",
        "en": "ASB€L — Accounting and Simplified Management for Nano-{acronym}s",
    },
    "mw_credit": {
        "fr": "Conception : Hervé Mathy",
        "nl": "Ontwerp: Hervé Mathy",
        "de": "Konzeption: Hervé Mathy",
        "en": "Design: Hervé Mathy",
    },
    "mw_new_tooltip": {
        "fr": "Créer un nouvel exercice comptable annuel (.asbel)",
        "nl": "Een nieuw jaarlijks boekjaar aanmaken (.asbel)",
        "de": "Ein neues Geschäftsjahr anlegen (.asbel)",
        "en": "Create a new annual fiscal year (.asbel)",
    },
    "mw_open_tooltip": {
        "fr": "Ouvrir et désarchiver un fichier d'exercice (.asbel)",
        "nl": "Een boekjaarbestand openen en uitpakken (.asbel)",
        "de": "Eine Geschäftsjahresdatei öffnen und entpacken (.asbel)",
        "en": "Open and unpack a fiscal year file (.asbel)",
    },
    "mw_save_tooltip": {
        "fr": "Enregistrer l'exercice en cours dans son conteneur .asbel (Ctrl+S)",
        "nl": "Het lopende boekjaar opslaan in zijn .asbel-container (Ctrl+S)",
        "de": "Das laufende Geschäftsjahr in seinem .asbel-Container speichern (Strg+S)",
        "en": "Save the current fiscal year in its .asbel container (Ctrl+S)",
    },
    "mw_export_tooltip": {
        "fr": "Exporter l'exercice sous un autre nom ou à un autre emplacement (.asbel)",
        "nl": "Het boekjaar onder een andere naam of op een andere locatie exporteren (.asbel)",
        "de": "Das Geschäftsjahr unter anderem Namen oder an einem anderen Ort exportieren (.asbel)",
        "en": "Export the fiscal year under another name or to another location (.asbel)",
    },
    "mw_export_title": {
        "fr": "Exporter l'exercice comptable sous (.asbel)",
        "nl": "Het boekjaar exporteren als (.asbel)",
        "de": "Das Geschäftsjahr exportieren unter (.asbel)",
        "en": "Export the fiscal year as (.asbel)",
    },
    "mw_file_button": {"fr": "Fichier", "nl": "Bestand", "de": "Datei", "en": "File"},
    "help_title_licences": {"fr": "Licences", "nl": "Licenties", "de": "Lizenzen", "en": "Licenses"},
    "help_content_licences": {
        "fr": (
            "<h3>ASB€L</h3>"
            "<p>ASB€L est un logiciel libre distribué sous licence GNU GPL version 3 ou ultérieure. "
            "Il fonctionne entièrement hors ligne.</p>"
            "<h3>Bibliothèques utilisées</h3>"
            "<ul><li>PySide6 et Qt : LGPL v3</li><li>ReportLab : BSD 3-Clause</li><li>pypdf : BSD 3-Clause</li>"
            "<li>openpyxl : MIT</li><li>Pillow : MIT-CMU (HPND)</li><li>cryptography : Apache 2.0 ou BSD 3-Clause</li></ul>"
            "<h3>Polices et icônes</h3>"
            "<ul><li>Andika : SIL Open Font License 1.1</li><li>Hack : licence MIT</li><li>Lucide : licence ISC</li></ul>"
            "<p>Le détail figure dans le fichier THIRD_PARTY_LICENSES.md fourni avec le logiciel.</p>"
        ),
        "nl": (
            "<h3>ASB€L</h3>"
            "<p>ASB€L is vrije software onder de GNU GPL-licentie versie 3 of hoger. "
            "Het werkt volledig offline.</p>"
            "<h3>Gebruikte bibliotheken</h3>"
            "<ul><li>PySide6 en Qt: LGPL v3</li><li>ReportLab: BSD 3-Clause</li><li>pypdf: BSD 3-Clause</li>"
            "<li>openpyxl: MIT</li><li>Pillow: MIT-CMU (HPND)</li><li>cryptography: Apache 2.0 of BSD 3-Clause</li></ul>"
            "<h3>Lettertypen en pictogrammen</h3>"
            "<ul><li>Andika: SIL Open Font License 1.1</li><li>Hack: MIT-licentie</li><li>Lucide: ISC-licentie</li></ul>"
            "<p>De details staan in het bestand THIRD_PARTY_LICENSES.md dat met de software wordt geleverd.</p>"
        ),
        "de": (
            "<h3>ASB€L</h3>"
            "<p>ASB€L ist freie Software unter der GNU GPL Version 3 oder höher. "
            "Es arbeitet vollständig offline.</p>"
            "<h3>Verwendete Bibliotheken</h3>"
            "<ul><li>PySide6 und Qt: LGPL v3</li><li>ReportLab: BSD 3-Clause</li><li>pypdf: BSD 3-Clause</li>"
            "<li>openpyxl: MIT</li><li>Pillow: MIT-CMU (HPND)</li><li>cryptography: Apache 2.0 oder BSD 3-Clause</li></ul>"
            "<h3>Schriftarten und Symbole</h3>"
            "<ul><li>Andika: SIL Open Font License 1.1</li><li>Hack: MIT-Lizenz</li><li>Lucide: ISC-Lizenz</li></ul>"
            "<p>Einzelheiten stehen in der mitgelieferten Datei THIRD_PARTY_LICENSES.md.</p>"
        ),
        "en": (
            "<h3>ASB€L</h3>"
            "<p>ASB€L is free software released under the GNU GPL version 3 or later. "
            "It works entirely offline.</p>"
            "<h3>Libraries used</h3>"
            "<ul><li>PySide6 and Qt: LGPL v3</li><li>ReportLab: BSD 3-Clause</li><li>pypdf: BSD 3-Clause</li>"
            "<li>openpyxl: MIT</li><li>Pillow: MIT-CMU (HPND)</li><li>cryptography: Apache 2.0 or BSD 3-Clause</li></ul>"
            "<h3>Fonts and icons</h3>"
            "<ul><li>Andika: SIL Open Font License 1.1</li><li>Hack: MIT license</li><li>Lucide: ISC license</li></ul>"
            "<p>Details are in the THIRD_PARTY_LICENSES.md file shipped with the software.</p>"
        ),
    },
    "mw_file_tooltip": {
        "fr": "Créer, ouvrir, enregistrer ou exporter un exercice, et le geler ou dégeler",
        "nl": "Een boekjaar aanmaken, openen, opslaan of exporteren, en bevriezen of ontdooien",
        "de": "Ein Geschäftsjahr anlegen, öffnen, speichern oder exportieren sowie einfrieren oder auftauen",
        "en": "Create, open, save or export a fiscal year, and freeze or unfreeze it",
    },
    "mw_saved_status": {
        "fr": "Exercice {year} enregistré dans {file}",
        "nl": "Boekjaar {year} opgeslagen in {file}",
        "de": "Geschäftsjahr {year} gespeichert in {file}",
        "en": "Fiscal year {year} saved to {file}",
    },
    "mw_identity_tooltip": {
        "fr": "Consulter et modifier le nom, le BCE et l'IBAN de l'association pour l'exercice actif",
        "nl": "De naam, het KBO-nummer en het IBAN van de vereniging voor het actieve boekjaar raadplegen en wijzigen",
        "de": "Name, ZDU-Nummer und IBAN der Vereinigung für das aktive Geschäftsjahr einsehen und ändern",
        "en": "View and edit the name, CBE number and IBAN of the association for the active fiscal year",
    },
    "mw_help_tooltip": {
        "fr": "Afficher le récapitulatif des raccourcis clavier et l'aide rapide (F1 ou Ctrl+H)",
        "nl": "Het overzicht van de sneltoetsen en de snelle hulp tonen (F1 of Ctrl+H)",
        "de": "Die Übersicht der Tastaturkürzel und die Schnellhilfe anzeigen (F1 oder Strg+H)",
        "en": "Show the keyboard shortcuts summary and the quick help (F1 or Ctrl+H)",
    },
    "mw_freeze_tooltip": {
        "fr": "Clôturer ou geler l'exercice actif pour empêcher les modifications",
        "nl": "Het actieve boekjaar afsluiten of bevriezen om wijzigingen te voorkomen",
        "de": "Das aktive Geschäftsjahr abschließen oder einfrieren, um Änderungen zu verhindern",
        "en": "Close or freeze the active fiscal year to prevent changes",
    },
    "mw_active_button": {
        "fr": "Exercice actif",
        "nl": "Boekjaar actief",
        "de": "Jahr aktiv",
        "en": "Fiscal year active",
    },
    "mw_frozen_button": {
        "fr": "Exercice gelé",
        "nl": "Boekjaar bevroren",
        "de": "Jahr eingefroren",
        "en": "Fiscal year frozen",
    },
    "mw_status_frozen": {"fr": "GELÉ", "nl": "BEVROREN", "de": "EINGEFROREN", "en": "FROZEN"},
    "mw_status_unfrozen": {"fr": "DÉGELÉ", "nl": "ONTDOOID", "de": "AUFGETAUT", "en": "UNFROZEN"},
    "mw_no_container": {
        "fr": "Aucun conteneur .asbel",
        "nl": "Geen .asbel-container",
        "de": "Kein .asbel-Container",
        "en": "No .asbel container",
    },
    "mw_not_loaded": {"fr": "Non chargé", "nl": "Niet geladen", "de": "Nicht geladen", "en": "Not loaded"},
    "mw_label_year": {
        "fr": "Exercice actif :",
        "nl": "Actief boekjaar:",
        "de": "Aktives Geschäftsjahr:",
        "en": "Active fiscal year:",
    },
    "mw_label_file": {"fr": "Fichier :", "nl": "Bestand:", "de": "Datei:", "en": "File:"},
    "mw_label_status": {"fr": "Statut :", "nl": "Status:", "de": "Status:", "en": "Status:"},
    "mw_open_failed": {
        "fr": "Erreur lors de l'ouverture du conteneur :<br>{error}",
        "nl": "Fout bij het openen van de container:<br>{error}",
        "de": "Fehler beim Öffnen des Containers:<br>{error}",
        "en": "Error while opening the container:<br>{error}",
    },
    "mw_loaded_title": {
        "fr": "Exercice chargé",
        "nl": "Boekjaar geladen",
        "de": "Geschäftsjahr geladen",
        "en": "Fiscal Year Loaded",
    },
    "mw_loaded": {
        "fr": "<b>Conteneur d'exercice chargé avec succès !</b><br><br><b>Année :</b> {year}<br><b>Fichier :</b> {file}",
        "nl": "<b>Boekjaarcontainer succesvol geladen!</b><br><br><b>Jaar:</b> {year}<br><b>Bestand:</b> {file}",
        "de": "<b>Geschäftsjahrcontainer erfolgreich geladen!</b><br><br><b>Jahr:</b> {year}<br><b>Datei:</b> {file}",
        "en": "<b>Fiscal year container loaded successfully!</b><br><br><b>Year:</b> {year}<br><b>File:</b> {file}",
    },
    "mw_saved_title": {
        "fr": "Enregistrement réussi",
        "nl": "Opslag geslaagd",
        "de": "Speichern erfolgreich",
        "en": "Save Successful",
    },
    "mw_saved": {
        "fr": "<b>Exercice {year} sauvegardé avec succès sous :</b><br>{file}",
        "nl": "<b>Boekjaar {year} succesvol opgeslagen onder:</b><br>{file}",
        "de": "<b>Geschäftsjahr {year} erfolgreich gespeichert unter:</b><br>{file}",
        "en": "<b>Fiscal year {year} saved successfully as:</b><br>{file}",
    },
    "mw_save_failed": {
        "fr": "Impossible d'enregistrer l'exercice : {error}",
        "nl": "Het boekjaar kon niet worden opgeslagen: {error}",
        "de": "Das Geschäftsjahr konnte nicht gespeichert werden: {error}",
        "en": "Unable to save the fiscal year: {error}",
    },
    "mw_freeze_title": {
        "fr": "Statut de l'exercice",
        "nl": "Status van het boekjaar",
        "de": "Status des Geschäftsjahres",
        "en": "Fiscal Year Status",
    },
    "mw_freeze_text": {
        "fr": "<b>Statut de l'exercice {year} :</b><br>{status}",
        "nl": "<b>Status van boekjaar {year}:</b><br>{status}",
        "de": "<b>Status des Geschäftsjahres {year}:</b><br>{status}",
        "en": "<b>Status of fiscal year {year}:</b><br>{status}",
    },
    "mw_frozen_long": {
        "fr": "GELÉ (lecture seule)",
        "nl": "BEVROREN (alleen-lezen)",
        "de": "EINGEFROREN (nur Lesen)",
        "en": "FROZEN (read-only)",
    },
    "mw_unfrozen_long": {
        "fr": "DÉGELÉ (modifications autorisées)",
        "nl": "ONTDOOID (wijzigingen toegestaan)",
        "de": "AUFGETAUT (Änderungen erlaubt)",
        "en": "UNFROZEN (changes allowed)",
    },
    # Default texts, written in the active language when the data is created
    "org_default_name": {"fr": "Votre ASBL", "nl": "Uw VZW", "de": "Ihre WBO", "en": "Your NPO"},
    "fw_default_description": {
        "fr": "Exercice comptable {year}",
        "nl": "Boekjaar {year}",
        "de": "Geschäftsjahr {year}",
        "en": "Fiscal year {year}",
    },
    "fw_default_filename": {
        "fr": "exercice_{year}.asbel",
        "nl": "boekjaar_{year}.asbel",
        "de": "geschaeftsjahr_{year}.asbel",
        "en": "fiscal_year_{year}.asbel",
    },
    "cp_default_participant": {
        "fr": "Participant {number}",
        "nl": "Deelnemer {number}",
        "de": "Teilnehmer {number}",
        "en": "Participant {number}",
    },
    "cp_default_product": {
        "fr": "Souscription Événement",
        "nl": "Inschrijving Evenement",
        "de": "Zeichnung Veranstaltung",
        "en": "Event subscription",
    },
    "cd_default_event": {
        "fr": "Bar / Buvette",
        "nl": "Bar / Drankstand",
        "de": "Bar / Getränkestand",
        "en": "Bar / Refreshment bar",
    },
    "cd_default_counter": {"fr": "Comptoir", "nl": "Kassa", "de": "Kasse", "en": "Counter"},
    "cd_float_detail": {
        "fr": "Fond de caisse initial — {event}",
        "nl": "Beginkasgeld — {event}",
        "de": "Anfangsbestand der Kasse — {event}",
        "en": "Initial cash float — {event}",
    },
    "cd_detail_tickets": {
        "fr": "Tickets / Buvette",
        "nl": "Tickets / Drankstand",
        "de": "Tickets / Getränkestand",
        "en": "Tickets / Refreshment bar",
    },
    "gov_default_location": {
        "fr": "Siège Social",
        "nl": "Maatschappelijke zetel",
        "de": "Gesellschaftssitz",
        "en": "Registered office",
    },
    # Content of the minutes PDF
    "gov_pdf_doc_title": {
        "fr": "PV {type} - {name}",
        "nl": "Notulen {type} - {name}",
        "de": "Protokoll {type} - {name}",
        "en": "Minutes {type} - {name}",
    },
    "gov_pdf_title": {
        "fr": "PROCÈS-VERBAL — {type}",
        "nl": "NOTULEN — {type}",
        "de": "PROTOKOLL — {type}",
        "en": "MINUTES — {type}",
    },
    "gov_pdf_header": {
        "fr": "BCE : {cbe} | Date séance : {date} | Lieu : {location}",
        "nl": "KBO: {cbe} | Datum zitting: {date} | Plaats: {location}",
        "de": "ZDU: {cbe} | Sitzungsdatum: {date} | Ort: {location}",
        "en": "CBE: {cbe} | Meeting date: {date} | Location: {location}",
    },
    "gov_pdf_attendance": {
        "fr": "1. Présences et Constatation du Quorum",
        "nl": "1. Aanwezigheden en Vaststelling van het Quorum",
        "de": "1. Anwesenheit und Feststellung der Beschlussfähigkeit",
        "en": "1. Attendance and Quorum Check",
    },
    "gov_pdf_members": {
        "fr": "Membres présents : {present}  |  Membres représentés : {represented}",
        "nl": "Aanwezige leden: {present}  |  Vertegenwoordigde leden: {represented}",
        "de": "Anwesende Mitglieder: {present}  |  Vertretene Mitglieder: {represented}",
        "en": "Members present: {present}  |  Members represented: {represented}",
    },
    "gov_pdf_body": {
        "fr": "Organe / Participants : {body}",
        "nl": "Orgaan / Deelnemers: {body}",
        "de": "Organ / Teilnehmer: {body}",
        "en": "Body / Participants: {body}",
    },
    "gov_pdf_registry": {
        "fr": "Statut publication Moniteur (JustAct) : {status}",
        "nl": "Publicatiestatus Staatsblad (JustAct): {status}",
        "de": "Veröffentlichungsstatus Staatsblatt (JustAct): {status}",
        "en": "Gazette publication status (JustAct): {status}",
    },
    "gov_pdf_resolutions": {
        "fr": "2. Résolutions Adoptées",
        "nl": "2. Goedgekeurde Besluiten",
        "de": "2. Angenommene Beschlüsse",
        "en": "2. Adopted Resolutions",
    },
    "gov_pdf_resolution": {
        "fr": "Résolution N°{number} : {title} ({status})",
        "nl": "Besluit nr. {number}: {title} ({status})",
        "de": "Beschluss Nr. {number}: {title} ({status})",
        "en": "Resolution No. {number}: {title} ({status})",
    },
    "gov_pdf_majority": {
        "fr": "Majorité : {majority}",
        "nl": "Meerderheid: {majority}",
        "de": "Mehrheit: {majority}",
        "en": "Majority: {majority}",
    },
    "gov_pdf_signatures": {
        "fr": "Signatures des Administrateurs / Scrutateurs :",
        "nl": "Handtekeningen van de Bestuurders / Stemopnemers:",
        "de": "Unterschriften der Verwalter / Stimmenzähler:",
        "en": "Signatures of the Directors / Scrutineers:",
    },
    "gov_pdf_for_bureau": {"fr": "Pour le Bureau :", "nl": "Voor het Bureau:", "de": "Für das Büro:", "en": "For the Bureau:"},
    "gov_pdf_for_assembly": {
        "fr": "Pour l'Assemblée :",
        "nl": "Voor de Vergadering:",
        "de": "Für die Versammlung:",
        "en": "For the Assembly:",
    },
    "gov_pdf_registry_to_file": {"fr": "À déposer", "nl": "Neer te leggen", "de": "Zu hinterlegen", "en": "To be filed"},
    "gov_pdf_registry_filed": {"fr": "Déposé", "nl": "Neergelegd", "de": "Hinterlegt", "en": "Filed"},
    "gov_pdf_registry_not_required": {
        "fr": "Non requis",
        "nl": "Niet vereist",
        "de": "Nicht erforderlich",
        "en": "Not required",
    },
    "gov_pdf_resolution_approved": {"fr": "Approuvée", "nl": "Goedgekeurd", "de": "Genehmigt", "en": "Approved"},
    "gov_pdf_resolution_rejected": {"fr": "Rejetée", "nl": "Verworpen", "de": "Abgelehnt", "en": "Rejected"},
    "gov_pdf_resolution_postponed": {"fr": "Reportée", "nl": "Uitgesteld", "de": "Vertagt", "en": "Postponed"},
    "gov_pdf_majority_unanimity": {
        "fr": "Unanimité",
        "nl": "Eenparigheid",
        "de": "Einstimmigkeit",
        "en": "Unanimity",
    },
    "gov_pdf_majority_simple": {
        "fr": "Majorité simple",
        "nl": "Gewone meerderheid",
        "de": "Einfache Mehrheit",
        "en": "Simple majority",
    },
    "gov_pdf_majority_two_thirds": {"fr": "Deux tiers", "nl": "Twee derde", "de": "Zwei Drittel", "en": "Two thirds"},
    # Messages returned by the order form exporter
    "of_csv_missing": {
        "fr": "Le fichier CSV est introuvable : {path}",
        "nl": "Het CSV-bestand is niet gevonden: {path}",
        "de": "Die CSV-Datei wurde nicht gefunden: {path}",
        "en": "The CSV file was not found: {path}",
    },
    "of_template_missing": {
        "fr": "Le modèle PDF de fond est introuvable : {path}",
        "nl": "Het PDF-achtergrondsjabloon is niet gevonden: {path}",
        "de": "Die PDF-Hintergrundvorlage wurde nicht gefunden: {path}",
        "en": "The background PDF template was not found: {path}",
    },
    "of_csv_empty": {
        "fr": "Le fichier CSV est vide ou son format n'est pas reconnu.",
        "nl": "Het CSV-bestand is leeg of het formaat wordt niet herkend.",
        "de": "Die CSV-Datei ist leer oder ihr Format wird nicht erkannt.",
        "en": "The CSV file is empty or its format is not recognized.",
    },
    "of_references_mismatch": {
        "fr": "Le nombre de références structurées ({references}) ne correspond pas au nombre de participants ({recipients}).",
        "nl": "Het aantal gestructureerde mededelingen ({references}) komt niet overeen met het aantal deelnemers ({recipients}).",
        "de": "Die Anzahl der strukturierten Mitteilungen ({references}) entspricht nicht der Anzahl der Teilnehmer ({recipients}).",
        "en": "The number of structured references ({references}) does not match the number of participants ({recipients}).",
    },
    "of_pypdf_missing": {
        "fr": "pypdf n'est pas installé ou le modèle n'est pas un fichier PDF.",
        "nl": "pypdf is niet geïnstalleerd of het sjabloon is geen PDF-bestand.",
        "de": "pypdf ist nicht installiert oder die Vorlage ist keine PDF-Datei.",
        "en": "pypdf is not installed or the template is not a PDF file.",
    },
    "of_done": {
        "fr": "Bons de commande générés avec succès ({count} participant(s), {pages} page(s) au total).",
        "nl": "Bestelbonnen succesvol gegenereerd ({count} deelnemer(s), {pages} pagina('s) in totaal).",
        "de": "Bestellscheine erfolgreich erstellt ({count} Teilnehmer, insgesamt {pages} Seite(n)).",
        "en": "Order forms generated successfully ({count} participant(s), {pages} page(s) in total).",
    },
    "of_failed": {
        "fr": "Impossible de traiter le modèle PDF ({detail}).",
        "nl": "Het PDF-sjabloon kan niet worden verwerkt ({detail}).",
        "de": "Die PDF-Vorlage kann nicht verarbeitet werden ({detail}).",
        "en": "Unable to process the PDF template ({detail}).",
    },
    # Texts printed on the back of the order forms
    "of_pay_title": {
        "fr": "VERSEMENT : Scannez ce code QR",
        "nl": "BETALING: Scan deze QR-code",
        "de": "ZAHLUNG: Scannen Sie diesen QR-Code",
        "en": "PAYMENT: Scan this QR code",
    },
    "of_pay_scan": {
        "fr": "avec votre application bancaire !",
        "nl": "met uw bankapplicatie!",
        "de": "mit Ihrer Banking-App!",
        "en": "with your banking app!",
    },
    "of_pay_warning": {
        "fr": "ATTENTION : Adaptez le montant à votre commande !",
        "nl": "OPGELET: Pas het bedrag aan uw bestelling aan!",
        "de": "ACHTUNG: Passen Sie den Betrag an Ihre Bestellung an!",
        "en": "WARNING: Adjust the amount to your order!",
    },
    "of_pay_account": {
        "fr": "Compte bancaire : {name} — {iban}",
        "nl": "Bankrekening: {name} — {iban}",
        "de": "Bankkonto: {name} — {iban}",
        "en": "Bank account: {name} — {iban}",
    },
    "of_pay_reference": {
        "fr": "Communication : {reference}",
        "nl": "Mededeling: {reference}",
        "de": "Mitteilung: {reference}",
        "en": "Reference: {reference}",
    },
    # Common texts of the PDF reports (journal, annexes, budget)
    "pr_footer": {
        "fr": "ASB€L — Logiciel Libre de Gestion Comptable pour Nano-ASBL Belges",
        "nl": "ASB€L — Vrije boekhoudsoftware voor Belgische Nano-VZW's",
        "de": "ASB€L — Freie Buchhaltungssoftware für belgische Nano-WBO",
        "en": "ASB€L — Free Accounting Software for Belgian Nano-NPOs",
    },
    "pr_page": {
        "fr": "Page {page} sur {total}",
        "nl": "Pagina {page} van {total}",
        "de": "Seite {page} von {total}",
        "en": "Page {page} of {total}",
    },
    "pr_org_line": {
        "fr": "<b>{name}</b> (N° BCE : {cbe})",
        "nl": "<b>{name}</b> (KBO-nr.: {cbe})",
        "de": "<b>{name}</b> (ZDU-Nr.: {cbe})",
        "en": "<b>{name}</b> (CBE no.: {cbe})",
    },
    "pr_org_line_journal": {
        "fr": "<b>{name}</b> &nbsp;|&nbsp; N° BCE : {cbe} &nbsp;|&nbsp; Compte IBAN : {iban}",
        "nl": "<b>{name}</b> &nbsp;|&nbsp; KBO-nr.: {cbe} &nbsp;|&nbsp; IBAN-rekening: {iban}",
        "de": "<b>{name}</b> &nbsp;|&nbsp; ZDU-Nr.: {cbe} &nbsp;|&nbsp; IBAN-Konto: {iban}",
        "en": "<b>{name}</b> &nbsp;|&nbsp; CBE no.: {cbe} &nbsp;|&nbsp; IBAN account: {iban}",
    },
    # Journal PDF
    "pr_journal_title": {
        "fr": "Livre-Journal des Recettes et Dépenses (Exercice {year})",
        "nl": "Dagboek van Ontvangsten en Uitgaven (Boekjaar {year})",
        "de": "Journal der Einnahmen und Ausgaben (Geschäftsjahr {year})",
        "en": "Journal of Income and Expenses (Fiscal Year {year})",
    },
    "pr_journal_subtitle": {
        "fr": "Conforme à l'Arrêté Royal d'exécution du Code des Sociétés et des Associations (AR CSA) pour Nano-ASBL",
        "nl": "Conform het Koninklijk Besluit tot uitvoering van het Wetboek van vennootschappen en verenigingen (KB WVV) voor Nano-VZW's",
        "de": "Konform mit dem Königlichen Erlass zur Ausführung des Gesellschafts- und Vereinigungsgesetzbuches (KE GVG) für Nano-WBO",
        "en": "Compliant with the Royal Decree implementing the Code of Companies and Associations (CSA Royal Decree) for Nano-NPOs",
    },
    "pr_col_number": {"fr": "N°", "nl": "Nr.", "de": "Nr.", "en": "No."},
    "pr_col_reason": {
        "fr": "Motif et Sous-catégorie",
        "nl": "Reden en Subcategorie",
        "de": "Motiv und Unterkategorie",
        "en": "Reason and Subcategory",
    },
    "pr_col_pcmn": {"fr": "PCMN", "nl": "PCMN", "de": "PCMN", "en": "PCMN"},
    "pr_col_doc": {"fr": "PJ", "nl": "Stuk", "de": "Beleg", "en": "Doc."},
    "pr_col_income": {"fr": "Recette", "nl": "Ontvangst", "de": "Einnahme", "en": "Income"},
    "pr_col_expense": {"fr": "Dépense", "nl": "Uitgave", "de": "Ausgabe", "en": "Expense"},
    "pr_totals": {"fr": "TOTAUX", "nl": "TOTALEN", "de": "SUMMEN", "en": "TOTALS"},
    "pr_net_result": {
        "fr": "Résultat Net = {amount}",
        "nl": "Nettoresultaat = {amount}",
        "de": "Nettoergebnis = {amount}",
        "en": "Net Result = {amount}",
    },
    # Journal PDF — filtered view (export from the search dialog)
    "pr_filter_title": {
        "fr": "VUE FILTRÉE — seules les écritures correspondant aux filtres suivants sont reprises :",
        "nl": "GEFILTERDE WEERGAVE — enkel de inschrijvingen die overeenstemmen met de volgende filters zijn opgenomen:",
        "de": "GEFILTERTE ANSICHT — nur die Einträge, die den folgenden Filtern entsprechen, sind enthalten:",
        "en": "FILTERED VIEW — only the entries matching the following filters are included:",
    },
    "pr_filter_keyword": {"fr": "Mot-clé :", "nl": "Trefwoord:", "de": "Stichwort:", "en": "Keyword:"},
    "pr_filter_type": {"fr": "Type d'écriture :", "nl": "Soort inschrijving:", "de": "Art des Eintrags:", "en": "Entry type:"},
    "pr_filter_from": {"fr": "Période du :", "nl": "Periode van:", "de": "Zeitraum von:", "en": "Period from:"},
    "pr_filter_to": {"fr": "Période au :", "nl": "Periode tot:", "de": "Zeitraum bis:", "en": "Period to:"},
    "pr_filter_amount_min": {
        "fr": "Montant minimum (€) :",
        "nl": "Minimumbedrag (€):",
        "de": "Mindestbetrag (€):",
        "en": "Minimum amount (€):",
    },
    "pr_filter_amount_max": {
        "fr": "Montant maximum (€) :",
        "nl": "Maximumbedrag (€):",
        "de": "Höchstbetrag (€):",
        "en": "Maximum amount (€):",
    },
    "pr_filter_reason": {"fr": "Motif :", "nl": "Reden:", "de": "Motiv:", "en": "Reason:"},
    "pr_filter_category": {"fr": "Sous-catégorie :", "nl": "Subcategorie:", "de": "Unterkategorie:", "en": "Subcategory:"},
    # Annex 8 PDF
    "pr_a8_title": {
        "fr": "Compte de Résultats — Recettes et Dépenses (Annexe 8 AR CSA)",
        "nl": "Resultatenrekening — Ontvangsten en Uitgaven (Bijlage 8 KB WVV)",
        "de": "Erfolgsrechnung — Einnahmen und Ausgaben (Anlage 8 KE GVG)",
        "en": "Income Statement — Income and Expenses (Annex 8 CSA Royal Decree)",
    },
    "pr_a8_subtitle": {
        "fr": "Modèle légal abrégé d'état des recettes et dépenses pour l'Exercice {year}",
        "nl": "Wettelijk verkort model van de staat van ontvangsten en uitgaven voor boekjaar {year}",
        "de": "Gesetzliches Kurzmodell der Einnahmen- und Ausgabenaufstellung für das Geschäftsjahr {year}",
        "en": "Abridged legal model of the statement of income and expenses for fiscal year {year}",
    },
    "pr_a8_income_header": {
        "fr": "I. RECETTES (PRODUITS) — CLASSE 7 PCMN",
        "nl": "I. ONTVANGSTEN (OPBRENGSTEN) — KLASSE 7 PCMN",
        "de": "I. EINNAHMEN (ERTRÄGE) — KLASSE 7 PCMN",
        "en": "I. INCOME (REVENUE) — PCMN CLASS 7",
    },
    "pr_a8_income_total": {
        "fr": "TOTAL DES RECETTES (I)",
        "nl": "TOTAAL VAN DE ONTVANGSTEN (I)",
        "de": "SUMME DER EINNAHMEN (I)",
        "en": "TOTAL INCOME (I)",
    },
    "pr_a8_expense_header": {
        "fr": "II. DÉPENSES (CHARGES) — CLASSE 6 PCMN",
        "nl": "II. UITGAVEN (KOSTEN) — KLASSE 6 PCMN",
        "de": "II. AUSGABEN (AUFWAND) — KLASSE 6 PCMN",
        "en": "II. EXPENSES (COSTS) — PCMN CLASS 6",
    },
    "pr_a8_expense_total": {
        "fr": "TOTAL DES DÉPENSES (II)",
        "nl": "TOTAAL VAN DE UITGAVEN (II)",
        "de": "SUMME DER AUSGABEN (II)",
        "en": "TOTAL EXPENSES (II)",
    },
    "pr_a8_surplus": {
        "fr": "EXCÉDENT DE L'EXERCICE (Bénéfice)",
        "nl": "OVERSCHOT VAN HET BOEKJAAR (Winst)",
        "de": "ÜBERSCHUSS DES GESCHÄFTSJAHRES (Gewinn)",
        "en": "SURPLUS OF THE FISCAL YEAR (Profit)",
    },
    "pr_a8_deficit": {
        "fr": "DÉFICIT DE L'EXERCICE (Perte)",
        "nl": "TEKORT VAN HET BOEKJAAR (Verlies)",
        "de": "DEFIZIT DES GESCHÄFTSJAHRES (Verlust)",
        "en": "DEFICIT OF THE FISCAL YEAR (Loss)",
    },
    "pr_a8_result": {
        "fr": "RÉSULTAT NET COMPTABLE (I - II) : {label}",
        "nl": "BOEKHOUDKUNDIG NETTORESULTAAT (I - II): {label}",
        "de": "BUCHHALTERISCHES NETTOERGEBNIS (I - II): {label}",
        "en": "NET ACCOUNTING RESULT (I - II): {label}",
    },
    # Annex 7 PDF
    "pr_a7_title": {
        "fr": "État du Patrimoine — Bilan Simplifié (Annexe 7 AR CSA)",
        "nl": "Staat van het Vermogen — Vereenvoudigde Balans (Bijlage 7 KB WVV)",
        "de": "Vermögensaufstellung — Vereinfachte Bilanz (Anlage 7 KE GVG)",
        "en": "Statement of Assets — Simplified Balance Sheet (Annex 7 CSA Royal Decree)",
    },
    "pr_a7_subtitle": {
        "fr": "Synthèse des avoirs, créances, dettes et engagements au 31/12/{year}",
        "nl": "Overzicht van de tegoeden, vorderingen, schulden en verbintenissen op 31/12/{year}",
        "de": "Übersicht der Guthaben, Forderungen, Verbindlichkeiten und Verpflichtungen zum 31.12.{year}",
        "en": "Summary of assets, receivables, debts and commitments on 31/12/{year}",
    },
    "pr_a7_items_header": {
        "fr": "POSTES COMPTABLES DU PATRIMOINE",
        "nl": "BOEKHOUDPOSTEN VAN HET VERMOGEN",
        "de": "BUCHUNGSPOSTEN DES VERMÖGENS",
        "en": "ACCOUNTING ITEMS OF THE ASSETS",
    },
    "pr_a7_amount_header": {
        "fr": "Montant au 31/12 (€)",
        "nl": "Bedrag op 31/12 (€)",
        "de": "Betrag zum 31.12. (€)",
        "en": "Amount on 31/12 (€)",
    },
    "pr_a7_assets": {
        "fr": "1. ACTIF (Avoirs et Créances)",
        "nl": "1. ACTIVA (Tegoeden en Vorderingen)",
        "de": "1. AKTIVA (Guthaben und Forderungen)",
        "en": "1. ASSETS (Holdings and Receivables)",
    },
    "pr_a7_fixed": {
        "fr": "Terrains, constructions et équipements",
        "nl": "Terreinen, gebouwen en uitrusting",
        "de": "Grundstücke, Bauten und Ausrüstung",
        "en": "Land, buildings and equipment",
    },
    "pr_a7_stocks": {
        "fr": "Stocks et marchandises",
        "nl": "Voorraden en handelsgoederen",
        "de": "Vorräte und Waren",
        "en": "Stocks and goods",
    },
    "pr_a7_receivables": {
        "fr": "Créances membres, subsides et tiers",
        "nl": "Vorderingen op leden, subsidies en derden",
        "de": "Forderungen gegen Mitglieder, Zuschüsse und Dritte",
        "en": "Receivables from members, grants and third parties",
    },
    "pr_a7_bank": {
        "fr": "Avoirs en comptes bancaires",
        "nl": "Tegoeden op bankrekeningen",
        "de": "Guthaben auf Bankkonten",
        "en": "Bank account holdings",
    },
    "pr_a7_cash": {"fr": "Avoirs en caisse", "nl": "Tegoeden in kas", "de": "Kassenbestand", "en": "Cash holdings"},
    "pr_a7_total_assets": {
        "fr": "TOTAL DE L'ACTIF",
        "nl": "TOTAAL VAN DE ACTIVA",
        "de": "SUMME DER AKTIVA",
        "en": "TOTAL ASSETS",
    },
    "pr_a7_liabilities": {
        "fr": "2. PASSIF (Dettes et Fonds Propres)",
        "nl": "2. PASSIVA (Schulden en Eigen Vermogen)",
        "de": "2. PASSIVA (Verbindlichkeiten und Eigenkapital)",
        "en": "2. LIABILITIES (Debts and Own Funds)",
    },
    "pr_a7_debts": {
        "fr": "Dettes fournisseurs, fiscales et sociales",
        "nl": "Schulden aan leveranciers, fiscale en sociale schulden",
        "de": "Verbindlichkeiten gegenüber Lieferanten, Steuer- und Sozialverbindlichkeiten",
        "en": "Supplier, tax and social debts",
    },
    "pr_a7_loans": {
        "fr": "Emprunts et dettes financières",
        "nl": "Leningen en financiële schulden",
        "de": "Darlehen und Finanzverbindlichkeiten",
        "en": "Loans and financial debts",
    },
    "pr_a7_carryover": {
        "fr": "Report à nouveau (fonds propres au 01/01)",
        "nl": "Overdracht (eigen vermogen op 01/01)",
        "de": "Vortrag (Eigenkapital zum 01.01.)",
        "en": "Carryover (own funds on 01/01)",
    },
    "pr_a7_result": {
        "fr": "Résultat de l'exercice (excédent ou déficit)",
        "nl": "Resultaat van het boekjaar (overschot of tekort)",
        "de": "Ergebnis des Geschäftsjahres (Überschuss oder Defizit)",
        "en": "Result of the fiscal year (surplus or deficit)",
    },
    "pr_a7_total_liabilities": {
        "fr": "TOTAL DU PASSIF",
        "nl": "TOTAAL VAN DE PASSIVA",
        "de": "SUMME DER PASSIVA",
        "en": "TOTAL LIABILITIES",
    },
    # Budget PDF
    "pr_bd_title": {
        "fr": "Budget Prévisionnel de l'Exercice {year}",
        "nl": "Begroting van Boekjaar {year}",
        "de": "Haushaltsplan des Geschäftsjahres {year}",
        "en": "Forecast Budget of Fiscal Year {year}",
    },
    "pr_bd_subtitle": {
        "fr": "Estimations budgétaires des recettes et dépenses soumises à l'Assemblée Générale",
        "nl": "Begrotingsramingen van de ontvangsten en uitgaven voorgelegd aan de Algemene Vergadering",
        "de": "Haushaltsschätzungen der Einnahmen und Ausgaben zur Vorlage an die Hauptversammlung",
        "en": "Budget estimates of income and expenses submitted to the General Assembly",
    },
    "pr_bd_item": {"fr": "POSTE BUDGETAIRE", "nl": "BEGROTINGSPOST", "de": "HAUSHALTSPOSTEN", "en": "BUDGET ITEM"},
    "pr_bd_income": {
        "fr": "Recette Estimée (€)",
        "nl": "Geraamde Ontvangst (€)",
        "de": "Geschätzte Einnahme (€)",
        "en": "Estimated Income (€)",
    },
    "pr_bd_expense": {
        "fr": "Dépense Estimée (€)",
        "nl": "Geraamde Uitgave (€)",
        "de": "Geschätzte Ausgabe (€)",
        "en": "Estimated Expense (€)",
    },
    "pr_bd_none": {
        "fr": "Aucun montant budgété",
        "nl": "Geen begroot bedrag",
        "de": "Kein budgetierter Betrag",
        "en": "No budgeted amount",
    },
    "pr_bd_totals": {
        "fr": "TOTAUX ESTIMATIFS",
        "nl": "GERAAMDE TOTALEN",
        "de": "GESCHÄTZTE SUMMEN",
        "en": "ESTIMATED TOTALS",
    },
    "pr_bd_balance": {
        "fr": "SOLDE PRÉVISIONNEL",
        "nl": "VERWACHT SALDO",
        "de": "VORAUSSICHTLICHER SALDO",
        "en": "FORECAST BALANCE",
    },
    # Supplier summary PDF
    "pr_sp_title": {
        "fr": "Synthèse Fournisseur — Bon de Commande Global",
        "nl": "Besteloverzicht Leverancier — Globale Bestelbon",
        "de": "Lieferantenübersicht — Gesamtbestellschein",
        "en": "Supplier Summary — Global Order Form",
    },
    "pr_sp_subtitle": {
        "fr": "Campagne / Motif : {name} — Date : {date}",
        "nl": "Campagne / Reden: {name} — Datum: {date}",
        "de": "Aktion / Motiv: {name} — Datum: {date}",
        "en": "Campaign / Reason: {name} — Date: {date}",
    },
    "pr_sp_summary": {"fr": "RÉCAPITULATIF", "nl": "OVERZICHT", "de": "ÜBERSICHT", "en": "SUMMARY"},
    "pr_sp_order_count": {
        "fr": "Nombre de commandes payées",
        "nl": "Aantal betaalde bestellingen",
        "de": "Anzahl der bezahlten Bestellungen",
        "en": "Number of paid orders",
    },
    "pr_sp_total_amount": {
        "fr": "Montant total des commandes payées",
        "nl": "Totaalbedrag van de betaalde bestellingen",
        "de": "Gesamtbetrag der bezahlten Bestellungen",
        "en": "Total amount of paid orders",
    },
    "pr_sp_orders_header": {
        "fr": "COMMANDES PAYÉES",
        "nl": "BETAALDE BESTELLINGEN",
        "de": "BEZAHLTE BESTELLUNGEN",
        "en": "PAID ORDERS",
    },
    "pr_sp_unpaid_header": {
        "fr": "BONS REÇUS, NON PAYÉS (non comptabilisés ci-dessus)",
        "nl": "ONTVANGEN BONNEN, NIET BETAALD (hierboven niet meegerekend)",
        "de": "ERHALTENE SCHEINE, NICHT BEZAHLT (oben nicht mitgezählt)",
        "en": "FORMS RECEIVED, NOT PAID (not counted above)",
    },
    "pr_col_reference": {"fr": "Communication", "nl": "Mededeling", "de": "Mitteilung", "en": "Reference"},
    "pr_sp_products_header": {
        "fr": "QUANTITÉS À COMMANDER",
        "nl": "TE BESTELLEN HOEVEELHEDEN",
        "de": "ZU BESTELLENDE MENGEN",
        "en": "QUANTITIES TO ORDER",
    },
    "pr_sp_col_quantity": {"fr": "Quantité", "nl": "Aantal", "de": "Menge", "en": "Quantity"},
    "pr_sp_col_items": {
        "fr": "Articles commandés",
        "nl": "Bestelde artikelen",
        "de": "Bestellte Artikel",
        "en": "Items ordered",
    },
    # Campaign closing report PDF
    "pr_cl_title": {
        "fr": "Bilan de Clôture de Campagne",
        "nl": "Afsluitingsbalans van de Campagne",
        "de": "Abschlussbilanz der Aktion",
        "en": "Campaign Closing Report",
    },
    "pr_cl_subtitle": {
        "fr": "Campagne / Motif : {name} — Clôturée le {date}",
        "nl": "Campagne / Reden: {name} — Afgesloten op {date}",
        "de": "Aktion / Motiv: {name} — Abgeschlossen am {date}",
        "en": "Campaign / Reason: {name} — Closed on {date}",
    },
    "pr_cl_status": {
        "fr": "Statut : CLÔTURÉE ET CERTIFIÉE NUMÉRIQUEMENT",
        "nl": "Status: AFGESLOTEN EN DIGITAAL GECERTIFICEERD",
        "de": "Status: ABGESCHLOSSEN UND DIGITAL BESTÄTIGT",
        "en": "Status: CLOSED AND DIGITALLY CERTIFIED",
    },
    "pr_cl_results": {
        "fr": "RÉSULTATS FINANCIERS",
        "nl": "FINANCIËLE RESULTATEN",
        "de": "FINANZERGEBNISSE",
        "en": "FINANCIAL RESULTS",
    },
    "pr_cl_col_orders": {"fr": "Commandes", "nl": "Bestellingen", "de": "Bestellungen", "en": "Orders"},
    "pr_cl_paid": {
        "fr": "Payées — montant encaissé",
        "nl": "Betaald — geïnd bedrag",
        "de": "Bezahlt — eingenommener Betrag",
        "en": "Paid — amount collected",
    },
    "pr_cl_listing_header": {
        "fr": "DÉTAIL DES COMMANDES PAYÉES",
        "nl": "OVERZICHT VAN DE BETAALDE BESTELLINGEN",
        "de": "ÜBERSICHT DER BEZAHLTEN BESTELLUNGEN",
        "en": "DETAIL OF THE PAID ORDERS",
    },
    "pr_cl_attestation_header": {
        "fr": "ATTESTATION DE CONFORMITÉ NUMÉRIQUE",
        "nl": "VERKLARING VAN DIGITALE CONFORMITEIT",
        "de": "BESCHEINIGUNG DER DIGITALEN KONFORMITÄT",
        "en": "DIGITAL COMPLIANCE STATEMENT",
    },
    "pr_cl_attestation": {
        "fr": "Le présent bilan récapitule l'ensemble des souscriptions et encaissements réalisés pour la campagne '{name}'. "
        "Il est archivé en toute sécurité dans le conteneur d'exercice .asbel et fait office de pièce justificative "
        "numérique certifiée pour la comptabilité simplifiée (AR CSA).",
        "nl": "Deze balans vat alle inschrijvingen en inningen samen voor de campagne '{name}'. "
        "Ze is veilig gearchiveerd in de .asbel-boekjaarcontainer en geldt als gecertificeerd "
        "digitaal bewijsstuk voor de vereenvoudigde boekhouding (KB WVV).",
        "de": "Diese Bilanz fasst alle Zeichnungen und Einnahmen zusammen, die für die Aktion '{name}' erzielt wurden. "
        "Sie ist sicher im .asbel-Geschäftsjahrcontainer archiviert und dient als bestätigter "
        "digitaler Beleg für die vereinfachte Buchführung (KE GVG).",
        "en": "This report summarizes all the subscriptions and payments made for the campaign '{name}'. "
        "It is securely archived in the .asbel fiscal year container and serves as a certified "
        "digital supporting document for the simplified accounting (CSA Royal Decree).",
    },
    "pr_cl_note": {
        "fr": "Document généré automatiquement par ASB€L — Sans signature physique",
        "nl": "Automatisch gegenereerd door ASB€L — Zonder fysieke handtekening",
        "de": "Automatisch von ASB€L erstellt — Ohne physische Unterschrift",
        "en": "Automatically generated by ASB€L — No physical signature",
    },
    # Cash sheet PDF of the counter
    "pr_cs_title": {
        "fr": "Feuille de Caisse Numérique et Décompte d'Arrêté",
        "nl": "Digitaal Kasblad en Afsluitingstelling",
        "de": "Digitales Kassenblatt und Abschlusszählung",
        "en": "Digital Cash Sheet and Closing Count",
    },
    "pr_cs_subtitle": {
        "fr": "Événement / Comptoir : {event} — Date d'arrêté : {date}",
        "nl": "Evenement / Kassa: {event} — Datum van afsluiting: {date}",
        "de": "Veranstaltung / Kasse: {event} — Abschlussdatum: {date}",
        "en": "Event / Counter: {event} — Closing date: {date}",
    },
    "pr_cs_cash_header": {
        "fr": "DÉCOMPTE DES ESPÈCES (FOND ET RECETTES)",
        "nl": "TELLING VAN HET CONTANT GELD (BEGINKASGELD EN ONTVANGSTEN)",
        "de": "BARGELDZÄHLUNG (ANFANGSBESTAND UND EINNAHMEN)",
        "en": "CASH COUNT (FLOAT AND RECEIPTS)",
    },
    "pr_cs_initial": {
        "fr": "Fond de caisse initial [A]",
        "nl": "Beginkasgeld [A]",
        "de": "Anfangsbestand der Kasse [A]",
        "en": "Initial cash float [A]",
    },
    "pr_cs_counted": {
        "fr": "Total espèces physiques comptées [B]",
        "nl": "Totaal fysiek getelde contanten [B]",
        "de": "Insgesamt gezähltes Bargeld [B]",
        "en": "Total physical cash counted [B]",
    },
    "pr_cs_net": {
        "fr": "Recette nette espèces [B - A]",
        "nl": "Netto contante ontvangst [B - A]",
        "de": "Netto-Bareinnahme [B - A]",
        "en": "Net cash receipts [B - A]",
    },
    "pr_cs_electronic_header": {
        "fr": "ENCAISSEMENTS ÉLECTRONIQUES CERTIFIÉS (QR SEPA / CARTE)",
        "nl": "GECERTIFICEERDE ELEKTRONISCHE ONTVANGSTEN (SEPA-QR / KAART)",
        "de": "BESTÄTIGTE ELEKTRONISCHE EINNAHMEN (SEPA-QR / KARTE)",
        "en": "CERTIFIED ELECTRONIC RECEIPTS (SEPA QR / CARD)",
    },
    "pr_cs_electronic": {
        "fr": "Total ventes QR code SEPA / carte [C]",
        "nl": "Totaal verkopen SEPA-QR-code / kaart [C]",
        "de": "Gesamtverkäufe SEPA-QR-Code / Karte [C]",
        "en": "Total SEPA QR code / card sales [C]",
    },
    "pr_cs_total_header": {
        "fr": "RECETTE GLOBALE CERTIFIÉE DE L'ÉVÉNEMENT [(B - A) + C]",
        "nl": "GECERTIFICEERDE GLOBALE ONTVANGST VAN HET EVENEMENT [(B - A) + C]",
        "de": "BESTÄTIGTE GESAMTEINNAHME DER VERANSTALTUNG [(B - A) + C]",
        "en": "CERTIFIED GLOBAL EVENT RECEIPTS [(B - A) + C]",
    },
    "pr_cs_total": {
        "fr": "TOTAL GÉNÉRAL DE LA SESSION",
        "nl": "ALGEMEEN TOTAAL VAN DE SESSIE",
        "de": "GESAMTSUMME DER SITZUNG",
        "en": "SESSION GRAND TOTAL",
    },
    "pr_cs_signature": {
        "fr": "Signature du responsable de caisse : ______________________",
        "nl": "Handtekening van de kasverantwoordelijke: ______________________",
        "de": "Unterschrift des Kassenverantwortlichen: ______________________",
        "en": "Signature of the cash manager: ______________________",
    },
    "pr_cs_note": {
        "fr": "Document d'arrêté généré automatiquement par ASB€L — Pièce justificative certifiée",
        "nl": "Automatisch door ASB€L gegenereerd afsluitingsdocument — Gecertificeerd bewijsstuk",
        "de": "Von ASB€L automatisch erstellter Abschlussbeleg — Bestätigter Beleg",
        "en": "Closing document automatically generated by ASB€L — Certified supporting document",
    },
    # Governance messages (quorum and publication duties)
    "gov_quorum_none": {
        "fr": "Aucun membre effectif enregistré (Quorum réputé atteint).",
        "nl": "Geen werkend lid geregistreerd (quorum geacht bereikt).",
        "de": "Kein ordentliches Mitglied erfasst (Beschlussfähigkeit gilt als erreicht).",
        "en": "No effective member recorded (quorum deemed reached).",
    },
    "gov_quorum_reached": {
        "fr": "Quorum atteint ({percentage}% des membres effectifs présents ou représentés).",
        "nl": "Quorum bereikt ({percentage}% van de werkende leden aanwezig of vertegenwoordigd).",
        "de": "Beschlussfähigkeit erreicht ({percentage}% der ordentlichen Mitglieder anwesend oder vertreten).",
        "en": "Quorum reached ({percentage}% of the effective members present or represented).",
    },
    "gov_quorum_missing": {
        "fr": "Quorum insuffisant ({percentage}% présents/représentés sur {required}% requis).",
        "nl": "Onvoldoende quorum ({percentage}% aanwezig/vertegenwoordigd op {required}% vereist).",
        "de": "Beschlussfähigkeit nicht erreicht ({percentage}% anwesend/vertreten bei {required}% erforderlich).",
        "en": "Insufficient quorum ({percentage}% present/represented out of {required}% required).",
    },
    "gov_form_none": {"fr": "Aucun", "nl": "Geen", "de": "Keine", "en": "None"},
    "gov_form_statutes": {
        "fr": "Dépôt électronique JustAct (Statuts / Siège / Dissolution)",
        "nl": "Elektronische neerlegging via JustAct (Statuten / Zetel / Ontbinding)",
        "de": "Elektronische Einreichung über JustAct (Satzung / Sitz / Auflösung)",
        "en": "Electronic filing via JustAct (Articles / Registered office / Dissolution)",
    },
    "gov_form_directors": {
        "fr": "Dépôt électronique JustAct (Administrateurs / Représentation)",
        "nl": "Elektronische neerlegging via JustAct (Bestuurders / Vertegenwoordiging)",
        "de": "Elektronische Einreichung über JustAct (Verwalter / Vertretung)",
        "en": "Electronic filing via JustAct (Directors / Representation)",
    },
    "gov_form_seat": {
        "fr": "Dépôt électronique JustAct (Modification de siège)",
        "nl": "Elektronische neerlegging via JustAct (Wijziging van de zetel)",
        "de": "Elektronische Einreichung über JustAct (Sitzänderung)",
        "en": "Electronic filing via JustAct (Change of registered office)",
    },
    "gov_reason_statutes": {
        "fr": "Modification des statuts ou objet de l'ASBL",
        "nl": "Wijziging van de statuten of het doel van de VZW",
        "de": "Änderung der Satzung oder des Zwecks der WBO",
        "en": "Amendment of the articles or purpose of the NPO",
    },
    "gov_reason_board": {
        "fr": "Changement dans la composition du Conseil d'Administration",
        "nl": "Wijziging in de samenstelling van de Raad van Bestuur",
        "de": "Änderung in der Zusammensetzung des Verwaltungsrats",
        "en": "Change in the composition of the Board of Directors",
    },
    "gov_reason_seat": {
        "fr": "Modification de l'adresse du siège social",
        "nl": "Wijziging van het adres van de maatschappelijke zetel",
        "de": "Änderung der Adresse des Gesellschaftssitzes",
        "en": "Change of the registered office address",
    },
    # Default values and file names proposed when closing a campaign or the counter
    "cp_default_category": {"fr": "Ventes", "nl": "Verkopen", "de": "Verkäufe", "en": "Sales"},
    "cp_default_campaign": {"fr": "Campagne", "nl": "Campagne", "de": "Aktion", "en": "Campaign"},
    "cp_close_filename": {
        "fr": "PJ_Bilan_{slug}.pdf",
        "nl": "PJ_Afsluiting_{slug}.pdf",
        "de": "PJ_Abschluss_{slug}.pdf",
        "en": "PJ_Closing_{slug}.pdf",
    },
    "cd_report_filename": {
        "fr": "PJ_Feuille_Caisse_{slug}.pdf",
        "nl": "PJ_Kasblad_{slug}.pdf",
        "de": "PJ_Kassenblatt_{slug}.pdf",
        "en": "PJ_Cash_Sheet_{slug}.pdf",
    },
    # Main window — nomad files
    "mw_status_partial": {"fr": "NOMADE", "nl": "MOBIEL", "de": "MOBIL", "en": "NOMAD"},
    "mw_partial_module": {
        "fr": "Ce module n'est pas disponible dans un fichier nomade : seuls les campagnes et le comptoir s'y encodent.",
        "nl": "Deze module is niet beschikbaar in een mobiel bestand: alleen de campagnes en de kassa worden er ingevoerd.",
        "de": "Dieses Modul ist in einer mobilen Datei nicht verfügbar: Nur Aktionen und Kasse werden dort erfasst.",
        "en": "This module is not available in a nomad file: only the campaigns and the counter are entered there.",
    },
    "mw_open_filter": {
        "fr": "Conteneurs et fichiers nomades ASB€L (*.asbel *.pasbel *.zip)",
        "nl": "ASB€L-containers en mobiele bestanden (*.asbel *.pasbel *.zip)",
        "de": "ASB€L-Container und mobile Dateien (*.asbel *.pasbel *.zip)",
        "en": "ASB€L containers and nomad files (*.asbel *.pasbel *.zip)",
    },
    # Errors raised when opening a container
    "cn_not_found": {
        "fr": "Fichier conteneur introuvable.",
        "nl": "Containerbestand niet gevonden.",
        "de": "Containerdatei nicht gefunden.",
        "en": "Container file not found.",
    },
    "cn_invalid_zip": {
        "fr": "Conteneur ZIP invalide : {error}",
        "nl": "Ongeldige ZIP-container: {error}",
        "de": "Ungültiger ZIP-Container: {error}",
        "en": "Invalid ZIP container: {error}",
    },
    "cn_corrupted": {
        "fr": "Fichiers de données corrompus :<br>{error}<br><br>Le conteneur n'a pas été ouvert pour éviter toute perte de données. "
        "S'il existe une copie « .bak » à côté du fichier, renommez-la en « .asbel » puis ouvrez-la.",
        "nl": "Beschadigde gegevensbestanden:<br>{error}<br><br>De container is niet geopend om gegevensverlies te voorkomen. "
        "Bestaat er een «.bak»-kopie naast het bestand, hernoem ze dan naar «.asbel» en open ze.",
        "de": "Beschädigte Datendateien:<br>{error}<br><br>Der Container wurde nicht geöffnet, um Datenverlust zu vermeiden. "
        "Falls neben der Datei eine „.bak“-Kopie existiert, benennen Sie sie in „.asbel“ um und öffnen Sie sie.",
        "en": "Corrupted data files:<br>{error}<br><br>The container was not opened to avoid any data loss. "
        'If a ".bak" copy exists next to the file, rename it to ".asbel" and open it.',
    },
    "cn_unknown_version": {
        "fr": "Ce fichier utilise une version du format ({version}) que cette version d'ASB€L ne sait pas lire (version attendue : {expected}).",
        "nl": "Dit bestand gebruikt een formaatversie ({version}) die deze versie van ASB€L niet kan lezen (verwachte versie: {expected}).",
        "de": "Diese Datei verwendet eine Formatversion ({version}), die diese Version von ASB€L nicht lesen kann (erwartete Version: {expected}).",
        "en": "This file uses a format version ({version}) that this version of ASB€L cannot read (expected version: {expected}).",
    },
    # Unexpected errors caught by the global exception hook
    "err_unexpected_title": {
        "fr": "Erreur inattendue",
        "nl": "Onverwachte fout",
        "de": "Unerwarteter Fehler",
        "en": "Unexpected error",
    },
    "err_unexpected": {
        "fr": "<b>Une erreur inattendue s'est produite.</b><br><br>"
        "Si possible, enregistrez votre exercice (Ctrl+S) puis redémarrez l'application.<br><br>Détail : {error}",
        "nl": "<b>Er is een onverwachte fout opgetreden.</b><br><br>"
        "Sla indien mogelijk uw boekjaar op (Ctrl+S) en start de applicatie opnieuw.<br><br>Details: {error}",
        "de": "<b>Es ist ein unerwarteter Fehler aufgetreten.</b><br><br>"
        "Speichern Sie nach Möglichkeit Ihr Geschäftsjahr (Strg+S) und starten Sie die Anwendung neu.<br><br>Details: {error}",
        "en": "<b>An unexpected error occurred.</b><br><br>"
        "If possible, save your fiscal year (Ctrl+S) and restart the application.<br><br>Details: {error}",
    },
    # Order forms added afterwards
    "cp_add_order": {"fr": "Ajouter un bon", "nl": "Bon toevoegen", "de": "Schein hinzufügen", "en": "Add an order form"},
    "cp_add_order_tooltip": {
        "fr": "Ajouter un bon de commande à une campagne en cours (oubli, reste à vendre le jour de la livraison...)",
        "nl": "Een bestelbon toevoegen aan een lopende campagne (vergeten, overschot te verkopen op de leveringsdag...)",
        "de": "Einen Bestellschein zu einer laufenden Aktion hinzufügen (vergessen, Rest am Liefertag zu verkaufen...)",
        "en": "Add an order form to a running campaign (forgotten, leftover to sell on delivery day...)",
    },
    "cp_add_title": {
        "fr": "Ajout d'un bon de commande",
        "nl": "Toevoeging van een bestelbon",
        "de": "Hinzufügen eines Bestellscheins",
        "en": "Adding an order form",
    },
    "cp_add_prompt": {
        "fr": "Choisissez la campagne à laquelle ajouter le bon :",
        "nl": "Kies de campagne waaraan de bon wordt toegevoegd:",
        "de": "Wählen Sie die Aktion, zu der der Schein hinzugefügt wird:",
        "en": "Choose the campaign to add the form to:",
    },
    "cp_add_dialog": {"fr": "Nouveau bon de commande", "nl": "Nieuwe bestelbon", "de": "Neuer Bestellschein", "en": "New order form"},
    "cp_add_header": {
        "fr": "<b>Nouveau bon pour la campagne '{campaign}'</b>",
        "nl": "<b>Nieuwe bon voor de campagne '{campaign}'</b>",
        "de": "<b>Neuer Schein für die Aktion '{campaign}'</b>",
        "en": "<b>New form for the campaign '{campaign}'</b>",
    },
    "cp_add_none": {
        "fr": "Aucune campagne en cours. Lancez d'abord une campagne.",
        "nl": "Geen lopende campagne. Start eerst een campagne.",
        "de": "Keine laufende Aktion. Starten Sie zuerst eine Aktion.",
        "en": "No running campaign. Launch a campaign first.",
    },
    "cp_add_name_required": {
        "fr": "Le nom du participant est obligatoire.",
        "nl": "De naam van de deelnemer is verplicht.",
        "de": "Der Name des Teilnehmers ist erforderlich.",
        "en": "The name of the participant is required.",
    },
    "cp_add_hint": {
        "fr": "<i>Laissez les quantités à 0 pour créer un bon vierge, à imprimer avec la même mise en page que la campagne. "
        "Si vous saisissez une commande, le code QR de versement s'affiche.</i>",
        "nl": "<i>Laat de hoeveelheden op 0 om een lege bon aan te maken, af te drukken met dezelfde opmaak als de campagne. "
        "Als u een bestelling invoert, wordt de QR-code voor de betaling getoond.</i>",
        "de": "<i>Lassen Sie die Mengen auf 0, um einen leeren Schein zu erstellen, der im selben Layout wie die Aktion gedruckt wird. "
        "Wenn Sie eine Bestellung erfassen, wird der QR-Code für die Zahlung angezeigt.</i>",
        "en": "<i>Leave the quantities at 0 to create a blank form, to print with the same layout as the campaign. "
        "If you enter an order, the payment QR code is shown.</i>",
    },
    "cp_add_save_tooltip": {
        "fr": "Enregistrer le bon : code QR de versement si une commande est saisie, sinon bon vierge à imprimer",
        "nl": "De bon opslaan: QR-code voor de betaling als een bestelling is ingevoerd, anders een lege bon om af te drukken",
        "de": "Den Schein speichern: QR-Code für die Zahlung bei erfasster Bestellung, sonst leerer Schein zum Drucken",
        "en": "Save the form: payment QR code if an order is entered, otherwise a blank form to print",
    },
    "cp_add_form_save": {
        "fr": "Sélectionner l'emplacement du bon de commande PDF",
        "nl": "Kies waar de bestelbon PDF wordt opgeslagen",
        "de": "Speicherort für den Bestellschein-PDF wählen",
        "en": "Choose where to save the order form PDF",
    },
    "cp_add_form_filename": {
        "fr": "Bon_commande_{slug}.pdf",
        "nl": "Bestelbon_{slug}.pdf",
        "de": "Bestellschein_{slug}.pdf",
        "en": "Order_form_{slug}.pdf",
    },
    "cp_template_missing": {
        "fr": "Le PDF de fond de cette campagne n'est pas enregistré dans l'exercice (campagne antérieure à cette fonction, "
        "ou fichier nomade). Sélectionnez-le de nouveau : il sera conservé dans l'exercice.",
        "nl": "De PDF-achtergrond van deze campagne is niet in het boekjaar opgeslagen (campagne van vóór deze functie, "
        "of mobiel bestand). Selecteer hem opnieuw: hij wordt in het boekjaar bewaard.",
        "de": "Der PDF-Hintergrund dieser Aktion ist nicht im Geschäftsjahr gespeichert (Aktion vor dieser Funktion "
        "oder mobile Datei). Wählen Sie ihn erneut aus: Er wird im Geschäftsjahr aufbewahrt.",
        "en": "The background PDF of this campaign is not stored in the fiscal year (campaign created before this feature, "
        "or nomad file). Select it again: it will be kept in the fiscal year.",
    },
    "cp_layout_title": {
        "fr": "Mise en page du bon de commande",
        "nl": "Opmaak van de bestelbon",
        "de": "Layout des Bestellscheins",
        "en": "Order form layout",
    },
    "cp_layout_prompt": {
        "fr": "Choisissez la mise en page utilisée lors du lancement de la campagne :",
        "nl": "Kies de opmaak die bij de start van de campagne werd gebruikt:",
        "de": "Wählen Sie das beim Start der Aktion verwendete Layout:",
        "en": "Choose the layout used when the campaign was launched:",
    },
    # Payment sheet of a single participant
    "pq_save_pdf": {"fr": "Enregistrer le PDF", "nl": "PDF opslaan", "de": "PDF speichern", "en": "Save the PDF"},
    "pq_save_pdf_tooltip": {
        "fr": "Enregistrer une fiche de versement d'une page (QR code et communication structurée), à remettre au participant",
        "nl": "Een betalingsfiche van één pagina (QR-code en gestructureerde mededeling) opslaan, om aan de deelnemer te bezorgen",
        "de": "Ein einseitiges Zahlungsblatt (QR-Code und strukturierte Mitteilung) speichern, das dem Teilnehmer übergeben wird",
        "en": "Save a one-page payment sheet (QR code and structured reference) to hand over to the participant",
    },
    "pq_save_dialog": {
        "fr": "Sélectionner l'emplacement de la fiche de versement PDF",
        "nl": "Kies waar de betalingsfiche PDF wordt opgeslagen",
        "de": "Speicherort für das Zahlungsblatt-PDF wählen",
        "en": "Choose where to save the payment sheet PDF",
    },
    "pq_pdf_filename": {
        "fr": "Versement_{slug}.pdf",
        "nl": "Betaling_{slug}.pdf",
        "de": "Zahlung_{slug}.pdf",
        "en": "Payment_{slug}.pdf",
    },
    "of_page_title": {"fr": "FICHE DE VERSEMENT", "nl": "BETALINGSFICHE", "de": "ZAHLUNGSBLATT", "en": "PAYMENT SLIP"},
    "of_pay_amount": {"fr": "Montant : {amount}", "nl": "Bedrag: {amount}", "de": "Betrag: {amount}", "en": "Amount: {amount}"},
}


class I18nManager:
    """
    Centralized manager of internationalization and localization (FR / NL / DE / EN).
    """

    @classmethod
    def get_supported_languages(cls) -> dict[str, str]:
        """Return the supported languages with their labels."""
        return dict(SUPPORTED_LANGUAGES)

    @classmethod
    def get_current_language(cls) -> str:
        """Return the language currently configured in the application."""
        lang = ConfigManager.get("language", "fr")
        if lang not in SUPPORTED_LANGUAGES:
            return "fr"
        return lang

    @classmethod
    def set_language(cls, lang_code: str) -> str:
        """Set the application language and store it in the configuration."""
        clean_code = str(lang_code or "fr").lower().strip()
        if clean_code not in SUPPORTED_LANGUAGES:
            clean_code = "fr"
        ConfigManager.set("language", clean_code)
        return clean_code

    @classmethod
    def tr(cls, key: str, lang: str | None = None) -> str:
        """
        Translate a key into the given language, or into the configured one.
        Falls back on French, then on the key itself when not found.
        """
        target_lang = lang or cls.get_current_language()
        if key in TRANSLATIONS:
            lang_dict = TRANSLATIONS[key]
            if target_lang in lang_dict:
                return lang_dict[target_lang]
            if "fr" in lang_dict:
                return lang_dict["fr"]
        return key

    @classmethod
    def get_entity_acronym(cls, lang: str | None = None) -> str:
        """Return the official acronym of the association (ASBL, VZW, WBO, NPO)."""
        target_lang = lang or cls.get_current_language()
        return ENTITY_ACRONYMS.get(target_lang, "ASBL")

    @classmethod
    def get_entity_full_name(cls, lang: str | None = None) -> str:
        """Return the full legal designation of the association."""
        target_lang = lang or cls.get_current_language()
        return ENTITY_FULL_NAMES.get(target_lang, "Association sans but lucratif")
