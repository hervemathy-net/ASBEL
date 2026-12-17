# CONVENTIONS.md — Directives d'Architecture, Style et Règles Métier ASB€L

## 1. Vision & Principes Fondateurs
- **Nom du logiciel** : ASB€L (Comptabilité et Gestion simplifiée pour Nano-ASBL Belges).
- **Auteur & Concepteur** : Hervé Mathy.
- **Licence** : GNU General Public License v3.0 (GPLv3).
- **Philosophie** : Application 100 % locale, hors-ligne, garantissant la confidentialité absolue des données associatives sans aucun serveur externe.

---

## 2. Architecture des Couches
L'application respecte une séparation stricte des responsabilités :

```
/workspace/
├── core/                  # Moteur Métier pur Python (AUCUNE dépendance GUI Qt)
│   ├── calculators/       # Calculs réglementaires (TVA, IPM, Amortissements)
│   ├── managers/          # Managers Métier (Session, Conteneur, PCMN, PDF, Nomade...)
│   ├── models/            # Modèles de données typés (Decimal, Dataclasses)
│   ├── regulatory/        # Nomenclature PCMN légale JSON (AR/CSA)
│   └── utils/             # Validateurs, noms des fichiers de données, montants (money), lecture et écriture JSON (session_files)
├── ui/                    # Interface Graphique (PySide6 / PyQt6)
│   ├── components/        # Tableaux Material, Grilles réactives, Carte KPI
│   ├── dialogs/           # Sub-dialogues d'encodage et fenêtres modales
│   ├── managers/          # Managers Graphiques (Thème, Icones, Formulaires...)
│   ├── styles/            # Moteur de thèmes QSS (Clair, Sombre, Haute Lisibilité)
│   └── views/             # 10 Vues principales (Livre-Journal, Membres, AG...)
└── assets/                # Ressources embarquées (Polices TTF, Icônes Lucide SVG, i18n .qm)
```

---

## 3. Conventions de Code Python
1. **Types Monétaires** : Tout calcul financier, solde, recette ou dépense DOIT utiliser le type `decimal.Decimal` quantizé à 2 décimales (`ROUND_HALF_UP`). Aucun calcul flottant direct. Pour convertir une valeur (nombre, texte ou `None`) en montant, utiliser `to_money` (`core/utils/money.py`) : ne jamais réécrire de copie locale. Pour une conversion exacte sans arrondi (taux, plafonds), utiliser `to_decimal`, et `quantize_money` pour arrondir un `Decimal` : tous deux sont dans le même module.
2. **Propriétés & Setters** : Chaque `@property` sur un modèle de données DOIT être accompagnée de son setter `@<property_name>.setter` sécurisé contre les erreurs de conversion.
3. **Interdiction du caractère `&`** : Ne JAMAIS utiliser le caractère `&` dans les libellés de l'interface GUI (remplacé par "et" en FR, "en" en NL, "und" en DE, "and" en EN) pour éviter les bogues de mnémoniques Qt.
4. **Absence d'Émojis Texte** : Aucun émoji texte brut (ex. `➕`, `💾`, `✏️`) ne doit figurer dans les boutons ou dialogues. Utiliser exclusivement la bibliothèque vectorielle Lucide SVG HD via `get_hd_action_icon()`.
5. **Gestion de la Compatibilité Qt** : Les imports Qt doivent passer par `ui/qt_compat.py` avec repli gracieux si PySide6/PyQt6 est absent.
6. **Lecture et écriture JSON** : les fichiers de la session passent par `read_session_json` et `write_session_json`, et un fichier situé à un chemin quelconque par `read_json_file(path, default)` (tous dans `core/utils/session_files.py`). Les noms de fichiers viennent de `core/utils/filenames.py`. Aucune fonction `_read_json` locale.
7. **Tableaux avec widgets de cellule** : un tableau dont les cellules contiennent des widgets (`setCellWidget` : boutons, champs de saisie) ne fixe jamais de hauteur de ligne en dur. Il appelle `resizeRowsToContents()` après avoir rempli les cellules, pour que la hauteur suive le thème et l'échelle des polices, avec `verticalHeader().setMinimumSectionSize()` comme plancher.

---

## 4. Règle d'Internationalisation (I18n)
- Toutes les chaînes de l'interface doivent faire appel au gestionnaire `I18nManager.tr("cle")`.
- L'acronyme officiel de l'association doit s'adapter automatiquement à la langue :
  - **FR** : ASBL (*Association sans but lucratif*)
  - **NL** : VZW (*Vereniging zonder winstoogmerk*)
  - **DE** : WBO (*Vereinigung ohne Gewinnzweck*)
  - **EN** : NPO (*Non-profit Organization*)
- Aucun texte affiché à l'utilisateur n'est écrit en dur dans `ui/` : titres, libellés, infobulles, messages, filtres de fichiers et textes d'action passent par `I18nManager.tr()`. Il n'y a pas de repli français (`tr("cle") or "texte"`).
- Chaque clé est déclarée dans `TRANSLATIONS` (`core/managers/i18n.py`) avec ses 4 langues (`fr`, `nl`, `de`, `en`) et les mêmes marqueurs de remplacement (`{year}`, `{error}`...) dans chacune. `tests/unit/test_i18n.py` le contrôle.
- **Longueur des boutons** : un libellé de bouton fait 20 caractères au maximum dans chacune des 4 langues (NL et DE sont les plus longues), pour ne pas gêner l'affichage responsive. Le détail va dans l'infobulle (`tooltip` de `create_button`). Les titres, messages et en-têtes de tableau ne sont pas concernés. Le contrôle de `tests/unit/test_factory.py` ne voit que les clés passées directement à `create_button`, pas celles passées par variable.
- **Textes par défaut** : une valeur par défaut qui est du texte (nom de l'association, participant, article, catégorie, description de l'exercice, nom de fichier proposé, titre d'une résolution) est écrite dans la langue active au moment de la création, avec `I18nManager.tr()`, puis stockée telle quelle. Les classes de `core/models` ne portent pas de texte par défaut. Le contenu de tous les PDF (journal, annexes, budget, procès-verbal, bons de commande) et des pièces générées (bilan de clôture, feuille de caisse) suit aussi la langue active, de même que les messages de `GovernanceManager`. Le préfixe `PJ_` des noms de pièces justificatives reste identique dans les 4 langues.
- **Codes stockés** : une valeur stockée qui décrit un état (statut d'une commande, d'une campagne, d'un ticket...) est un code indépendant de la langue, traduit uniquement à l'affichage.
- **Mots-clés de détection** : `check_publication_requirements` cherche des mots-clés dans les 4 langues dans le texte saisi des résolutions. Ajouter une langue implique d'ajouter ses mots-clés.
- **Journal** : les messages de journalisation sont écrits en anglais et ne sont pas traduits.
- **Libellés du PCMN** : `core/regulatory/pcmn_asbel.json` ne porte pas de libellé. Chaque compte a une clé `pcmn_<code>` dans `TRANSLATIONS` (4 langues), lue par `PCMNManager.get_account_name()`.
- **Exceptions** : les textes saisis par l'utilisateur (catégories de documents, motifs, échéances personnalisées) sont stockés tels que saisis.

---

## 5. Règles de Nommage
1. **Identifiants** : anglais, en `snake_case`. Les classes sont en `PascalCase` et les constantes en `UPPER_CASE`.
2. **Longueur** : 1 à 3 mots, 25 caractères au maximum pour une fonction ou une méthode.
3. **Pas de redondance avec le contexte** : `_vat_dialog` plutôt que `_vat_calculator_dialog`.
4. **Forme** : une fonction se nomme verbe + complément (`load_members`). Un booléen commence par `is_` ou `has_`.
5. **Pas d'abréviation obscure** ni de jargon interne, et pas de nom d'une lettre. Seuls les sigles standard sont conservés (VAT, IBAN, PCMN, UBO, CBE, VCS). Les notations d'un algorithme normalisé (QR Code) sont tolérées.
6. **Un seul mot anglais par concept** dans tout le code, selon le glossaire du chapitre 7.
7. **Un seul nom par fonction et une seule clé par information** : pas de second nom en alias, pas de clé de dictionnaire dupliquée.
8. **Fichiers et dossiers** :
   - Modules en `snake_case`, nommés d'après leur contenu.
   - Managers et modèles : `<domaine>.py`. Dialogues : `<domaine>_dialogs.py`. Vues : `<domaine>_view.py`. Tests : `test_<module testé>.py`.
   - Pas de nom vague (`helpers`, `final`, `new`) et pas de dossier ambigu.
   - Un renommage de fichier se fait avec `git mv`, puis tous les imports sont mis à jour.
9. **Docstrings et commentaires** en anglais : une ligne de résumé, puis `Args` et `Returns` quand c'est utile.

---

## 6. Données Persistées
- Clés JSON et noms de fichiers de données en anglais, centralisés dans `core/utils/filenames.py`. Aucun nom de fichier de données n'est écrit en dur ailleurs.
- Aucun alias de compatibilité et aucune lecture de repli : les anciens conteneurs `.asbel` ne sont plus pris en charge.
- Les clés des dictionnaires suivent les attributs des modèles de `core/models` (`name`, `amount`, `status`, `structured_reference`...).
- Dans `deadlines.json`, `due_date` s'écrit `MM-JJ` et `status` vaut `todo`, `todo_priority` ou `done` (constantes de `core/models/deadline.py`). `title` et `recipient` valent un code des échéances standard (clés `ld_title_*` et `ld_recipient_*` de `TRANSLATIONS`), sinon le texte saisi.
- Dans `import_presets.json`, la clé d'un modèle est un code (`beobank`, `belfius`, `bnp_paribas_fortis`, `kbc_cbc`, `ing_belgium`, `argenta`, `custom`) et `date_format` vaut `dmy_slash`, `ymd_dash` ou `dmy_dash` (constantes de `core/managers/bank_parser.py`). Le libellé affiché vient de la clé `ip_preset_<code>` de `TRANSLATIONS`.

| Constante | Fichier du conteneur |
|---|---|
| `META_FILE` | `meta.json` |
| `JOURNAL_FILE` | `journal.json` |
| `MEMBERS_FILE` | `members.json` |
| `DEADLINES_FILE` | `deadlines.json` |
| `CAMPAIGNS_FILE` | `campaigns.json` |
| `COUNTER_TICKETS_FILE` | `counter_tickets.json` (liste des tickets) |
| `COUNTER_SESSION_FILE` | `counter_session.json` (configuration et état de la session) |
| `GOVERNANCE_FILE` | `governance.json` |
| `CONVOCATIONS_FILE` | `convocations.json` (convocations envoyées aux membres) |
| `VOTING_RULES_FILE` | `voting_rules.json` (majorité et quorum par type de point) |
| `IMPORT_PRESETS_FILE` | `import_presets.json` |
| `REASONS_CATEGORIES_FILE` | `reasons.json` |
| `DOCUMENTS_META_FILE` | `documents_meta.json` |
| `DOCUMENTS_DIR` | `documents/` |
| `SESSION_LOG_FILE` | `asbel_session.log` |
| `BUDGET_FILE` | `budget.json` |
| `FIXED_ASSETS_FILE` | `fixed_assets.json` (registre des immobilisations) |

- Dans `convocations.json` et `governance.json`, `kind` vaut `ago`, `age`, `ca` ou `bureau`, et le type d'un point vaut un code `POINT_*` de `core/models/governance.py` (libellé : clé `gov_point_<code>`). Dans `voting_rules.json`, la clé d'une règle est ce code de point et `majority` vaut `unanimity`, `simple`, `two_thirds` ou `four_fifths`.

Fichier nomade : `NOMAD_EXTENSION` (`.pasbel`) désigne un conteneur partiel (campagnes et comptoir) transporté sur un autre appareil, créé et fusionné par `NomadManager` (`core/managers/nomad.py`). Il n'y a plus de fichiers `campaign_export.json` ni `counter_export.json`. Le `meta.json` d'un `.pasbel` porte en plus `partial`, `vcs_counter`, `vcs_limit` et `ticket_prefix`, et celui de l'exercice principal porte `nomad_count` (nombre de fichiers nomades créés). Le détail du contenu est dans `ARCHITECTURE.md`.

Fichiers hors conteneur : `config.json` (préférences de l'utilisateur, `ConfigManager`) et `core/regulatory/pcmn_asbel.json` (ressource embarquée, qui ne contient que `account_class` par compte).

---

## 7. Glossaire (un concept, un mot)

| Français | Anglais |
|---|---|
| exercice comptable | `fiscal_year` |
| écriture comptable | `journal_entry` |
| livre-journal | `journal` |
| recette / dépense | `income` / `expense` |
| tiers | `counterparty` |
| motif | `reason` |
| catégorie | `category` |
| pièce justificative | `supporting_doc` |
| solde | `balance` |
| banque / caisse | `bank` / `cash` |
| report à nouveau | `carryover` |
| geler / gelé | `freeze` / `frozen` |
| membre | `member` |
| cotisation | `dues` |
| échéance légale | `deadline` |
| comptoir | `counter` |
| campagne | `campaign` |
| bon de commande | `order_form` |
| gouvernance | `governance` |
| assemblée générale | `general_assembly` |
| résolution | `resolution` |
| immobilisation | `fixed_asset` |
| amortissement | `depreciation` |
| modèle d'importation bancaire | `import_preset` |
| communication structurée (VCS) | `structured_reference` |
| conteneur `.asbel` | `container` |
| fichier nomade `.pasbel` | `nomad` |
| tableau | `table` |
| vue / dialogue | `view` / `dialog` |
| année de l'exercice | `year` |
| numéro d'entreprise (BCE) | `cbe_number` |
| bénéficiaire / nom de l'association | `beneficiary_name` / `org_name` |

Le mot « model » désigne uniquement les classes de données de `core/models`. Un modèle d'importation bancaire est un `preset`.

---

## 8. Règles de Couche et d'Import
- `core/` ne dépend jamais de `ui/` ni de Qt. Une fonction du `core` qui appelle l'interface est une erreur d'architecture.
- **Un objet, un chemin d'import** : pas de façade ni de réexportation qui double un autre chemin. Chaque objet s'importe depuis le module qui le définit.
- Les managers du `core` se trouvent dans `core/managers/`, les calculateurs réglementaires dans `core/calculators/` (chaque calculateur est importé directement), les managers graphiques dans `ui/managers/`.
- Les utilitaires partagés entre couches (`filenames`, `money`, `session_files`, `organization`, `structured_reference`, `validators`, `formatters`) se trouvent dans `core/utils/`. Un utilitaire qui utilise Qt va dans `ui/utils/`.
- Côté interface, `get_base_dir` se trouve uniquement dans `ui/utils/assets.py`, et les icônes (`get_icon`, `get_hd_action_icon`, `get_lucide_icon`) uniquement dans `ui/managers/icons.py`. Aucune de ces fonctions n'est définie dans les deux modules.

## 9. Gestion du workflow et de la feuille de route (PLAN_NETTOYAGE.md)

* **Synchronisation de la feuille de route :** Lorsque le fichier de suivi des tâches est chargé dans le contexte, maintiens-le à jour selon les règles inscrites en son Point 0.
* **Limitation du bruit Git :** Ne modifie pas le fichier de tâches à chaque micro-étape. Attends qu'une fonctionnalité ou un correctif soit complet et fonctionnel avant de le mettre à jour, afin de garder un historique Git propre.
* **Gestion du contexte Aider :** À la fin de chaque réponse marquant la fin d'une étape, suggère-moi explicitement les commandes exactes à copier-coller si nécessaire :
  - `/drop <fichiers>` pour retirer les fichiers devenus inutiles.
  - `/add <fichiers>` pour charger les fichiers de la prochaine étape.
  - `/clear` lorsqu'il est préférable de réinitialiser l'historique de conversation.
