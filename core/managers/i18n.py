"""
I18nManager — Gestionnaire Centralisé de Traduction et Internationalisation (FR / NL / DE / EN)
ASB€L v0.7.73
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
from core.storage.config import ConfigManager

SUPPORTED_LANGUAGES: Dict[str, str] = {
    "fr": "Français (Belgique)",
    "nl": "Nederlands (België / VZW)",
    "de": "Deutsch (Belgien / WBO)",
    "en": "English (UK / International)"
}

ENTITY_ACRONYMS: Dict[str, str] = {
    "fr": "ASBL",
    "nl": "VZW",
    "de": "WBO",
    "en": "NPO"
}

ENTITY_FULL_NAMES: Dict[str, str] = {
    "fr": "Association sans but lucratif",
    "nl": "Vereniging zonder winstoogmerk",
    "de": "Vereinigung ohne Gewinnzweck",
    "en": "Non-profit Organization"
}

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    # Navigation Sidebar Concise Labels (Fits cleanly in 240px sidebar)
    "nav_dashboard": {
        "fr": "Tableau de Bord",
        "nl": "Dashboard",
        "de": "Dashboard",
        "en": "Dashboard"
    },
    "nav_journal": {
        "fr": "Livre-Journal",
        "nl": "Ontvangsten en Uitgaven",
        "de": "Journal",
        "en": "Journal"
    },
    "nav_campaigns": {
        "fr": "Campagnes",
        "nl": "Campagnes",
        "de": "Aktionen",
        "en": "Campaigns"
    },
    "nav_counter": {
        "fr": "Comptoir",
        "nl": "Kassa",
        "de": "Kasse",
        "en": "Counter"
    },
    "nav_members": {
        "fr": "Membres et Cotisations",
        "nl": "Leden en Bijdragen",
        "de": "Mitglieder und Beiträge",
        "en": "Members and Dues"
    },
    "nav_satellites": {
        "fr": "Fiscalité et Calculs",
        "nl": "Fiscaliteit en Calculators",
        "de": "Steuern und Rechner",
        "en": "Taxation and Calculators"
    },
    "nav_governance": {
        "fr": "Gouvernance et AG",
        "nl": "Bestuur en AV",
        "de": "Governance und GV",
        "en": "Governance and AG"
    },
    "nav_documents": {
        "fr": "Documents et Archives",
        "nl": "Documenten en Archief",
        "de": "Dokumente und Archiv",
        "en": "Documents and Archive"
    },
    "nav_reports": {
        "fr": "Rapports PDF",
        "nl": "PDF Rapporten",
        "de": "PDF Berichte",
        "en": "PDF Reports"
    },
    "nav_settings": {
        "fr": "Paramètres et Thème",
        "nl": "Instellingen",
        "de": "Einstellungen",
        "en": "Settings"
    },
    "modules": {
        "fr": "MODULES",
        "nl": "MODULES",
        "de": "MODULE",
        "en": "MODULES"
    },
    "expand_sidebar": {
        "fr": "Développer la barre latérale (avec libellés)",
        "nl": "Zijbalk uitvouwen",
        "de": "Seitenleiste ausklappen",
        "en": "Expand sidebar"
    },
    "collapse_sidebar": {
        "fr": "Réduire la barre latérale (icônes uniquement)",
        "nl": "Zijbalk invouwen",
        "de": "Seitenleiste einklappen",
        "en": "Collapse sidebar"
    },

    # Navigation & Views Titles
    "dashboard": {
        "fr": "Tableau de Bord Général",
        "nl": "Algemeen Dashboard",
        "de": "Gesamtdashboard",
        "en": "General Dashboard"
    },
    "journal": {
        "fr": "Livre-Journal des Recettes et Dépenses",
        "nl": "Ontvangsten- en Uitgavenboek",
        "de": "Einnahmen- und Ausgabenbuch",
        "en": "Income and Expense Journal"
    },
    "members": {
        "fr": "Membres et Registre des Cotisations",
        "nl": "Leden en Bijdragenregister",
        "de": "Mitglieder und Beitragsregister",
        "en": "Members and Dues Register"
    },
    "reports": {
        "fr": "Générateur de Rapports et Annexes PDF",
        "nl": "Rapporten- en Bijlagen-generator",
        "de": "Berichte- und Anlagen-Generator",
        "en": "PDF Reports and Annex Generator"
    },
    "governance": {
        "fr": "Gouvernance, AG et Formalités Légales",
        "nl": "Bestuur, AV en Wettelijke Formaliteiten",
        "de": "Governance, GV und Gesetzliche Formalitäten",
        "en": "Governance, AG and Legal Formalities"
    },
    "campaigns": {
        "fr": "Campagnes de Vente et Précommandes",
        "nl": "Verkoopcampagnes en Voorbestellingen",
        "de": "Verkaufsaktionen und Vorbestellungen",
        "en": "Sales Campaigns and Pre-orders"
    },
    "counter": {
        "fr": "Comptoir Caisse et Ventes Directes",
        "nl": "Kassa en Directe Verkoop",
        "de": "Kasse und Direktverkauf",
        "en": "Cash Counter and Direct Sales"
    },
    "documents": {
        "fr": "Archivage et Documents Officiels",
        "nl": "Archivering en Officiële Documenten",
        "de": "Archivierung und Offizielle Dokumente",
        "en": "Archiving and Official Documents"
    },
    "satellites": {
        "fr": "Calculateurs Réglementaires",
        "nl": "Wettelijke Calculators",
        "de": "Rechtliche Rechner",
        "en": "Regulatory Calculators"
    },
    "settings": {
        "fr": "Paramètres et Apparence Visuelle Globales",
        "nl": "Instellingen en Visuele Weergave",
        "de": "Einstellungen und Visuelle Erscheinung",
        "en": "Settings and Visual Appearance"
    },

    # Common Actions & Buttons
    "new": {
        "fr": "Nouveau",
        "nl": "Nieuw",
        "de": "Neu",
        "en": "New"
    },
    "open": {
        "fr": "Ouvrir",
        "nl": "Openen",
        "de": "Öffnen",
        "en": "Open"
    },
    "identity": {
        "fr": "Identité",
        "nl": "Identiteit",
        "de": "Identität",
        "en": "Identity"
    },
    "calendar": {
        "fr": "Échéancier",
        "nl": "Kalender",
        "de": "Kalender",
        "en": "Calendar"
    },
    "help": {
        "fr": "Aide",
        "nl": "Hulp",
        "de": "Hilfe",
        "en": "Help"
    },
    "save": {
        "fr": "Enregistrer",
        "nl": "Opslaan",
        "de": "Speichern",
        "en": "Save"
    },
    "cancel": {
        "fr": "Annuler",
        "nl": "Annuleren",
        "de": "Abbrechen",
        "en": "Cancel"
    },
    "close": {
        "fr": "Fermer",
        "nl": "Sluiten",
        "de": "Schließen",
        "en": "Close"
    },
    "delete": {
        "fr": "Supprimer",
        "nl": "Verwijderen",
        "de": "Löschen",
        "en": "Delete"
    },
    "edit": {
        "fr": "Modifier",
        "nl": "Bewerken",
        "de": "Bearbeiten",
        "en": "Edit"
    },
    "import": {
        "fr": "Importer",
        "nl": "Importeren",
        "de": "Importieren",
        "en": "Import"
    },
    "export": {
        "fr": "Exporter",
        "nl": "Exporteren",
        "de": "Exportieren",
        "en": "Export"
    },
    "apply": {
        "fr": "Appliquer",
        "nl": "Toepassen",
        "de": "Anwenden",
        "en": "Apply"
    },
    "search": {
        "fr": "Rechercher",
        "nl": "Zoeken",
        "de": "Suchen",
        "en": "Search"
    },
    "preview": {
        "fr": "Aperçu",
        "nl": "Voorbeeld",
        "de": "Vorschau",
        "en": "Preview"
    },
    "ok": {
        "fr": "OK",
        "nl": "OK",
        "de": "OK",
        "en": "OK"
    },
    "yes": {
        "fr": "Oui",
        "nl": "Ja",
        "de": "Ja",
        "en": "Yes"
    },
    "no": {
        "fr": "Non",
        "nl": "Nee",
        "de": "Nein",
        "en": "No"
    },
    "confirm": {
        "fr": "Confirmer",
        "nl": "Bevestigen",
        "de": "Bestätigen",
        "en": "Confirm"
    },
    "refresh": {
        "fr": "Rafraîchir",
        "nl": "Vernieuwen",
        "de": "Aktualisieren",
        "en": "Refresh"
    },

    # Section Headers & Actions in Views
    "quick_actions": {
        "fr": "Actions Rapides :",
        "nl": "Snelle Acties:",
        "de": "Schnellaktionen:",
        "en": "Quick Actions:"
    },
    "bank_account": {
        "fr": "Compte Bancaire (Banque)",
        "nl": "Bankrekening",
        "de": "Bankkonto",
        "en": "Bank Account"
    },
    "cash_account": {
        "fr": "Caisse Espèces",
        "nl": "Kasgeld",
        "de": "Barkasse",
        "en": "Cash Account"
    },
    "total_treasury": {
        "fr": "Trésorerie Totale",
        "nl": "Totale Kas/Bank",
        "de": "Gesamte Finanzmittel",
        "en": "Total Treasury"
    },
    "next_deadline": {
        "fr": "Prochaine Échéance",
        "nl": "Eerstvolgende Deadline",
        "de": "Nächste Fälligkeit",
        "en": "Next Deadline"
    },
    "recent_transactions": {
        "fr": "Dernières Écritures du Livre-Journal :",
        "nl": "Laatste Inschrijvingen in het Boek:",
        "de": "Letzte Journaleinträge:",
        "en": "Recent Journal Entries:"
    },
    "journal_operations": {
        "fr": "Encodage et Opérations du Journal :",
        "nl": "Invoer en Boekverwerking:",
        "de": "Erfassung und Journaloperationen:",
        "en": "Journal Operations and Entry:"
    },
    "entry_cash_bank": {
        "fr": "Saisie Caisse / Banque",
        "nl": "Invoer Kas / Bank",
        "de": "Erfassung Kasse / Bank",
        "en": "Cash / Bank Entry"
    },
    "import_statement": {
        "fr": "Importer Extrait (CSV/OFX)",
        "nl": "Uittreksel Importeren (CSV/OFX)",
        "de": "Kontoauszug Importieren (CSV/OFX)",
        "en": "Import Statement (CSV/OFX)"
    },
    "import_presets": {
        "fr": "Modèles d'Importation",
        "nl": "Importsjablonen",
        "de": "Importvorlagen",
        "en": "Import Models"
    },
    "motifs_and_categories": {
        "fr": "Motifs et Catégories",
        "nl": "Redenen en Categorieën",
        "de": "Motive und Kategorien",
        "en": "Reasons and Categories"
    },
    "search_and_filters": {
        "fr": "Recherche et Filtres",
        "nl": "Zoeken en Filters",
        "de": "Suche und Filter",
        "en": "Search and Filters"
    },
    "missing_vouchers": {
        "fr": "Suivi Pièces Manquantes",
        "nl": "Ontbrekende Stukken Opvolgen",
        "de": "Fehlende Belege Nachverfolgen",
        "en": "Missing Vouchers Follow-up"
    },
    "renumber_journal": {
        "fr": "Renuméroter le Journal",
        "nl": "Boek Hernummeren",
        "de": "Journal Umnummerieren",
        "en": "Renumber Journal"
    },
    "edit_transaction": {
        "fr": "Modifier une écriture",
        "nl": "Inschrijving Bewerken",
        "de": "Eintrag Bearbeiten",
        "en": "Edit Transaction"
    },
    "delete_transaction": {
        "fr": "Supprimer une écriture",
        "nl": "Inschrijving Verwijderen",
        "de": "Eintrag Löschen",
        "en": "Delete Transaction"
    },
    "quick_search_placeholder": {
        "fr": "Filtrer rapidement le journal par tiers, motif, montant, note...",
        "nl": "Snel filteren op tegenpartij, reden, bedrag, nota...",
        "de": "Schnellfiltern nach Partei, Motiv, Betrag, Notiz...",
        "en": "Quick filter by party, reason, amount, note..."
    },

    # Specific Action Buttons across Views
    "add_member": {"fr": "Ajouter un Membre", "nl": "Lid Toevoegen", "de": "Mitglied Hinzufügen", "en": "Add Member"},
    "edit_member": {"fr": "Modifier un Membre", "nl": "Lid Bewerken", "de": "Mitglied Bearbeiten", "en": "Edit Member"},
    "delete_member": {"fr": "Supprimer un Membre", "nl": "Lid Verwijderen", "de": "Mitglied Löschen", "en": "Delete Member"},
    "print_dues_call": {"fr": "Imprimer Appel Cotisation", "nl": "Bijdrageverzoek Afdrukken", "de": "Beitragsaufruf Drucken", "en": "Print Dues Call"},
    "generate_member_register": {"fr": "Générer Registre Membres", "nl": "Ledenregister Genereren", "de": "Mitgliederregister Erstellen", "en": "Generate Member Register"},
    "export_contacts": {"fr": "Export Contacts", "nl": "Contacten Exporteren", "de": "Kontakte Exportieren", "en": "Export Contacts"},

    "launch_campaign": {"fr": "Lancer Campagne (CSV)", "nl": "Campagne Starten (CSV)", "de": "Aktion Starten (CSV)", "en": "Launch Campaign (CSV)"},
    "reconcile_payments": {"fr": "Rapprocher Paiements", "nl": "Betalingen Afstemmen", "de": "Zahlungen Abgleichen", "en": "Reconcile Payments"},
    "supplier_summary": {"fr": "Synthèse Fournisseur", "nl": "Leveranciersoverzicht", "de": "Lieferantenübersicht", "en": "Supplier Summary"},
    "close_campaign": {"fr": "Clôturer Campagne", "nl": "Campagne Afsluiten", "de": "Aktion Abschließen", "en": "Close Campaign"},
    "delete_campaign": {"fr": "Supprimer Campagne / Bon", "nl": "Campagne / Bestelling Verwijderen", "de": "Aktion / Bestellung Löschen", "en": "Delete Campaign / Order"},
    "nomad_export": {"fr": "Export Nomade", "nl": "Mobiele Export", "de": "Mobiler Export", "en": "Nomad Export"},
    "nomad_merge": {"fr": "Fusion Nomade", "nl": "Mobiele Samenvoeging", "de": "Mobile Zusammenführung", "en": "Nomad Merge"},

    "open_counter": {"fr": "Ouvrir Comptoir", "nl": "Kassa Openen", "de": "Kasse Öffnen", "en": "Open Counter"},
    "direct_sale": {"fr": "Encaissement Direct", "nl": "Directe Ontvangst", "de": "Direkteinzahlung", "en": "Direct Sale"},
    "counter_close": {"fr": "Clôture et comptage", "nl": "Kassa Afsluiten", "de": "Kassenabschluss", "en": "Close Counter"},

    "attach_doc": {"fr": "Joindre un Document", "nl": "Document Toevoegen", "de": "Dokument Anhängen", "en": "Attach Document"},
    "manage_categories": {"fr": "Gérer les Catégories", "nl": "Categorieën Beheren", "de": "Kategorien Verwalten", "en": "Manage Categories"},
    "save_exercise": {"fr": "Sauvegarder Exercice", "nl": "Boekjaar Opslaan", "de": "Geschäftsjahr Speichern", "en": "Save Fiscal Year"},
    "sha256_fingerprint": {"fr": "Empreinte SHA-256", "nl": "SHA-256 Vingerafdruk", "de": "SHA-256 Fingerabdruck", "en": "SHA-256 Fingerprint"},
    "cloud_backup": {"fr": "Sauvegarde Cloud", "nl": "Cloud Back-up", "de": "Cloud-Sicherung", "en": "Cloud Backup"},

    # Governance
    "draft_ag_minutes": {"fr": "Rédaction PV d'AG", "nl": "AV-Notulen Opstellen", "de": "GV-Protokoll Erstellen", "en": "Draft AG Minutes"},
    "publish_gazette": {"fr": "Publier au Moniteur Belge", "nl": "Publiceren in Staatsblad", "de": "Im Staatsblatt Veröffentlichen", "en": "Publish in Gazette"},
    "legal_calendar": {"fr": "Calendrier Échéances Légales", "nl": "Wettelijke Kalender", "de": "Gesetzlicher Kalender", "en": "Legal Deadlines Calendar"},
    "ubo_administrators": {"fr": "Registre Administrateurs UBO", "nl": "UBO-Bestuurdersregister", "de": "UBO-Verwalterregister", "en": "UBO Register"},

    # Satellites
    "vat_franchise_calc": {"fr": "Calculateur Franchise TVA", "nl": "Btw-Kleine Onderneming", "de": "MwSt.-Kleinunternehmer", "en": "VAT Franchise Calculator"},
    "patrimony_tax_calc": {"fr": "Calculateur Taxe Patrimoine IPM", "nl": "Rechtspersonenbelasting", "de": "Körperschaftsteuer", "en": "Patrimony Tax Calculator"},
    "volunteers_calc": {"fr": "Plafonds Indemnités Volontaires", "nl": "Vrijwilligersvergoedingen", "de": "Ehrenamtsfreibeträge", "en": "Volunteer Allowances"},
    "depreciation_calc": {"fr": "Calculateur Amortissements", "nl": "Afschrijvingstabel", "de": "Afschreibungstabelle", "en": "Depreciation Schedule"},

    # Reports
    "full_journal_pdf": {"fr": "Livre-Journal PDF (Paysage)", "nl": "Volledig Boek PDF", "de": "Vollständiges Journal PDF", "en": "Full Journal PDF"},
    "annex_8_pdf": {"fr": "Recettes et Dépenses (Annexe 8 PDF)", "nl": "Resultatenrekening (Bijlage 8 PDF)", "de": "Erfolgsrechnung (Anlage 8 PDF)", "en": "Income and Expense (Annex 8 PDF)"},
    "annex_7_pdf": {"fr": "État du Patrimoine (Annexe 7 PDF)", "nl": "Staat van het Vermogen (Bijlage 7 PDF)", "de": "Vermögensaufstellung (Anlage 7 PDF)", "en": "Assets Statement (Annex 7 PDF)"},

    # Financial & Legal Terms
    "income": {
        "fr": "Recette",
        "nl": "Ontvangst",
        "de": "Einnahme",
        "en": "Income / Revenue"
    },
    "expense": {
        "fr": "Dépense",
        "nl": "Uitgave",
        "de": "Ausgabe",
        "en": "Expense"
    },
    "balance": {
        "fr": "Solde",
        "nl": "Saldo",
        "de": "Saldo",
        "en": "Balance"
    },
    "net_result": {
        "fr": "Résultat Net",
        "nl": "Netto Resultaat",
        "de": "Nettoergebnis",
        "en": "Net Result"
    },
    "bank": {
        "fr": "Banque",
        "nl": "Bank",
        "de": "Bank",
        "en": "Bank"
    },
    "cash": {
        "fr": "Caisse",
        "nl": "Kas",
        "de": "Kasse",
        "en": "Cash"
    },
    "annex_8": {
        "fr": "Compte de Résultats (Annexe 8)",
        "nl": "Resultatenrekening (Bijlage 8)",
        "de": "Erfolgsrechnung (Anlage 8)",
        "en": "Income Statement (Annex 8)"
    },
    "annex_7": {
        "fr": "État du Patrimoine (Annexe 7)",
        "nl": "Staat van het Vermogen (Bijlage 7)",
        "de": "Vermögensaufstellung (Anlage 7)",
        "en": "Statement of Assets (Annex 7)"
    },
    "official_gazette": {
        "fr": "Moniteur Belge",
        "nl": "Belgisch Staatsblad",
        "de": "Belgisches Staatsblatt",
        "en": "Belgian Official Gazette"
    },
    "ubo_register": {
        "fr": "Registre UBO",
        "nl": "UBO-register",
        "de": "UBO-Register",
        "en": "UBO Register"
    },
    "general_assembly": {
        "fr": "Assemblée Générale",
        "nl": "Algemene Vergadering",
        "de": "Hauptversammlung",
        "en": "General Assembly"
    },
    "minutes": {
        "fr": "Procès-Verbal",
        "nl": "Proces-Verbaal",
        "de": "Protokoll",
        "en": "Minutes of Meeting"
    },

    # Settings & Theme
    "visual_theme": {
        "fr": "Thème Visuel de l'Application",
        "nl": "Visueel Thema van de Applicatie",
        "de": "Visuelles Thema der Anwendung",
        "en": "Application Visual Theme"
    },
    "interface_language": {
        "fr": "Langue de l'Interface et Localisation",
        "nl": "Interfacetaal en Lokalisatie",
        "de": "Schnittstellensprache und Lokalisierung",
        "en": "Interface Language and Localization"
    },
    "display_options": {
        "fr": "Options d'Affichage et Personnalisation Globales",
        "nl": "Weergaveopties en Algemene Aanpassingen",
        "de": "Anzeigeoptionen und Globale Anpassungen",
        "en": "Display Options and Global Customization"
    },
    "help_and_shortcuts": {
        "fr": "Aide et Raccourcis Clavier (Navigation Rapide)",
        "nl": "Hulp en Sneltoetsen (Snelle Navigatie)",
        "de": "Hilfe und Tastaturkürzel (Schnellnavigation)",
        "en": "Help and Keyboard Shortcuts (Quick Navigation)"
    },
    "active_exercise": {
        "fr": "Exercice Actif",
        "nl": "Actief Boekjaar",
        "de": "Aktives Geschäftsjahr",
        "en": "Active Fiscal Year"
    },
    "frozen_exercise": {
        "fr": "Exercice Gelé",
        "nl": "Bevroren Boekjaar",
        "de": "Eingefrorenes Geschäftsjahr",
        "en": "Frozen Fiscal Year"
    }
}


class I18nManager:
    """
    Gestionnaire centralisé d'internationalisation et de localisation (FR / NL / DE / EN).
    """
    _active_translator = None

    @classmethod
    def get_supported_languages(cls) -> Dict[str, str]:
        """Retourne le dictionnaire des langues supportées et leurs libellés."""
        return dict(SUPPORTED_LANGUAGES)

    @classmethod
    def get_current_language(cls) -> str:
        """Récupère la langue actuellement configurée dans l'application."""
        lang = ConfigManager.get("language", "fr")
        if lang not in SUPPORTED_LANGUAGES:
            return "fr"
        return lang

    @classmethod
    def set_language(cls, lang_code: str) -> str:
        """Définit la langue de l'application et l'enregistre dans la configuration."""
        clean_code = str(lang_code or "fr").lower().strip()
        if clean_code not in SUPPORTED_LANGUAGES:
            clean_code = "fr"
        ConfigManager.set("language", clean_code)
        return clean_code

    @classmethod
    def tr(cls, key: str, lang: Optional[str] = None) -> str:
        """
        Traduit une clé selon la langue spécifiée ou la langue configurée.
        Repli sur le français puis la clé d'origine si non trouvée.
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
    def get_entity_acronym(cls, lang: Optional[str] = None) -> str:
        """Retourne l'acronyme officiel de l'association (ASBL, VZW, WBO, NPO)."""
        target_lang = lang or cls.get_current_language()
        return ENTITY_ACRONYMS.get(target_lang, "ASBL")

    @classmethod
    def get_entity_full_name(cls, lang: Optional[str] = None) -> str:
        """Retourne la dénomination légale complète de l'association."""
        target_lang = lang or cls.get_current_language()
        return ENTITY_FULL_NAMES.get(target_lang, "Association sans but lucratif")

    @classmethod
    def apply_qt_translator(cls, app=None, lang_code: str = None) -> bool:
        """
        Recharge et applique dynamiquement le fichier QTranslator (.qm) pour la langue spécifiée.
        Mise à jour directe dans la boucle Qt.
        """
        try:
            from ui.qt_compat import QApplication, QLocale, QTranslator
        except ImportError:
            return False

        app = app or QApplication.instance()
        if not app:
            return False

        target_lang = lang_code or cls.get_current_language()
        locale_map = {
            "fr": (QLocale.French, QLocale.Belgium, "qtbase_fr"),
            "nl": (QLocale.Dutch, QLocale.Belgium, "qtbase_nl"),
            "de": (QLocale.German, QLocale.Belgium, "qtbase_de"),
            "en": (QLocale.English, QLocale.UnitedKingdom, "qtbase_en")
        }
        loc_lang, loc_country, qm_name = locale_map.get(target_lang, (QLocale.French, QLocale.Belgium, "qtbase_fr"))
        QLocale.setDefault(QLocale(loc_lang, loc_country))

        if cls._active_translator is not None:
            try:
                app.removeTranslator(cls._active_translator)
            except Exception:
                pass

        translator = QTranslator()
        cls._active_translator = translator

        base_dir = Path(__file__).resolve().parent.parent.parent
        embedded_qm = base_dir / "assets" / "i18n" / f"{qm_name}.qm"

        loaded = False
        if embedded_qm.exists():
            loaded = translator.load(str(embedded_qm))

        if not loaded and hasattr(app, "libraryPaths"):
            for p in app.libraryPaths():
                tr_path = Path(p) / "translations"
                if translator.load(qm_name, str(tr_path)):
                    loaded = True
                    break

        if loaded:
            app.installTranslator(translator)
        return loaded
