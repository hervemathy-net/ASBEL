# PLAN_NETTOYAGE.md — Plan de Correctifs, Risques de Blocage et Optimisations ASB€L

Ce document recense l'intégralité des anomalies, risques de blocage d'interface (UI thread), fuites mémoire et incohérences d'architecture identifiés dans la version v0.7.73, classés du plus critique au moins critique ainsi que les améliorations possibles.

## 0. RÈGLES DE MISE À JOUR (À CONSERVER EN PERMANENCE EN TÊTE DE FICHIER)

Ce fichier recense l'état d'avancement du projet. Mets-le à jour uniquement lorsqu'une tâche complète est terminée et validée (pour éviter le bruit dans Git) :

1. **Nettoyage :** Supprime immédiatement de cette liste toute tâche ou correction entièrement réalisée et fonctionnelle.
2. **Amélioration continue ciblée :** En parcourant le code, évalue s'il est pertinent de refactoriser, simplifier, supprimer du code mort ou optimiser l'existant pour mieux servir les objectifs définis dans `CONVENTIONS.md`.
3. **Prévention de la dérive (Anti-Scope Creep) :** N'ajoute de nouvelles tâches ou idées que si elles apportent une valeur directe et mesurable aux objectifs actuels des modules. Évite la sur-ingénierie, les optimisations prématurées ou les fonctionnalités secondaires non demandées.
4. **Format des ajouts :** Toute nouvelle entrée ajoutée ici doit être concise, actionnable et justifiée par un besoin réel constaté dans le code. Reformule éventuellement le contenu déjà présent.

## 🚨 Priorité 1 : BUGS CRITIQUES & BLOCAGES D'INTERFACE (UI THREAD)

### 1.1 Unité de remplissage des tableaux manquante dans `TableManager`
- **Fichiers concernés** : `ui/managers/table.py` (`populate_table`), `ui/views/journal_view.py`, `ui/views/dashboard_view.py`.
- **Symptôme** : Lors du chargement d'un exercice `.asbel`, les tableaux affichent le bon nombre de lignes mais aucune donnée n'apparaît à l'écran.
- **Analyse de la cause** : `TableManager.populate_table()` exécute `table.setRowCount(len(rows_data))` sans parcourir la liste pour faire `table.setItem(r, c, item)`.
- **Piste de correction** : Ajouter la double boucle d'attribution `table.setItem(r, c, item)` dans `TableManager.populate_table()`.

### 1.2 Échec de validation systématique des champs monétaires (`QDoubleSpinBox`)
- **Fichiers concernés** : `ui/managers/form.py` (`FormValidator`, `validate_amount_field`), `ui/dialogs/journal_dialogs.py`.
- **Symptôme** : Message "Montant numérique invalide" permanent dans le dialogue d'encodage/modification d'écriture, empêchant l'enregistrement.
- **Analyse de la cause** : `FormValidator` lit `widget.text()` qui renvoie `"12,50 €"`. La conversion `float("12,50 €".replace(",", "."))` échoue avec `ValueError`.
- **Piste de correction** : Prise en compte de `widget.value()` si le widget est un `QSpinBox` / `QDoubleSpinBox`, ou nettoyage des caractères non numériques via regex `re.sub(r"[^\d.-]", "", val)`.
- **Statut** : corrigé dans `FormValidator.add_field`, qui lit `widget.value()` avant `widget.text()`.

### 1.3 Risque de gel d'interface (UI Thread) lors des opérations lourdes
- **Fichiers concernés** : `core/managers/pdf_report.py` (`generate_journal_pdf`, `generate_annex_8_pdf`), `core/managers/container.py` (`pack_asbel`, `unpack_asbel`), `ui/dialogs/documents_dialogs.py` (calcul d'empreinte SHA-256).
- **Symptôme** : L'interface freeze durant 1 à 3 secondes lors de l'impression de gros rapports PDF ou du hachage de gros fichiers.
- **Piste de correction** : Isoler la compilation ReportLab et le hachage SHA-256 dans un `QThread` ou `QRunnable` avec signal de progression pour maintenir la réactivité GUI.

---

## 🎨 Priorité 2 : INCOHÉRENCES DE THÈME VISUEL & ERGONOMIE

### 2.1 Défaut de contraste sur la bannière supérieure (`#headerFrame`)
- **Fichiers concernés** : `ui/managers/theme.py`, `ui/views/main_window.py`.
- **Symptôme** : L'icône de logo verte (`icon.png`) s'efface sur le fond vert clair de la bannière.
- **Piste de correction** : Ajuster `palette['header_bg']` sur un vert forêt/ardoise très sombre (`#064e3b` ou `#0f172a`) pour faire ressortir l'icône et les textes blancs.

### 2.2 Réapparition du fond gris sur `QScrollArea` et `QDialog`
- **Fichiers concernés** : `ui/components/responsive_scroll.py`, `ui/dialogs/detail_dialogs.py`, `ui/managers/theme.py`.
- **Symptôme** : Fond gris système (`#f1f5f9`) visible derrière les cartes et les dialogues.
- **Piste de correction** : Appliquer explicitement `QScrollArea#responsiveScroll { background-color: transparent; }` et `QDialog { background-color: palette(dialog_bg); }` dans la feuille de style globale QSS.

---

## 🧹 Priorité 3 : NETTOYAGE ET FUITES MÉMOIRE POTENTIELLES

### 3.1 Rétention mémoire des fenêtres modales (`QDialog`)
- **Fichiers concernés** : `ui/dialogs/journal_dialogs.py`, `ui/dialogs/member_dialogs.py`, `ui/dialogs/detail_dialogs.py`.
- **Symptôme** : Accumulation de widgets orphelins en mémoire lors de l'ouverture successive de sous-dialogues.
- **Piste de correction** : Ajouter `dlg.setAttribute(Qt.WA_DeleteOnClose)` lors de la création de chaque dialogue dans `DialogManager`.

### 3.2 Nettoyage des caractères émojis résiduels
- **Fichiers concernés** : `ui/dialogs/detail_dialogs.py`, `ui/dialogs/messages.py`.
- **Symptôme** : Présence de caractères émojis Unicode masqués (ex. `ℹ️`, `️`) dans les boîtes de message.
- **Piste de correction** : Remplacer l'ensemble des chaînes par les fonctions d'icônes vectorielles Lucide HD `get_hd_action_icon()`.

---

## 🌐 Priorité 4 : DÉPLOIEMENT TRADUCTION MULTILINGUE (FR / NL / DE / EN)

### 4.1 Couverture incomplète du dictionnaire `TRANSLATIONS`
- **Fichiers concernés** : `core/managers/i18n.py`, `ui/dialogs/*.py`, `ui/views/*.py`.
- **Symptôme** : Plusieurs sous-dialogues et étiquettes de formulaires affichent encore du texte en français brut.
- **Piste de correction** : Étendre le dictionnaire `TRANSLATIONS` (passer de 60 à ~250 clés) et raccorder systématiquement les étiquettes via `I18nManager.tr()`.

### 4.2 Libellés anglais dans le sélecteur de fichiers (`QFileDialog`)
- **Fichiers concernés** : `main.py` (chargement du `QTranslator`), `ui/managers/dialog.py` (`configure_file_dialog`), `ui/dialogs/messages.py` (`ask_file_path`).
- **Symptôme** : le bouton « Valider » devient « Open » dès qu'une sélection change dans le dialogue « Ouvrir ». D'autres textes internes de Qt peuvent aussi rester en anglais.
- **Analyse de la cause** : le traducteur est installé à temps (`main.py`, avant `MainWindow`). Mais Qt réécrit le texte du bouton avec son propre libellé « &Open » à chaque changement de sélection, alors que `setLabelText(Accept, "Valider")` n'était appliqué qu'une fois, à l'ouverture.
- **Correction appliquée (à valider visuellement)** : `DialogManager._keep_accept_label` rétablit « Valider » après `currentChanged`, `directoryEntered` et `filterSelected`.
- **Cause réelle constatée** : `QTranslator.load('assets/i18n/qtbase_fr.qm')` renvoie `False` (fichier non chargeable). Le repli `app.libraryPaths()/translations` ne pointe pas vers les traductions de Qt. Aucun traducteur n'est donc installé et tous les textes internes de Qt (« Look in », « Detail View »...) restent en anglais.
- **Correction prévue** : à l'étape 6, charger `qtbase_<langue>.qm` depuis `QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)`. Remplacer ou supprimer le `.qm` embarqué s'il reste invalide.

---

## 🔧 Priorité 5 : PROBLÈMES FONCTIONNELS CONSTATÉS PENDANT LE RENOMMAGE

Les plus graves sont détaillés ci-dessous. Les autres points figurent en priorité 6.

### 5.1 Import d'extrait depuis le tableau de bord non enregistré
- **Fichiers concernés** : `ui/views/dashboard_view.py` (`_on_import`).
- **Symptôme** : Le message annonce « importée(s) dans le Livre-Journal » alors que rien n'est écrit dans `journal.json`.
- **Analyse de la cause** : Les opérations sont ajoutées à une liste locale, sans numéro d'ordre ni sauvegarde.
- **Piste de correction** : Passer par `JournalView` (numérotation et sauvegarde), ou extraire cette logique dans un manager du `core`.

### 5.2 Boutons du tableau de bord sans effet
- **Fichiers concernés** : `ui/views/dashboard_view.py` (`_on_counter`, `_on_campaigns`), `ui/views/main_window.py`.
- **Symptôme** : Les boutons « Comptoir » et « Campagnes » ne font rien.
- **Analyse de la cause** : Appel de `window().display_module(...)`, méthode absente de `MainWindow`, qui expose `switch_view(index)`.
- **Piste de correction** : Ajouter une méthode de navigation par nom dans `MainWindow`.

### 5.3 Fichiers OFX et QFX acceptés mais non analysés
- **Fichiers concernés** : `ui/views/journal_view.py`, `ui/views/dashboard_view.py`.
- **Symptôme** : Le journal affiche « traité avec succès » pour un fichier OFX sans importer la moindre écriture.
- **Piste de correction** : Implémenter l'analyse OFX dans `BankParserManager`, ou retirer ces extensions du sélecteur.

### 5.4 Export PDF de la recherche du journal illisible
- **Fichiers concernés** : `ui/dialogs/search_dialogs.py` (`export_pdf`).
- **Symptôme** : Le fichier `.pdf` produit contient du texte brut et ne s'ouvre pas dans un lecteur PDF.
- **Piste de correction** : Utiliser `PdfReportManager.generate_journal_pdf` avec les écritures filtrées.

### 5.5 Calculs monétaires en `float` et formatage des montants
- **Fichiers concernés** : `ui/views/journal_view.py`, `ui/views/dashboard_view.py`.
- **Symptôme** : Non-respect de la convention `Decimal`. Le formatage `.replace(",", "")` supprime le séparateur de milliers et les virgules du texte.
- **Piste de correction** : Un formateur commun en `Decimal`, sur le modèle de `counter_view._format_eur`.

### 5.6 « PDF » des membres en texte brut
- **Fichiers concernés** : `ui/views/members_dues_view.py` (`_print_dues_call_action`, `_register_pdf_action`).
- **Symptôme** : L'appel de cotisation et le registre des membres sont des fichiers `.pdf` contenant du texte brut, illisibles dans un lecteur PDF. L'année `2026` est écrite en dur dans leur nom.
- **Piste de correction** : Générer ces documents avec ReportLab dans `core/managers/pdf_report.py`, et déduire l'année de l'exercice actif.

### 5.7 Tableau des rapports fictif
- **Fichiers concernés** : `ui/views/reports_view.py` (`refresh_data`).
- **Symptôme** : Dès que `journal.json` existe, le tableau affiche trois rapports avec des montants fixes (3264,50 € et 5260,00 €), la date du jour et « 2026 », même si aucun PDF n'a été généré.
- **Piste de correction** : Lister les PDF présents dans `documents/` et calculer les montants à partir du journal (en `Decimal`).

---

## 🔍 Priorité 6 : AUTRES PROBLÈMES CONSTATÉS (À VÉRIFIER)

| Fichier | Problème | Gravité |
|---|---|---|
| clés de `meta.json` | Les vues lisaient des clés françaises alors que l'assistant d'exercice écrit des clés anglaises. Corrigé dans les vues journal et tableau de bord. Les autres lecteurs (managers, `main_window`, calendrier légal) sont à contrôler avec `git grep -nE "\"(annee\|solde_initial_banque\|solde_initial_caisse)\"" -- '*.py'`. | Haute |
| `ui/dialogs/detail_dialogs.py` | Le type de fiche `gouvernance` lit sans doute encore les anciennes clés de `governance.json` (`nature`, `organe`, `fichier`, `statut`) au lieu de `kind`, `body`, `file_name`, `status`. | Haute |
| `ui/dialogs/search_dialogs.py` (`edit_selection`) | La liste des résultats est une copie du journal de la vue. Si le dialogue d'écriture modifie le dictionnaire sur place, la vue sauvegarde sa propre liste, qui ne contient pas la modification. À vérifier avec `journal_dialogs.py`. | Haute |
| `ui/views/reports_view.py` | `PdfReportManager` reçoit les métadonnées de `get_organization_metadata()` (clés `name`, `cbe_number`, `iban`, `year`). À vérifier que `pdf_report.py` lit bien ces clés. Le nom des fichiers contient aussi `2026` en dur. | Haute |
| `ui/views/governance_view.py` (`_draft_minutes_dialog`) | « Organe / Participants » est saisi mais jamais transmis au PDF. Toutes les résolutions sont « Approuvée » avec le titre « Décision AG ». La date est un texte libre non validé. Une saisie non numérique des effectifs est remplacée en silence par 1 et 0. | Moyenne |
| `ui/views/governance_view.py` (`_delete_selected_action`) | La suppression d'un acte ne supprime pas le PDF archivé et ne vérifie pas que l'exercice est gelé. | Moyenne |
| `ui/views/documents_archive_view.py` | Quand le filtre de catégorie ne donne aucun résultat, `filtered_files` est vide et la vue retombe sur `files` pour la sélection : un clic sur la ligne de message cible le premier document. | Moyenne |
| `ui/views/journal_view.py`, `ui/views/dashboard_view.py` | Couleurs en dur (`#059669`, `#dc2626`) au lieu de `ThemeManager.get_color_hex`, et couleurs fixes des `StatCard` du tableau de bord (voir priorité 2). | Moyenne |
| `ui/views/journal_view.py` | `filtered_data` vide signifie « pas de filtre » : un filtre sans résultat est confondu avec l'absence de filtre dans les actions sur la sélection. | Basse |
| `ui/views/dashboard_view.py` | La séparation banque / caisse repose sur la présence de « Espèces » ou « Cash » dans le champ `mode` : fragile. | Basse |
| `ui/views/*.py` | Les attributs `lbl_t` et `mat_tbl` (noms obscurs) sont lus par les dialogues. À renommer dans une passe dédiée, avec les dialogues. | Basse |
| `ui/views/main_window.py` | Les attributs de widgets (`btn_new_ex`, `btn_open_ex`, `btn_save_ex`, `btn_asbel_meta`, `btn_echeances`, `btn_help_sc`, `lbl_ex_info`) et `active_asbel_file` gardent leur nom : `ResponsiveManager`, les tests ou d'autres vues les lisent peut-être. À renommer après `git grep`. | Basse |
| `ui/views/campaigns_view.py` | La clé `classe` des commandes n'a pas d'équivalent anglais décidé. À aligner avec `campaign_dialogs.py` (`git grep -n "classe"`). | Basse |
| `ui/views/campaigns_view.py` (`refresh_data`) | Repli sur `campaign_sales.json` quand `campaigns.json` est absent, mais la sauvegarde écrit toujours dans `campaigns.json` : à clarifier (un seul fichier). | Basse |
| `ui/views/settings_view.py` | Les libellés des listes (thèmes, langues, tailles de police) sont en français brut et la taille « 10 pt » n'est pas liée à `get_qss_font_px`. À traiter avec la priorité 4. | Basse |
| `ui/managers/responsive.py` | L'import local de `ResponsiveGrid` dans `handle_window_resize` est conservé pour éviter un import circulaire possible avec `ui.managers`. À vérifier. | Basse |
| `ui/views/documents_archive_view.py` (`_sha256_action`) | Le hachage lit chaque fichier entier en mémoire dans le thread de l'interface (voir 1.3). Seuls les 8 premiers fichiers sont traités, sans le dire à l'utilisateur. | Basse |

### Dépendances à vérifier
- `ask_file_path` (`ui/dialogs/messages.py`) doit accepter les paramètres `mode` et `default_name`.
- `OrderFormPdfExporter.export_order_forms` génère ses propres références structurées, différentes de celles enregistrées dans les commandes, alors que le rapprochement des paiements en dépend. Lui passer les références en paramètre.
- Alignement des lignes d'un CSV de destinataires : `pandas.read_csv` consomme toujours la première ligne comme en-tête, alors que `_read_recipients` de `campaign_dialogs.py` ne l'ignore que si elle ressemble à un en-tête.

---

## 🧱 Priorité 7 : DÉDOUBLONNAGE DES IMPORTS ET DES DÉFINITIONS (RÈGLE 8 DE `CONVENTIONS.md`)

Principe : « un objet, un chemin d'import ». Après chaque étape, lancer `QT_QPA_PLATFORM=offscreen uv run pytest`.

### Étape 2 : `get_hd_action_icon` et `get_base_dir` en double (TERMINÉE)
- Les deux fonctions n'ont qu'une seule définition : `ui/managers/icons.py` pour `get_hd_action_icon`, `ui/utils/assets.py` pour `get_base_dir`.
- Il restait une réexportation des icônes dans `ui/managers/__init__.py` (`IconKey`, `IconManager`, `get_icon`, `get_hd_action_icon`, `get_lucide_icon`). Elle est supprimée, et `ui/dialogs/messages.py` importe désormais `get_icon` depuis `ui.managers.icons`.
- Commit : `2861549`. Suite de tests : 134 réussis.

### Étape 3 : `create_button` en double dans `ui/managers/factory.py`
- **Fichier à ajouter au chat** : `ui/managers/factory.py`.
- `create_button` existe à la fois comme méthode statique de `UIFactory` et comme fonction de module.
- **Piste de correction** : conserver uniquement la forme la plus utilisée et supprimer l'autre. Pour la mesurer : `git grep -nE "UIFactory\.create_button|create_button\(" -- '*.py'`.
- Vérifier ensuite les appelants de la forme supprimée, y compris `ui/managers/__init__.py`, qui réexporte `UIFactory` et `create_button`.

### Étape 4 : suppression de la façade `ui.managers`
- **Premier fichier à ajouter au chat** : `ui/managers/__init__.py`. Il donne la correspondance entre chaque nom exporté et son module (`dialog`, `export`, `factory`, `filter`, `form`, `help`, `notification`, `print`, `responsive`, `shortcut`, `sidebar`, `table`, `theme`, et `I18nManager` de `core.managers.i18n`).
- Une trentaine de fichiers importent depuis `ui.managers` : vues, dialogues, composants et tests (par exemple `test_table_manager.py`, `test_print_manager.py`, `test_sidebar.py`, `test_help_manager.py`, `test_dialog_manager.py`, `test_theme.py`, `test_form_manager.py`). À traiter par lots de 3 à 5 fichiers, avec les tests lancés après chaque lot.
- **Point d'attention** : `ui/utils/assets.py` importe des managers dans une fonction (`get_asbel_file_icon_provider`), probablement pour éviter un import circulaire. Vérifier le sens des dépendances avant toute modification. Le fichier actuel importe déjà `ui.managers.icons` et `ui.managers.theme` directement : contrôler si un import de `ui.managers` subsiste.
- Une fois tous les importeurs migrés, vider `ui/managers/__init__.py` (conserver au plus la docstring du paquet) et mettre à jour `ARCHITECTURE.md` et `CONVENTIONS.md` si nécessaire.
- Rechercher les importeurs restants : `git grep -nE "from ui\.managers import|import ui\.managers$" -- '*.py'`.

### Étape 5 : rôle des boutons créés à la main
- Une centaine de boutons de `ui/dialogs/*.py` et `ui/views/*.py` reçoivent leur rôle par `setObjectName("primaryBtn")` (ou `secondaryBtn`, `dangerBtn`, `cancelBtn`) après leur création. Le filtre `IconContrastFilter` rattrape leurs icônes, mais ce mécanisme est fragile.
- **Piste de correction** : les créer avec `create_button(role=...)`, et utiliser `set_button_role` quand le rôle change après coup. `btn_freeze` de `ui/views/main_window.py` est déjà migré. À traiter par lots de 3 à 5 fichiers.
- **À vérifier** : un changement de thème à chaud ne recolore pas les icônes des boutons déjà affichés (le filtre ne réagit qu'à `Show` et `IconTextChange`). Contrôler dans `ui/views/settings_view.py`.
- Repérer les restes : `git grep -nE "setObjectName\(\"(primary|danger|secondary|cancel)Btn\"\)" -- '*.py'`.

### Étape 6 : chargement du `QTranslator` hors du `core`
- `core/managers/i18n.py` importe `QApplication`, `QLocale` et `QTranslator` depuis `ui.qt_compat` pour `apply_qt_translator` (appelé par `MainWindow.apply_language_update`). C'est contraire à la règle 8 de `CONVENTIONS.md` : `core/` ne dépend ni de `ui/` ni de Qt.
- **Piste de correction** : déplacer le chargement des `.qm` dans un module de `ui/managers/` (par exemple `translator.py`). `I18nManager` ne garde que la langue courante et `tr()`. Au passage, remplacer la recherche de repli dans `app.libraryPaths()/translations` par `QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)`.
- **Appelants à migrer** : `main.py`, `MainWindow.apply_language_update` et `SettingsView` (`ui/views/settings_view.py`, ligne 132, probablement en double avec `apply_language_update`). Aucun test n'appelle `apply_qt_translator`. Les repérer avec `git grep -n "apply_qt_translator" -- '*.py'`.
- **Fichiers à ajouter au chat** : `core/managers/i18n.py`, `main.py`, `ui/views/main_window.py`, `ui/views/settings_view.py`, et `ui/qt_compat.py` si `QLibraryInfo` n'y figure pas.

### Prochaines tâches identifiées (à reprendre après les étapes 3 et 4)
1. **Montants du tableau de bord (voir 5.5)** : remplacer les calculs en `float` et le formatage `.replace(",", "")` de `ui/views/dashboard_view.py` par `to_money` et un formateur commun en `Decimal`. Pour réutiliser `format_euro` au lieu de dupliquer `_format_eur` de `ui/views/counter_view.py`, ajouter `core/utils/formatters.py` au chat et vérifier que `format_euro` accepte des `Decimal`.
2. **Gouvernance (voir priorité 6)** : transmettre « Organe / Participants » au PDF et bloquer la suppression d'un acte sur un exercice gelé. Fichiers à ajouter au chat : `core/managers/governance.py` et `core/models/governance.py`.
3. **Navigation du tableau de bord (voir 5.2)** : ajouter dans `MainWindow` une méthode de navigation par nom (`display_module`), qui s'appuie sur `switch_view(index)`. Fichier à ajouter au chat : `ui/views/main_window.py`.
