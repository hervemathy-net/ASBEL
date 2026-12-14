# PLAN_NETTOYAGE.md — Plan de Correctifs, Risques de Blocage et Optimisations ASB€L

Ce document recense l'intégralité des anomalies, risques de blocage d'interface (UI thread), fuites mémoire et incohérences d'architecture identifiés dans la version v0.7.73, classés du plus critique au moins critique ainsi que les améliorations possibles.

## 0. RÈGLES DE MISE À JOUR (À CONSERVER EN PERMANENCE EN TÊTE DE FICHIER)

Ce fichier recense l'état d'avancement du projet. Mets-le à jour uniquement lorsqu'une tâche complète est terminée et validée (pour éviter le bruit dans Git) :

1. **Nettoyage :** Supprime immédiatement de cette liste toute tâche ou correction entièrement réalisée et fonctionnelle.
2. **Amélioration continue ciblée :** En parcourant le code, évalue s'il est pertinent de refactoriser, simplifier, supprimer du code mort ou optimiser l'existant pour mieux servir les objectifs définis dans `CONVENTIONS.md`.
3. **Prévention de la dérive (Anti-Scope Creep) :** N'ajoute de nouvelles tâches ou idées que si elles apportent une valeur directe et mesurable aux objectifs actuels des modules. Évite la sur-ingénierie, les optimisations prématurées ou les fonctionnalités secondaires non demandées.
4. **Format des ajouts :** Toute nouvelle entrée ajoutée ici doit être concise, actionnable et justifiée par un besoin réel constaté dans le code. Reformule éventuellement le contenu déjà présent.

## 🌐 Priorité 4 : DÉPLOIEMENT TRADUCTION MULTILINGUE (FR / NL / DE / EN)

### 4.1 Couverture incomplète du dictionnaire `TRANSLATIONS`
- **Fichiers concernés** : `core/managers/i18n.py`, `ui/dialogs/*.py`, `ui/views/*.py`.
- **Symptôme** : Plusieurs sous-dialogues et étiquettes de formulaires affichent encore du texte en français brut.
- **Piste de correction** : Étendre le dictionnaire `TRANSLATIONS` (passer de 60 à ~250 clés) et raccorder systématiquement les étiquettes via `I18nManager.tr()`. Une vue ou un dialogue par lot, avec une méthode `retranslate_ui()` pour que l'écran suive le changement de langue.
- **Avancement** : toutes les vues sont terminées (`settings_view.py`, `reports_view.py`, `dashboard_view.py`, `journal_view.py`, `members_dues_view.py`, `campaigns_view.py`, `counter_view.py`, `governance_view.py`, `documents_archive_view.py` et `regulatory_tools_view.py`). Les clés NL et DE n'ont pas été relues par un locuteur de ces langues (relecture jugée acceptée). Les statuts du tableau des rapports sont traduits (`report_status_current`, `report_status_outdated`) ; `TableManager.format_status_item` ne colore pas encore selon `status_type`. Le titre et la date de la prochaine échéance du tableau de bord viennent de `LegalCalendarManager` (en français) : à traduire avec le calendrier légal. Les clés `col_*` (en-têtes de tableau) et `dash_import_*` (import d'extrait, partagé avec le livre-journal) sont à réutiliser dans les dialogues. Les statuts de cotisation, de commande et de ticket de caisse, le mode d'encaissement, la qualité des membres, la nature et le statut des actes de gouvernance et les catégories de documents par défaut sont stockés sous forme de codes indépendants de la langue (`paid`, `pending`, `cash`, `effective`, `ago`, `signed`, `supporting_docs`...) et traduits à l'affichage par les fonctions `get_*_label` des dialogues (`member_dialogs.py`, `campaign_dialogs.py`, `counter_dialogs.py`, `detail_dialogs.py`, `document_dialogs.py`), qui laissent passer les valeurs inconnues ; les catégories de documents ajoutées par l'utilisateur restent stockées telles que saisies. Restent stockés et affichés en français, voir la tâche 4.2 : le format de date « JJ/MM/AAAA » des modèles d'import, les motifs par défaut `DEFAULT_REASONS`, les modèles de motifs `REASON_PRESETS` et les noms de banques des modèles d'import, ainsi que l'échéance créée au départ d'un membre (titre, destinataire, statut et mois, comme le calendrier légal). Le contenu du PDF du procès-verbal (`GovernanceManager.generate_pv_pdf`, résolutions « Décision AG » / « Approuvée », lieu « Siège Social », champ `registry_status` et statut des résolutions) reste en français. Les dialogues ouverts depuis le livre-journal sont traduits (`search_dialogs.py`, `reasons_dialog.py`, `import_preset_dialogs.py`), de même que la saisie d'écriture et la fiche membre (`member_dialogs.py`). Les dialogues ouverts depuis les campagnes (`campaign_dialogs.py`) sont traduits (le contenu du bilan de clôture, les valeurs par défaut « Participant 1 » et « Souscription Événement » et le message renvoyé par `OrderFormPdfExporter` restent en français), de même que ceux du comptoir (`counter_dialogs.py` : le détail des tickets, le nom des articles du catalogue, le nom d'événement par défaut « Bar / Buvette » et le contenu de la feuille de caisse restent en français). Les dialogues ouverts depuis les archives (`document_dialogs.py`) sont traduits (les catégories par défaut sont des codes traduits à l'affichage). Les dialogues des coordonnées de l'association et du calendrier légal (`legal_dialogs.py`) sont traduits, y compris les textes d'action passés à `require_fiscal_year` (le statut, le destinataire et la date des échéances, ainsi que les valeurs par défaut « Votre ASBL », « Administration » et « À réaliser », restent stockés en français ; la description par défaut de l'association est vide, avec un texte indicatif traduit). L'assistant de création d'exercice et la fenêtre `require_fiscal_year` (`fiscal_year_wizard.py`) sont traduits (les valeurs par défaut de `meta.json`, « Votre Nano-ASBL » et « Exercice comptable AAAA », et le nom de fichier proposé restent en français). La visionneuse de pièces justificatives et les fiches de détail (`detail_dialogs.py`) sont traduites : titres, libellés de champs, boutons et messages (les codes stockés, comme les statuts, la qualité, la nature et le mode d'encaissement, sont traduits ; les autres valeurs d'un enregistrement restent telles que stockées). Le dialogue du budget prévisionnel (`budget_dialogs.py`), les messages et dialogues génériques (`messages.py` : doublons d'import, schéma des modèles de bons, filtre de fichier par défaut) et les messages des gestionnaires `print.py`, `export.py` et `table.py` (message vide par défaut) sont traduits (les messages de journalisation restent en français). `notification.py` (filtre de fichier par défaut) et `main_window.py` (titre de fenêtre, infobulles, bandeau de l'exercice, bouton de gel, messages, barre d'état) sont traduits (le nom de fichier proposé « exercice_AAAA.asbel » reste en français). Le contrôle par `grep` des textes en dur restants dans `ui/` est terminé et le chapitre 4 de `CONVENTIONS.md` est à jour. Reste à faire : la tâche 4.2.
- **Règle de longueur des boutons** : elle figure au chapitre 4 de `CONVENTIONS.md` (20 caractères au maximum dans chacune des 4 langues, le détail dans l'infobulle). Rattrapage fait dans `i18n.py` pour `save_language`, `show_shortcuts`, `budget_enter`, `budget_pdf`, `help_view_shortcuts`, `full_journal_pdf`, `annex_8_pdf` et `annex_7_pdf`, avec une infobulle sur chacun de ces boutons (`reports_view.py`, `settings_view.py`, `help.py`), et contrôle automatisé dans `tests/unit/test_factory.py` (il ne voit que les clés passées directement à `create_button`, pas celles passées par variable).

### 4.2 Codes indépendants de la langue pour les valeurs stockées
- **Symptôme** : les fichiers de l'exercice (`members.json`, `campaigns.json`, `counter_tickets.json`, `governance.json`, `documents_meta.json`...) contiennent des textes français comme « Payé » ou « En attente », comparés tels quels dans le code et traduits seulement à l'affichage.
- **Piste de correction** : stocker un code stable (`"paid"`, `"pending"`, `"not_applicable"`...) dans le fichier et dans les comparaisons, et traduire à l'affichage par une clé `I18nManager.tr()`. Aucune lecture de repli : les anciens conteneurs ne sont plus pris en charge (chapitre 6 de `CONVENTIONS.md`). Un domaine par lot, avec test unitaire du modèle ou du manager à chaque fois.
- **Ordre prévu** : 1. statuts de cotisation des membres (fait : codes `paid`, `pending`, `due`, `not_applicable`, y compris la fiche détaillée), 2. qualité des membres (fait : codes `effective`, `director`, `chair`, `treasurer`, `secretary`, `associate`, `honorary`, dans le modèle, les statistiques, le quorum et les PDF), 3. statuts de commande et de ticket (fait : codes `pending`, `delivered`, `paid`, `delivered_paid`, `cancelled`, `paid_transfer` pour les commandes et `collected`, `collected_cash`, `paid_qr`, `initial_float` pour les tickets, y compris la fiche détaillée), 4. mode d'encaissement (fait : codes `cash`, `qr`, `card` dans l'interface du comptoir, y compris la fiche détaillée ; `CounterManager`, jamais utilisé par l'interface, a été supprimé avec son test, ainsi que le code mort `SaleTicket` et `CatalogProduct` de `core/models/counter.py`), 5. nature et statut des actes de gouvernance (fait : codes `ago`, `age`, `ca`, `bureau` pour `kind` et `signed`, `awaiting_signature`, `to_publish` pour `status`, y compris la fiche détaillée ; reste le champ `registry_status` de `GeneralAssembly` et le `status` des résolutions, imprimés dans le PV et encore stockés en français), 6. catégories de documents (fait : codes `supporting_docs`, `statutes_gazette`, `bank_statements`, `members_dues`, `reports_annexes`, `miscellaneous` pour les catégories par défaut, traduites par `get_category_label` ; les catégories ajoutées par l'utilisateur restent stockées telles que saisies), 7. compte « Banque » / « Caisse » et valeurs par défaut du livre-journal (fait : codes `bank` et `cash` via `ACCOUNT_BANK` et `ACCOUNT_CASH` de `core/models/journal_entry.py`, utilisés par le dialogue de saisie, l'import bancaire et `FiscalYearManager`, et traduits à l'affichage par `get_account_label` de `search_dialogs.py` dans le livre-journal et la recherche ; les textes par défaut « Divers », « Opération comptable », « Général » et « Import CSV » sont traduits à la saisie ou à l'import par `I18nManager.tr()`, et les défauts du modèle `JournalEntry` sont vides). Reste à vérifier : les autres consommateurs du champ `account` (tableau de bord, comptoir, rapports PDF).
- **Fin du chantier** : retirer l'exception provisoire du chapitre 4 de `CONVENTIONS.md` pour chaque domaine converti.

---

## 🔧 Priorité 5 : PROBLÈMES FONCTIONNELS CONSTATÉS PENDANT LE RENOMMAGE

Les plus graves sont détaillés ci-dessous. Les autres points figurent en priorité 6.

### 5.6 « PDF » des membres en texte brut
- **Fichiers concernés** : `ui/views/members_dues_view.py` (`_print_dues_call_action`, `_register_pdf_action`).
- **Symptôme** : L'appel de cotisation et le registre des membres sont des fichiers `.pdf` contenant du texte brut, illisibles dans un lecteur PDF. L'année `2026` est écrite en dur dans leur nom.
- **Correction appliquée (à valider)** : la vue appelle `MemberManager.generate_dues_call_pdf` (membre sélectionné) et `generate_official_register_pdf`, avec un sélecteur d'emplacement (`ask_file_path`) et l'année de l'exercice actif. L'export CSV des contacts et le procès-verbal (`governance_view.py`) demandent aussi l'emplacement. À valider : générer chaque document, l'ouvrir dans un lecteur PDF, puis supprimer cette tâche.

### 5.7 Tableau des rapports : validation
- **Correction appliquée (à valider)** : `ReportsView.refresh_data` liste les PDF réellement présents dans `documents/` (nom fixe `<année>-<rapport>.pdf`, année de l'exercice actif) avec un montant calculé en `Decimal` et un statut « À jour » ou « À régénérer ». À valider : générer chaque rapport, contrôler le tableau, modifier le journal puis vérifier le statut « À régénérer ». Supprimer ensuite cette tâche.

---

## 🔍 Priorité 6 : AUTRES PROBLÈMES CONSTATÉS (À VÉRIFIER)

| Fichier | Problème | Gravité |
|---|---|---|
| `ui/views/governance_view.py` (`_draft_minutes_dialog`) | Toutes les résolutions sont « Approuvée » avec le titre « Décision AG », car le dialogue n'a pas de vote par résolution. À décider : garder ce choix (le champ liste les résolutions adoptées) ou ajouter un statut par résolution. | Basse |

### Dépendances à vérifier
- `ask_file_path` (`ui/dialogs/messages.py`) doit accepter les paramètres `mode` et `default_name`.
- `OrderFormPdfExporter.export_order_forms` génère ses propres références structurées, différentes de celles enregistrées dans les commandes, alors que le rapprochement des paiements en dépend. Lui passer les références en paramètre.
- Alignement des lignes d'un CSV de destinataires : `pandas.read_csv` consomme toujours la première ligne comme en-tête, alors que `_read_recipients` de `campaign_dialogs.py` ne l'ignore que si elle ressemble à un en-tête.

---

## 🧱 Priorité 7 : DÉDOUBLONNAGE DES IMPORTS ET DES DÉFINITIONS (RÈGLE 8 DE `CONVENTIONS.md`)

Principe : « un objet, un chemin d'import ». Après chaque étape, lancer `QT_QPA_PLATFORM=offscreen uv run pytest`.

### Prochaines tâches identifiées
1. **Changement de thème à chaud** : `IconContrastFilter` (`ui/managers/icons.py`) réagit maintenant aussi à `QEvent.StyleChange`. **À valider visuellement** : changer de thème (clair, sombre, contraste) depuis les réglages et contrôler que les icônes des boutons déjà affichés restent lisibles. Supprimer cette tâche une fois le contrôle fait.

---

## 📘 Priorité 8 : DOCUMENTATION (README MULTILINGUE)

### 8.1 Réécrire `README.md` et le traduire en 4 langues
- **Symptôme** : `README.md` est très ancien : architecture dépassée (`core/storage/`, 9 vues), lancement des tests par `python main.py --test` (remplacé par `QT_QPA_PLATFORM=offscreen uv run pytest`), nombre de tests faux, police Noto Emoji citée, aucun crédit pour les polices et les icônes.
- **Piste de correction** : un README par langue (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) avec, en tête de chaque fichier, une ligne de liens pour passer d'une langue à l'autre. Reprendre l'architecture du chapitre 2 de `CONVENTIONS.md` et les modules actuels.
- **Crédits à ajouter** : polices Hack et Andika, icônes Lucide, avec un lien vers leur fichier de licence déjà présent dans le dépôt.
- **Avancement** : les 4 README sont rédigés (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) et `pyproject.toml` déclare `requires-python = ">=3.10"` (les README l'indiquent, avec Python 3.15 comme version de développement). La relecture NL et DE est jugée acceptée. Reste à faire : retirer ou compléter la mention des exécutables GitHub Actions une fois la compilation en place. Supprimer ensuite cette tâche.
