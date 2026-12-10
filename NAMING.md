# NAMING.md — Règles de nommage et glossaire ASB€L

Ce document fixe les règles du renommage en anglais de la base de code. Il sert de référence commune à chaque lot de modifications. Il sera fusionné dans `CONVENTIONS.md` à la fin du chantier.

---

## 1. Identifiants (fonctions, variables, attributs, classes)

- Anglais, en `snake_case`. Les classes sont en `PascalCase` et les constantes en `UPPER_CASE`.
- 1 à 3 mots, 25 caractères au maximum pour une fonction ou une méthode.
- Aucun mot redondant avec son contexte : `_vat_dialog` plutôt que `_vat_calculator_dialog`.
- Une fonction se nomme verbe + complément (`load_members`). Un booléen commence par `is_` ou `has_`.
- Pas d'abréviation obscure ni de jargon interne. Seuls les sigles standard sont conservés (VAT, IBAN, PCMN, UBO, CBE, VCS).
- **Un seul mot anglais par concept dans tout le code**, selon le glossaire du chapitre 4.

## 2. Fichiers et dossiers

- Modules en `snake_case`, nommés d'après leur contenu.
- Managers et modèles : `<domaine>.py`. Dialogues : `<domaine>_dialogs.py`. Vues : `<domaine>_view.py`. Tests : `test_<module testé>.py`.
- Pas de nom vague (`helpers`, `final`, `new`) et pas de dossier ambigu.
- Pas de façade qui double un autre chemin d'import : un objet, un chemin.
- Un renommage de fichier se fait avec `git mv`, puis tous les imports sont mis à jour.

## 3. Données persistées

- Clés JSON et noms de fichiers de données en anglais, centralisés dans `core/utils/filenames.py`. Aucun nom de fichier de données n'est écrit en dur ailleurs.
- Aucun alias de compatibilité et aucune lecture de repli : les anciens conteneurs `.asbel` ne sont plus pris en charge.

## 4. Glossaire (un concept, un mot)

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
| tableau | `table` |
| vue / dialogue | `view` / `dialog` |
| année de l'exercice | `year` |
| numéro d'entreprise (BCE) | `cbe_number` |

Le mot « model » désigne uniquement les classes de données de `core/models`. Un modèle d'importation bancaire est un `preset`.

## 5. Renommages décidés

| Ancien nom | Nouveau nom |
|---|---|
| `appliquer_icone` | `apply_window_icon` |
| `appliquer_echelle_police` | `apply_font_scale` |
| `reappliquer_police_application` | `reapply_app_font` |
| `charger_polices_custom` | `load_custom_fonts` |
| `installer_fichier_desktop_linux` | `install_desktop_entry` |
| `diagnostiquer_police_widget` | `diagnose_widget_font` |
| `supprimer_accents_qr` | `strip_accents_qr` |
| `annee_active` | `active_year` |
| `exercice_gele` | `fiscal_year_frozen` |
| `ouvrir_exercice` | `open_fiscal_year` |
| `enregistrer_exercice` | `save_fiscal_year` |
| `update_exercise_display` | `update_fiscal_year_display` |
| `check_exercise_or_prompt` | `require_fiscal_year` |
| `afficher_message_asbel` | `show_message` |
| `generer_prochaine_vcs_asbel` / `generate_next_vcs` | `next_structured_reference` |
| `get_asbl_metadata` | `get_organization_metadata` |
| `_read_meta` | `load_metadata` |
| `filtrer_doublons_importation` | `filter_import_duplicates` |
| `validate_bce_number` | `validate_cbe_number` |
| `EcritureComptable` | `JournalEntry` |
| `MembreASBL` | `Member` |
| `EcheanceLegale` | `LegalDeadline` |
| `SessionComptoir` / `TicketVente` | `CounterSession` / `SaleTicket` |
| `AssembleeGenerale` / `ResolutionAG` | `GeneralAssembly` / `AssemblyResolution` |
| `ExerciseManager` | `FiscalYearManager` |
| `BonCommandePdfExporter` | `OrderFormPdfExporter` |
| `_load_fiscal_year_figures` | `_load_figures` |
| `_vat_calculator_dialog` | `_vat_dialog` |
| `_heritage_tax_calculator_dialog` | `_heritage_tax_dialog` |
| `_depreciation_calculator_dialog` | `_depreciation_dialog` |

Les fonctions préfixées `me_` de `order_form.py` seront renommées à la lecture du fichier.

## 6. Textes

- Docstrings et commentaires en anglais : une ligne de résumé, puis `Args` et `Returns` quand c'est utile.
- Les textes affichés à l'utilisateur restent en français jusqu'au chantier de l'internationalisation, qui les fera passer par `I18nManager.tr()`.

## 7. Processus de travail

- Un fichier n'est modifié que si son contenu complet est dans le chat.
- **Une seule passe par fichier** : imports, identifiants, docstrings et commentaires sont traités ensemble.
- Les lots comptent de 3 à 5 fichiers complets. Ordre : `core`, puis `ui`, puis `tests`.
- Pour un fichier à déplacer : `git mv` d'abord, puis `/add` du nouveau chemin, puis correction du contenu.
- Après chaque lot : `git log --oneline -3` pour confirmer le commit, et `python -m compileall -q core ui tests` pour détecter les erreurs de syntaxe.
- Ne jamais faire de `/drop` d'un fichier avant d'avoir confirmé son commit avec `git log`.
- Les façades et doublons ne sont supprimés qu'à la fin, quand `grep` ne trouve plus aucun importeur.
- Pytest est lancé à la fin du chantier, quand tous les renommages sont terminés. L'exécution automatique des tests par aider (`auto-test`) est désactivée pendant le chantier.
- À la fin : suppression des alias temporaires de `ui/utils/assets.py` et de `core/utils/helpers.py`, regroupement des doublons (`_to_money`, `_read_json`), mise à jour de `PLAN_NETTOYAGE.md`, `CONVENTIONS.md` et `ARCHITECTURE.md`.

## 8. Règles de couche et carte des modules

**Règle de couche** : `core/` ne dépend jamais de `ui/` ni de Qt. Une fonction du `core` qui appelle l'interface est une erreur d'architecture.

**Un objet, un chemin d'import.** Chaque ancien chemin est remplacé par le nouveau dans tous les fichiers, puis supprimé.

| Ancien chemin | Nouveau chemin |
|---|---|
| `core.storage.session` | `core.managers.session` |
| `core.storage.config` | `core.managers.config` |
| `core.storage.container` | `core.managers.container` |
| `core.managers.regulatory` | `core.calculators.regulatory` (le code y est déplacé) |
| `core.modules.business` | supprimé (façade) |
| `core.modules.order_form` | `core.managers.order_form` |
| `ui.components.dialog_manager` | `ui.managers.dialog` |
| `ui.components.sidebar` | `ui.managers.sidebar` |
| `ui.components.table_manager` | `ui.managers.table` |
| `ui.utils.factory` | `ui.managers.factory` |
| `ui.utils.icons` | `ui.managers.icons` |
| `ui.styles.theme` | `ui.managers.theme` |
| `ui/views/satellites_view.py` | `ui/views/regulatory_tools_view.py` |
| `ui/dialogs/import_model_dialog.py` | `ui/dialogs/import_preset_dialogs.py` |
| `ui/dialogs/search_dialog.py` | `ui/dialogs/search_dialogs.py` |

**Éclatement de `core/utils/helpers.py`** (fichier provisoire, supprimé à la fin)

| Fonction réelle | Nouveau module |
|---|---|
| `get_organization_metadata`, `load_metadata` | `core/utils/organization.py` |
| `generate_next_vcs` → `next_structured_reference` | `core/utils/structured_reference.py` |
| `open_with_system` | `ui/utils/system.py` (elle utilise Qt, donc elle ne peut pas rester dans `core`) |

Toutes les autres fonctions de `helpers.py` sont des façades vers `ui`. Elles sont supprimées, et chaque appelant importe depuis le module d'origine :

| Façade | Module d'origine (à confirmer à la lecture de chaque fichier) |
|---|---|
| `show_message`, `handle_import_duplicates` | `ui.dialogs.messages` |
| `require_fiscal_year`, `new_fiscal_year_wizard` | `ui.dialogs.fiscal_year_wizard` |
| `edit_organization_details`, `show_deadlines_calendar` | `ui.dialogs.legal_dialogs` |
| `show_supporting_document`, `show_entry_details` | `ui.dialogs.detail_dialogs` |
| `get_qicon`, `load_custom_fonts`, `install_desktop_entry` | `ui.utils.assets` |
| `get_hd_action_icon`, `get_lucide_icon`, `get_icon` | `ui.managers.icons` |
