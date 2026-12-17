# Architecture du Projet ASB€L

Ce document décrit l'organisation technique d'ASB€L : couches, modules, cycle de vie d'un exercice et polices. Il ne répète pas les autres documents :

- [`README.md`](README.md) (et ses traductions) : présentation, installation, fonctionnalités, crédits.
- [`CONVENTIONS.md`](CONVENTIONS.md) : règles de code, de nommage, d'internationalisation, données persistées et règles métier.

## Principes fondamentaux

1. **Séparation des couches (Core vs UI)** : Le module `core` ne contient aucune dépendance vers des composants graphiques (PySide6/PyQt6). Toute l'interface utilisateur réside exclusivement dans `ui/`.
2. **Single Responsibility Principle (SRP)** : Chaque fichier a une responsabilité unique et clairement identifiée.
3. **Persistance Autonome (.asbel)** : L'ensemble des données d'un exercice comptable est stocké dans un conteneur `.asbel` (archive ZIP compressée), accompagné d'un contrôle d'intégrité SHA-256. Aucune donnée ne quitte l'ordinateur.
4. **Un objet, un chemin d'import** : chaque objet s'importe depuis le module qui le définit, sans façade ni réexportation.
5. **Règles transverses dans `CONVENTIONS.md`** : types monétaires (`Decimal`), interface sans émoji, internationalisation, nommage et JSON y sont détaillés et ne sont pas répétés ici.
6. **Un document à jour** : tout module, manager ou format de fichier ajouté, renommé ou supprimé est répercuté dans l'arbre des dossiers, dans la section « Formats de fichiers » et dans la table « Où trouver quoi » ci-dessous. Ce document doit permettre de localiser n'importe quelle fonctionnalité sans parcourir le code.

---

## Organisation des dossiers

```text
asbel/
├── main.py                    # Point d'entrée de l'application
├── README.md                  # Documentation utilisateur et guide de démarrage (anglais)
├── README.fr.md               # Idem en français
├── README.nl.md               # Idem en néerlandais
├── README.de.md               # Idem en allemand
├── ARCHITECTURE.md            # Manuel d'architecture technique
├── CONVENTIONS.md             # Conventions de code, i18n et règles métier
├── assets/                    # Ressources embarquées
│   ├── fonts/                 # Polices TTF/OTF : Andika (interface) et Hack (chasse fixe), avec leurs licences (OFL.txt, LICENSE.md)
│   ├── icons/                 # Icônes de contrôles (cases, flèches) et bibliothèque Lucide SVG (licence dans lucide/LICENSE)
│   ├── i18n/                  # Traductions Qt (.qm) FR / NL / DE / EN
│   └── models/                # Schémas explicatifs des modèles de bons de commande
├── core/                      # Moteur métier (aucune dépendance Qt)
│   ├── calculators/           # Calculateurs réglementaires belges (TVA, IPM, volontaires, amortissements), importés directement
│   │   └── regulatory.py      # VATCalculator (franchise TVA) et HeritageTaxCalculator (IPM)
│   ├── managers/              # Managers métier
│   │   ├── session.py         # SessionManager : dossier de travail temporaire, sauvegardes .bak, journal de session
│   │   ├── container.py       # AsbelContainerManager : création, extraction et contrôle d'intégrité des .asbel
│   │   ├── config.py          # ConfigManager : préférences de l'utilisateur (config.json), mises en cache
│   │   ├── fiscal_year.py     # FiscalYearManager : totaux, report à nouveau, gel et dégel d'un exercice
│   │   ├── i18n.py            # I18nManager et dictionnaire TRANSLATIONS (FR / NL / DE / EN)
│   │   ├── pcmn.py            # PCMNManager : chargement des comptes, libellés traduits, suggestion de compte
│   │   ├── pdf_report.py      # Rapports PDF (ReportLab) et pagination « Page X sur Y »
│   │   ├── bank_parser.py     # Import des extraits bancaires et modèles d'importation (presets)
│   │   ├── bank_statements.py # Extraits bancaires
│   │   ├── dues_reconciliation.py # Rapprochement des cotisations
│   │   ├── journal_numbering.py # Numérotation du livre-journal
│   │   ├── budget.py          # Budget
│   │   ├── campaign.py        # Campagnes
│   │   ├── nomad.py           # NomadManager : création et fusion des fichiers nomades .pasbel
│   │   ├── order_form.py      # Bons de commande
│   │   ├── governance.py      # Gouvernance (assemblées, résolutions)
│   │   ├── member.py          # Membres
│   │   ├── fixed_assets.py    # Immobilisations et amortissements
│   │   └── legal_calendar.py  # LegalCalendarManager : échéances légales et tableau de bord
│   ├── models/                # Modèles de données typés (dataclasses, Decimal), sans texte par défaut
│   │   ├── campaign.py        # Campagnes
│   │   ├── counter.py         # Comptoir
│   │   ├── deadline.py        # Échéances légales
│   │   ├── fixed_asset.py     # Immobilisations
│   │   ├── governance.py      # Gouvernance et règles de vote
│   │   ├── import_preset.py   # Modèles d'importation bancaire
│   │   ├── journal_entry.py   # Écritures du livre-journal
│   │   └── member.py          # Membres
│   ├── regulatory/            # pcmn_asbel.json : classe de chaque compte du PCMN légal
│   ├── sepa/                  # qr_generator.py : payload EPC-SEPA et QR Code en Python pur (ISO/IEC 18004)
│   └── utils/                 # Utilitaires partagés entre couches
│       ├── filenames.py       # Noms des fichiers de données du conteneur
│       ├── session_files.py   # Lecture et écriture JSON (read_session_json, write_session_json, read_json_file)
│       ├── money.py           # to_money, to_decimal, quantize_money
│       ├── encryption.py      # Chiffrement par mot de passe des conteneurs (DecryptionError)
│       ├── entry_ids.py       # next_entry_id : numérotation des écritures du livre-journal
│       ├── organization.py    # Métadonnées de l'association
│       ├── validators.py      # Validateurs (BCE, IBAN, communication structurée, NRN)
│       ├── structured_reference.py # normalize_reference : communication structurée
│       ├── supporting_docs.py # Noms et renommage des pièces justificatives
│       ├── pdf_fonts.py       # Polices des rapports PDF
│       ├── formatters.py      # Conversion de données et aides à l'import
│       └── mailto.py          # Construction des liens mailto:
├── ui/                        # Interface utilisateur (PySide6 / PyQt6)
│   ├── qt_compat.py           # Point d'entrée unique des imports Qt, avec repli gracieux si Qt est absent
│   ├── components/            # Composants graphiques réutilisables
│   │   ├── material_table.py  # MaterialTable (avec dépôt de fichiers)
│   │   ├── responsive_grid.py # ResponsiveGrid
│   │   ├── responsive_scroll.py # BaseResponsiveView : classe de base des vues, défilement vertical sans défilement horizontal
│   │   ├── stat_card.py       # StatCard
│   │   ├── status_badge.py    # StatusBadge
│   │   ├── dialog_manager.py  # Façade de DialogManager : doublon à supprimer (CONVENTIONS §8)
│   │   ├── sidebar.py         # Façade de SidebarManager : doublon à supprimer (CONVENTIONS §8)
│   │   └── table_manager.py   # Façade de TableManager : doublon à supprimer (CONVENTIONS §8)
│   ├── dialogs/               # Dialogues d'encodage et fenêtres modales
│   │   ├── messages.py        # show_message, ask_confirmation
│   │   ├── fiscal_year_wizard.py # Assistant d'exercice
│   │   ├── journal_dialogs.py # Écritures du livre-journal
│   │   ├── bank_statement_dialogs.py # Extraits bancaires
│   │   ├── import_preset_dialogs.py # Modèles d'importation bancaire
│   │   ├── payment_dialogs.py # Paiements
│   │   ├── member_dialogs.py  # Membres
│   │   ├── campaign_dialogs.py # Campagnes
│   │   ├── counter_dialogs.py # Comptoir
│   │   ├── nomad_dialogs.py   # Fichiers nomades .pasbel
│   │   ├── governance_dialogs.py # Gouvernance
│   │   ├── legal_dialogs.py   # Échéances légales
│   │   ├── budget_dialogs.py  # Budget
│   │   ├── document_dialogs.py # Pièces justificatives et documents
│   │   ├── reasons_dialog.py  # Motifs
│   │   ├── detail_dialogs.py  # Fenêtres de détail
│   │   ├── search_dialogs.py  # Recherche
│   │   └── password_dialogs.py # Mots de passe des conteneurs chiffrés
│   ├── managers/              # Managers graphiques
│   │   ├── theme.py           # ThemeManager : couleurs, polices, contrastes, palette (clair, sombre, haute lisibilité)
│   │   ├── icons.py           # IconManager, get_icon, get_hd_action_icon : icônes Lucide adaptées au thème
│   │   ├── factory.py         # create_button et autres fabriques de widgets
│   │   ├── table.py           # TableManager : création et remplissage des tableaux
│   │   ├── dialog.py          # DialogManager : fenêtres modales thématisées
│   │   ├── notification.py    # NotificationManager : messages, confirmations, toasts
│   │   ├── sidebar.py         # SidebarManager : barre latérale repliable
│   │   ├── translator.py      # TranslatorManager : traductions Qt (assets/i18n/*.qm)
│   │   ├── form.py            # FormManager : validation visuelle des formulaires
│   │   ├── export.py          # ExportManager : exports CSV, Excel, PDF, texte et presse-papier
│   │   ├── print.py           # PrintManager : aperçu et impression de documents
│   │   ├── filter.py          # SearchFilterManager : recherche et filtres multicritères
│   │   ├── help.py            # HelpManager : aide contextuelle, guides réglementaires, raccourcis
│   │   ├── responsive.py      # ResponsiveManager : points de rupture et comportement adaptatif
│   │   └── shortcut.py        # Raccourcis clavier
│   ├── styles/                # Feuille de style QSS centralisée (thèmes clair, sombre, haute lisibilité)
│   │   └── theme.py           # Façade de ThemeManager : doublon à supprimer (CONVENTIONS §8)
│   ├── utils/                 # Utilitaires qui utilisent Qt
│   │   ├── assets.py          # Chemins, polices, icône de fenêtre
│   │   ├── background.py      # Tâches en arrière-plan
│   │   ├── factory.py         # Façade de UIFactory : doublon à supprimer (CONVENTIONS §8)
│   │   └── system.py          # Ouverture de fichiers et de dossiers avec l'application par défaut
│   └── views/                 # Les 10 vues principales et main_window.py (fenêtre principale)
│       ├── main_window.py     # Fenêtre principale
│       ├── dashboard_view.py  # Tableau de bord
│       ├── journal_view.py    # Livre-journal
│       ├── members_dues_view.py # Membres et cotisations
│       ├── campaigns_view.py  # Campagnes
│       ├── counter_view.py    # Comptoir
│       ├── governance_view.py # Gouvernance
│       ├── documents_archive_view.py # Archive des documents
│       ├── regulatory_tools_view.py # Outils réglementaires
│       ├── reports_view.py    # Rapports
│       └── settings_view.py   # Paramètres
└── tests/                     # Suite de tests automatisés
    ├── conftest.py            # QApplication unique pour la session, dialogues modaux bloquants neutralisés
    ├── unit/                  # Tests unitaires ciblés par composant
    ├── integration/           # Tests d'intégration (conteneurs, interface)
    └── static/                # Contrôle de syntaxe AST et présence des ressources
```

---

## Dépendances entre couches

```text
ui/views ──► ui/dialogs ──► ui/managers, ui/components, ui/utils
    │              │                  │
    └──────────────┴──────────────────┴──►  core/ (managers, calculators, models, utils)
```

- `ui/` appelle `core/` ; `core/` n'appelle jamais `ui/`. Une fonction du `core` qui ouvre une boîte de dialogue est une erreur d'architecture.
- Les imports Qt de `ui/` passent par `ui/qt_compat.py`, qui choisit PySide6 ou PyQt6.
- Les utilitaires partagés entre couches sont dans `core/utils/` ; ceux qui utilisent Qt vont dans `ui/utils/`.
- Un traitement long s'exécute avec `run_in_background` (`ui/utils/background.py`) pour ne pas bloquer l'interface.

---

## Cycle de vie d'un exercice

1. **Ouverture** : `AsbelContainerManager` extrait le conteneur `.asbel` (archive ZIP) dans le dossier de travail temporaire géré par `SessionManager`.
2. **Travail** : les vues lisent et écrivent les fichiers JSON de la session avec `read_session_json` et `write_session_json`, sous les noms définis dans `core/utils/filenames.py`. `SessionManager` crée des sauvegardes de sécurité (`.bak`) et fournit le journal de session.
3. **Enregistrement** : le dossier de travail est empaqueté dans un conteneur `.asbel`. Son intégrité (SHA-256) se vérifie avec `AsbelContainerManager.validate_container_integrity`.
4. **Calculs et gel** : `FiscalYearManager` calcule les totaux et le report à nouveau, et gèle l'exercice (lecture seule).
5. **Fermeture** : `SessionManager.cleanup()` nettoie le dossier temporaire.

La liste des fichiers du conteneur et leurs constantes figure dans `CONVENTIONS.md` (chapitre 6). Les préférences de l'utilisateur (langue, thème...) restent hors conteneur, dans `config.json`, via `ConfigManager`.

---

## Formats de fichiers

| Extension | Rôle | Contenu |
| :--- | :--- | :--- |
| `.asbel` | Conteneur complet d'un exercice comptable | Tous les fichiers de données listés dans `CONVENTIONS.md` (chapitre 6) : journal, membres, échéances, gouvernance, budget, campagnes, comptoir, documents... |
| `.pasbel` | Fichier nomade, version « light » du `.asbel` | Uniquement les données nécessaires aux campagnes et au comptoir. Il sert à transporter ces données hors de l'exercice complet, sans y embarquer le reste (journal, membres, gouvernance...). |

Les `.pasbel` sont gérés par `NomadManager` (`core/managers/nomad.py`) et par `ui/dialogs/nomad_dialogs.py` (tests : `tests/unit/test_nomad.py`). L'extension est la constante `NOMAD_EXTENSION` de `core/utils/filenames.py`.

- `NomadManager.create_package(target_path)` crée le fichier `.pasbel`. Il réserve pour cela un bloc de 1000 références structurées (`NOMAD_VCS_BLOCK`).
- `NomadManager.merge_package(package_path)` fusionne un `.pasbel` dans la session active et renvoie des compteurs.
- `NomadManager.is_partial()` indique si la session est un conteneur partiel.
- Les données concernées sont celles des constantes `CAMPAIGNS_FILE`, `COUNTER_TICKETS_FILE` et `COUNTER_SESSION_FILE` de `core/utils/filenames.py`. Les anciens fichiers `campaign_export.json` et `counter_export.json` n'existent plus.

Contenu d'un `.pasbel` (archive ZIP produite par `AsbelContainerManager.pack_asbel`, comme un `.asbel`) :

| Fichier | Contenu |
| :--- | :--- |
| `meta.json` | Identité de l'association (`org_name`, `cbe_number`, `iban`, `year`), drapeau `partial` à `true`, bloc de références structurées réservé à l'appareil (`vcs_counter` et `vcs_limit`) et préfixe des tickets (`ticket_prefix`, de la forme `N1`, `N2`...). |
| `campaigns.json` | Uniquement les commandes non clôturées de l'exercice principal. |
| `counter_tickets.json` | Vide à la création : les tickets sont encodés sur l'appareil nomade. |
| `counter_session.json` | Session de comptoir de l'exercice principal, si elle existe. |

Règles de fonctionnement :

- **Pas de chiffrement ni de version** : `create_package` n'appelle pas `pack_asbel` avec un mot de passe, et `meta.json` ne porte pas de `format_version` (voir la tâche 1.2 de `PLAN_NETTOYAGE.md`).
- **Réservation** : chaque création réserve `NOMAD_VCS_BLOCK` (1000) références structurées dans l'exercice principal avec `reserve_references`, et incrémente `nomad_count` dans son `meta.json`. Les références générées sur l'appareil nomade ne peuvent donc pas entrer en conflit avec celles de l'exercice principal.
- **Fusion** : `merge_package` refuse un fichier qui n'est pas nomade (clé `nm_not_nomad`) ou dont l'année diffère de l'exercice actif (clé `nm_wrong_year`). Les commandes sont fusionnées champ par champ avec `CampaignManager.merge_orders`. Les tickets sont ajoutés si leur `ticket_id` est inconnu. La session du comptoir du fichier n'est reprise que si l'exercice n'a pas de session ouverte (`status` égal à `open`).
- **Ouverture directe** : « Ouvrir » accepte aussi les `.pasbel` (clé `mw_open_filter`). La fenêtre principale affiche alors le statut `mw_status_partial` et signale que les autres modules sont indisponibles (clé `mw_partial_module`).

---

## Où trouver quoi

| Besoin | Emplacement |
| :--- | :--- |
| Ajouter ou modifier un texte affiché | `TRANSLATIONS` dans `core/managers/i18n.py` (4 langues), lu avec `I18nManager.tr()` |
| Libellé d'un compte du PCMN | Clé `pcmn_<code>` de `TRANSLATIONS`, lue par `PCMNManager.get_account_name()` |
| Nom d'un fichier de données | `core/utils/filenames.py` |
| Lire ou écrire un JSON de la session | `core/utils/session_files.py` (`read_session_json`, `write_session_json`, `read_json_file`) |
| Convertir ou arrondir un montant | `core/utils/money.py` (`to_money`, `to_decimal`, `quantize_money`) |
| Préférences de l'utilisateur (langue, thème, échelle des polices) | `core/managers/config.py` (`ConfigManager`, fichier `config.json`) |
| Dossier de travail, sauvegardes `.bak`, journal de session | `core/managers/session.py` (`SessionManager`) |
| Ouvrir, enregistrer, contrôler un `.asbel` | `core/managers/container.py` (`AsbelContainerManager`) |
| Chiffrer ou déchiffrer un conteneur | `core/utils/encryption.py` |
| Totaux, report à nouveau, gel d'un exercice | `core/managers/fiscal_year.py` (`FiscalYearManager`) |
| Échéances légales et tableau de bord | `core/managers/legal_calendar.py` (`LegalCalendarManager`) |
| Calculs TVA, IPM, volontaires, amortissements | `core/calculators/` |
| Immobilisations | `core/models/fixed_asset.py`, `core/managers/fixed_assets.py` |
| Règles de vote et gouvernance | `core/models/governance.py` |
| Import des extraits bancaires | `core/managers/bank_parser.py` |
| QR Code de paiement SEPA | `core/sepa/qr_generator.py` |
| Rapports PDF | `core/managers/pdf_report.py`, polices dans `core/utils/pdf_fonts.py` |
| Pièces justificatives (noms, renommage) | `core/utils/supporting_docs.py` |
| Validation (BCE, IBAN, communication structurée, NRN) | `core/utils/validators.py` |
| Numéro d'une nouvelle écriture | `core/utils/entry_ids.py` |
| Numérotation du livre-journal | `core/managers/journal_numbering.py` |
| Extraits bancaires (rapprochement) | `core/managers/bank_statements.py`, `ui/dialogs/bank_statement_dialogs.py` |
| Rapprochement des cotisations | `core/managers/dues_reconciliation.py`, `ui/views/members_dues_view.py` |
| Membres | `core/models/member.py`, `core/managers/member.py`, `ui/dialogs/member_dialogs.py` |
| Campagnes | `core/models/campaign.py`, `core/managers/campaign.py`, `ui/views/campaigns_view.py`, `ui/dialogs/campaign_dialogs.py` |
| Comptoir | `core/models/counter.py`, `ui/views/counter_view.py`, `ui/dialogs/counter_dialogs.py` |
| Fichiers nomades `.pasbel` | `core/managers/nomad.py`, `ui/dialogs/nomad_dialogs.py` |
| Bons de commande | `core/managers/order_form.py` |
| Budget | `core/managers/budget.py`, `ui/dialogs/budget_dialogs.py` |
| Assemblées, résolutions, convocations | `core/managers/governance.py`, `ui/views/governance_view.py`, `ui/dialogs/governance_dialogs.py` |
| Liens mailto | `core/utils/mailto.py` |
| Aide, raccourcis clavier | `ui/managers/help.py`, `ui/managers/shortcut.py` |
| Importer Qt | `ui/qt_compat.py` |
| Couleurs, polices, contrastes, thèmes | `ui/managers/theme.py` (`ThemeManager`) |
| Icônes | `ui/managers/icons.py` (`get_icon`, `get_hd_action_icon`) |
| Créer un bouton | `ui/managers/factory.py` (`create_button`) |
| Créer ou remplir un tableau | `ui/managers/table.py` (`TableManager`), composant dans `ui/components/material_table.py` |
| Carte de statistique | `ui/components/stat_card.py` |
| Dialogue modal thématisé | `ui/managers/dialog.py` (`DialogManager`) |
| Message, confirmation, toast | `ui/managers/notification.py` (`NotificationManager`) |
| Validation visuelle d'un formulaire | `ui/managers/form.py` (`FormManager`) |
| Barre latérale et navigation | `ui/managers/sidebar.py` (`SidebarManager`), `ui/views/main_window.py` |
| Chemins des ressources, chargement des polices | `ui/utils/assets.py` |
| Traitement long sans bloquer l'interface | `ui/utils/background.py` (`run_in_background`) |
| Lancer les tests | Section « Tests automatisés » du README ; fichiers dans `tests/` |

---

## Internationalisation

Tout texte affiché passe par `I18nManager.tr()`, qui lit le dictionnaire `TRANSLATIONS` (`core/managers/i18n.py`). `TranslatorManager` installe en plus les traductions Qt (`assets/i18n/*.qm`) pour les boîtes standard de Qt. Les règles détaillées sont dans `CONVENTIONS.md` (chapitre 4).

---

## Tests

Les tests sont répartis en `tests/unit`, `tests/integration` et `tests/static`. La commande de lancement est donnée dans la section « Tests automatisés » du README.

---

## Guide de relecture

| Profil | Où regarder |
| :--- | :--- |
| Développeurs | `core/managers/`, `ui/`, `tests/`, avec les règles de `CONVENTIONS.md`. |
| Comptables | `core/calculators/`, `core/managers/pcmn.py`, `core/regulatory/pcmn_asbel.json` et les clés `pcmn_<code>` de `TRANSLATIONS`, `core/managers/fiscal_year.py`, rapports PDF (`core/managers/pdf_report.py`). |
| Locuteurs natifs | `TRANSLATIONS` dans `core/managers/i18n.py` (chaque clé porte `fr`, `nl`, `de` et `en`) et les README traduits. |

---

## Polices de caractères

Deux polices sont embarquées dans `assets/fonts/` :

| Rôle | Famille | Usage |
| :--- | :--- | :--- |
| `main` | **Andika** | Police de toute l'interface |
| `monospace` | **Hack** | Texte à chasse fixe : empreintes SHA-256, contenu brut des pièces (.txt, .json, .csv) |

Les licences sont détaillées dans la section « Crédits » du README. Les fichiers de licence (`assets/fonts/OFL.txt`, `assets/fonts/LICENSE.md`, `assets/icons/lucide/LICENSE`) doivent rester présents à côté des ressources, car les licences imposent de les redistribuer avec elles.

Aucune police emoji n'est utilisée. Si un fichier de ce type subsiste dans `assets/fonts/`, il doit être supprimé.

### Ordre d'initialisation (voir `main.py`)

1. `load_custom_fonts(app, font_scale)` (`ui/utils/assets.py`) enregistre les fichiers auprès de Qt via `QFontDatabase`. Elle résout ensuite le **nom réel** de chaque famille, car celui déclaré dans le fichier peut différer du nom attendu. Elle affiche enfin un diagnostic dans le terminal, avec des lignes `[ASBEL fonts]`.
2. `ThemeManager.get_theme_qss(...)` génère la feuille de style avec `font-family: "<famille résolue>"`. Il faut un nom de famille unique entre guillemets : une liste du type `'Andika', sans-serif` est lue par Qt comme un nom inexistant. Cette méthode appelle aussi `reapply_app_font()` pour réaffirmer la famille sur `QApplication`.
3. `app.setStyleSheet(...)` applique la feuille de style.

Les polices doivent toujours être chargées **avant** la génération de la feuille de style.

### Utiliser la police à chasse fixe

Dans un widget, il suffit de lui donner l'un des noms d'objet suivants. La règle QSS correspondante applique Hack :

- `QLabel#monoLabel`
- `QLineEdit#monoField`
- `QTextEdit#monoText` et `QPlainTextEdit#monoText`

Dans du HTML affiché par un `QLabel`, utiliser `ThemeManager.get_mono_font_family()`.

### Résolution de problèmes

- Une ligne `[ASBEL fonts] main: Andika (OK, Qt really uses this family)` signifie que le chargement est correct.
- Le diagnostic `diagnose_widget_font(widget, label)` affiche la famille demandée et la famille réellement utilisée par Qt pour un widget affiché.
- Si l'interface garde malgré tout une autre police, chercher un `setStyleSheet(...)` ou un `setFont(...)` appelé plus tard sur la fenêtre principale ou sur des widgets (vue des paramètres, changement de thème ou d'échelle de police).
