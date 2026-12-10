# NAMING.md — Règles de nommage et glossaire ASB€L

Ce document fixe les règles du renommage en anglais de la base de code. Il sert de référence commune à chaque lot de modifications. Il sera fusionné dans `CONVENTIONS.md` à la fin du chantier.

---

## 1. Identifiants (fonctions, variables, attributs, classes)

- Anglais, en `snake_case`. Les classes sont en `PascalCase` et les constantes en `UPPER_CASE`.
- 1 à 3 mots, 25 caractères au maximum pour une fonction ou une méthode.
- Aucun mot redondant avec son contexte : `_vat_dialog` plutôt que `_vat_calculator_dialog`.
- Une fonction se nomme verbe + complément (`load_members`). Un booléen commence par `is_` ou `has_`.
- Pas d'abréviation obscure ni de jargon interne, et pas de nom d'une lettre (`_d`, `_q`). Seuls les sigles standard sont conservés (VAT, IBAN, PCMN, UBO, CBE, VCS). Les notations d'un algorithme normalisé (QR Code) sont tolérées.
- **Un seul mot anglais par concept dans tout le code**, selon le glossaire du chapitre 4.
- **Un seul nom par fonction et une seule clé par information** : pas de second nom en alias, pas de clé de dictionnaire dupliquée.

## 2. Fichiers et dossiers

- Modules en `snake_case`, nommés d'après leur contenu.
- Managers et modèles : `<domaine>.py`. Dialogues : `<domaine>_dialogs.py`. Vues : `<domaine>_view.py`. Tests : `test_<module testé>.py`.
- Pas de nom vague (`helpers`, `final`, `new`) et pas de dossier ambigu.
- Pas de façade qui double un autre chemin d'import : un objet, un chemin.
- Un renommage de fichier se fait avec `git mv`, puis tous les imports sont mis à jour.

## 3. Données persistées

- Clés JSON et noms de fichiers de données en anglais, centralisés dans `core/utils/filenames.py`. Aucun nom de fichier de données n'est écrit en dur ailleurs.
- Aucun alias de compatibilité et aucune lecture de repli : les anciens conteneurs `.asbel` ne sont plus pris en charge.

**Fichiers de données du conteneur**

| Ancien nom en dur | Constante | Nouveau nom |
|---|---|---|
| `echeances.json` | `DEADLINES_FILE` | `deadlines.json` |
| `membres.json` | `MEMBERS_FILE` | `members.json` |
| `campagnes.json` | `CAMPAIGNS_FILE` | `campaigns.json` |
| `ventes.json` | `CAMPAIGN_SALES_FILE` | `campaign_sales.json` |
| `campagne_nomade_export.json` | `CAMPAIGN_EXPORT_FILE` | `campaign_export.json` |
| `caisse_nomade_export.json` | `COUNTER_EXPORT_FILE` | `counter_export.json` |
| `documents_meta.json` | `DOCUMENTS_META_FILE` | inchangé |
| `import_models.json` | `IMPORT_PRESETS_FILE` (fait partout) | `import_presets.json` |
| `caisse_sessions.json` | `COUNTER_SESSION_FILE` (session, dict) et `COUNTER_TICKETS_FILE` (tickets, liste) | `counter_session.json` et `counter_tickets.json` (décidé et fait dans `counter_view.py`) |
| `satellites.json` | `SATELLITES_FILE` (supprimée de `filenames.py` et de l'assistant d'exercice) | supprimé : aucun code ne l'écrit |
| `motifs_categories.json` | `REASONS_CATEGORIES_FILE` (dans `filenames.py`, déjà importée par l'assistant d'exercice) | `reasons.json` (fait) |

Fichiers hors conteneur, laissés tels quels : `config.json` (préférences de l'utilisateur, `ConfigManager`) et `core/regulatory/pcmn_asbel.json` (ressource embarquée).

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
| bénéficiaire / nom de l'association | `beneficiary_name` / `org_name` |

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
| `generer_sepa_qr` | `generate_sepa_qr` (paramètres `iban`, `beneficiary_name`, `amount`, `reference`) |
| clés du résultat de `generate_sepa_qr` | `iban`, `name`, `amount`, `amount_text`, `reference`, `payload`, `matrix` (anciennes : `nom`, `montant_num`, `montant`, `communication`) |
| `BonCommandePdfExporter` | `OrderFormPdfExporter` |
| `exporter_bons_commande` | `OrderFormPdfExporter.export_order_forms` (paramètres `org_name`, `org_iban`, `layout_mode`, `operation_name` ; `**kwargs` et `nom_asbel` supprimés) |
| `me_nettoyer_valeur` / `me_preparer_col_str` | `clean_value` / `build_label` |
| `me_supprimer_accents` | supprimée (doublon), on utilise `strip_accents_qr` |
| `annee_active` | `active_year` |
| `exercice_gele` | `fiscal_year_frozen` |
| `ouvrir_exercice` | `open_fiscal_year` |
| `enregistrer_exercice` | `save_fiscal_year` |
| `update_exercise_display` | `update_fiscal_year_display` |
| `check_exercise_or_prompt` | `require_fiscal_year` |
| `afficher_message_asbel` | `show_message` |
| `generer_prochaine_vcs_asbel` / `generate_next_vcs` | `next_structured_reference` |
| `get_asbl_metadata` | `get_organization_metadata` (clés du résultat : `name`, `cbe_number`, `iban`, `year`, `raw`) |
| `_read_meta` | `load_metadata` |
| `filtrer_doublons_importation` | `filter_import_duplicates` |
| `demander_fichier_asbel` | `ask_file_path` (déjà en place dans `messages.py`) |
| paramètre `val_defaut` de `NotificationManager.ask_number` | `default_value` (comme `ask_text`) |
| `_securiser_sorties_console` (`main.py`) | `_secure_console_output` |
| `PdfReportManager.generate_annexe_8_pdf` / `generate_annexe_7_pdf` | `generate_annex_8_pdf` / `generate_annex_7_pdf` (déjà en place dans `pdf_report.py`) |
| clé `vcs` ou `ref` lue par `CampaignManager.reconcile_vcs_payments` | `structured_reference` (seule clé lue, comme dans `campaigns.json`) |
| clés lues par `SearchFilterManager` : `date_reunion`, `date_admission`, `recette`, `depense`, `montant` | `meeting_date`, `admission_date`, `income`, `expense`, `amount` |
| `reapply_application_font` / `install_linux_desktop_file` (`assets.py`) | `reapply_app_font` / `install_desktop_entry` (alias français supprimés) |
| `editer_modele_importation_dialog` | `edit_import_preset` (l'alias `editer_configuration_avancee_dialog` est supprimé) |
| `charger_modeles_importation` / `sauvegarder_modeles_importation` | `BankParserManager.load_import_presets` / `BankParserManager.save_import_presets` (pas de copie dans le module de dialogues) |
| `normaliser_date_str` | supprimée : doublon de `BankParserManager.normalize_date` |
| `auto_detect_csv_config` | supprimée : on appelle `BankParserManager.auto_detect_config` |
| `BankParserManager.parse_file(model_config=...)` | `BankParserManager.parse_file(preset=...)` |
| `DEFAULT_IMPORT_MODELS` | `BankParserManager.DEFAULT_IMPORT_PRESETS` (le nom « Modèle Personnalisé » est la constante `CUSTOM_PRESET_NAME` de `bank_parser.py`) |
| `IMPORT_MODELS_FILE` | `IMPORT_PRESETS_FILE` |
| clés d'un preset d'import : `col_tiers`, `col_motif`, `col_solde` | `col_counterparty`, `col_reason`, `col_balance` (comme dans `BankParserManager`) |
| clés des écritures extraites : `tiers`, `motif`, `recette`, `depense`, `solde` | `counterparty`, `reason`, `income`, `expense`, `balance` |
| `validate_bce_number` | `validate_cbe_number` |
| `valider_iban_belge` / `valider_bce` / `valider_email` / `valider_code_postal` (appels de `form.py`) | `validate_belgian_iban` / `validate_cbe_number` / `validate_email` / `validate_postal_code` (déjà en place dans `validators.py`) |
| `FormManager.validate_bce_field` | `validate_cbe_field` |
| clé du nom de l'association dans `meta.json` : `asbl_name` | `org_name` (celle que lit `get_organization_metadata`) |
| fichiers `assets/models/modele_1.png` et `modele_2.png` | `layout_1.png` et `layout_2.png` (déjà renommés dans `assets/models/`) |
| `LegalCalendarManager.load_echeances` / `add_echeance` / `toggle_echeance_status` | `load_deadlines` / `add_deadline` / `toggle_deadline_status` (déjà en place dans `legal_calendar.py`) |
| attributs de `LegalDeadline` : `ech`, `titre`, `dest`, `statut` | `due_date`, `title`, `recipient`, `status` (déjà en place) |
| `EcritureComptable` | `JournalEntry` |
| `MembreASBL` | `Member` |
| `EcheanceLegale` | `LegalDeadline` |
| `SessionComptoir` / `TicketVente` | `CounterSession` / `SaleTicket` |
| `AssembleeGenerale` / `ResolutionAG` | `GeneralAssembly` / `AssemblyResolution` |
| `ExerciseManager` | `FiscalYearManager` |
| `_load_fiscal_year_figures` | `_load_figures` |
| `_vat_calculator_dialog` | `_vat_dialog` |
| `_heritage_tax_calculator_dialog` | `_heritage_tax_dialog` |
| `_depreciation_calculator_dialog` | `_depreciation_dialog` |
| `VATCalculator.check_exemption_status` | `VATCalculator.check_threshold` (l'autre nom est supprimé) |
| `VATFranchiseCalculator` | supprimé (alias) |
| `RegulatoryManager` (`core/calculators/regulatory.py`) | supprimé (second chemin d'accès aux calculateurs : on importe chaque calculateur directement) |
| clé `is_valid` de `validate_allowance` | supprimée, on garde `compliant` |
| `_d` / `_q` (`regulatory.py`) | `_to_decimal` / `_quantize` |
| `saisie_ecriture_dialog` | `edit_journal_entry` (paramètre `on_updated`) |
| `ouvrir_comptoir_dialog` / `encaissement_direct_dialog` | `open_counter` / `collect_payment` (paramètre `on_updated`) |
| `arrete_caisse_dialog` / `supprimer_comptoir_dialog` | `close_counter` (sans callback) / `delete_counter` (paramètre `on_updated`) |
| `exporter_caisse_nomade_dialog` / `fusionner_caisse_nomade_dialog` | `export_counter` / `merge_counter` (paramètre `on_updated`) |
| `assign_category_dialog` / `manage_categories_dialog` | `assign_category` / `manage_categories` (paramètre `on_updated`) |
| clés des tickets de `counter_data` : `ticket`, `date`, `description`, `mode`, `montant`, `statut`, `vcs` | `ticket_id`, `timestamp`, `detail`, `mode`, `total`, `status`, `structured_reference` (comme `SaleTicket`) |
| clés de `session_config` : `evenement`, `formule`, `fond_initial`, `statut` ; valeurs `produits`, `active`, `fermee` | `event_name`, `formula`, `initial_float`, `status` ; valeurs `products`, `open`, `closed` (comme `CounterSession`, qui n'a pas encore de champ `formula`) |
| clés du fichier d'export du comptoir : `config`, `items` | `session`, `tickets` |
| type de fiche `satellites` de `show_entry_details` | `regulatory_tools` |
| méthode `_sauvegarder_caisse` de `CounterView` | `_save_counter` |
| `PCMNManager.detect_pcmn_code(is_recipe=...)` (appel erroné) | `is_income=...` |
| champ `number` de `JournalEntry` | ajouté (numéro d'ordre assigné par la vue du journal) |
| `lancer_campagne_csv_dialog` / `editer_commande_rendu_dialog` | `launch_campaign` / `edit_order` (paramètre unique `on_updated`, `on_success_cb` supprimé) |
| `rapprocher_paiements_vcs_dialog` / `synthese_fournisseur_dialog` | `match_payments` / `show_supplier_summary` |
| `cloturer_operation_dialog` / `supprimer_campagne_ou_bon_dialog` | `close_campaign` / `delete_campaign_or_order` |
| `exporter_nomade_dialog` / `fusionner_nomade_dialog` | `export_campaign` / `merge_campaign` |
| clés des commandes de `campaigns.json` : `reference` ou `ref`, `nom` ou `client`, `motif` ou `campagne`, `sous_categorie`, `montant`, `statut`, `vcs`, `bon_rendu`, `articles`, `produits_detailles` (`qte`, `prix`), `cloturee`, `statut_campagne`, `date_paiement` | `ref`, `name`, `campaign`, `category`, `amount`, `status`, `structured_reference`, `form_status`, `items`, `products` (`quantity`, `price`), `closed`, `campaign_status`, `payment_date` (`ref`, `name`, `amount` et `status` comme `CampaignOrder`) |
| `_saisie_manuelle_action` / `_modifier_ecriture_action` / `_supprimer_ecriture_action` (`JournalView`) | `_edit_entry_action` / `_edit_selected_action` / `_delete_selected_action` |
| `_editer_modeles_action` / `_editer_motifs_categories_action` / `_rechercher_filtres_action` / `_importer_extrait_action` / `_suivi_pj_manquantes_action` (`JournalView`) | `_edit_presets_action` / `_edit_reasons_action` / `_search_action` / `_import_statement_action` / `_missing_docs_action` |
| `_renumeroter_journal_logic` / `_sauvegarder_journal` | `_renumber_journal` / `_save_journal` |
| méthodes de `CounterView` : `_ouvrir_comptoir`, `_encaissement_direct`, `_arrete_caisse`, `_supprimer_comptoir`, `_exporter_caisse_nomade`, `_fusionner_caisse_nomade`, `_supprimer_ticket` | `_open_counter_action`, `_collect_payment_action`, `_close_counter_action`, `_delete_counter_action`, `_export_counter_action`, `_merge_counter_action`, `_delete_ticket` |
| attributs de `DashboardView` : `card_bq`, `card_cs`, `card_tot`, `card_ech` ; méthodes `_on_caisse`, `_on_campagnes` | `card_bank`, `card_cash`, `card_total`, `card_deadline` ; `_on_counter`, `_on_campaigns` |
| `demander_confirmation_asbel` / `traiter_importation_avec_doublons` | `ask_confirmation` / `handle_import_duplicates` (noms supposés, à vérifier dans `messages.py`) |
| lecture et écriture JSON des fichiers de session (copies locales dans les vues) | `read_session_json` / `write_session_json` (`core/utils/session_files.py`, nouveau) |
| `AssembleeGenerale` (`type_ag`, `date_reunion`, `lieu`, `membres_presents`, `membres_representes`, `statut_greffe`) | `GeneralAssembly` (`assembly_type`, `meeting_date`, `location`, `members_present`, `members_represented`, `registry_status`) |
| `ResolutionAG` (`titre`, `description`, `statut`) | `AssemblyResolution` (`title`, `description`, `status`) |
| méthodes de `GovernanceView` : `_rediger_pv_dialog`, `_publier_moniteur_dialog`, `_registre_ubo_dialog`, `_supprimer_acte_item`, `_supprimer_acte_action`, `_sauvegarder_gouvernance` ; attribut `gov_data` | `_draft_minutes_dialog`, `_publish_gazette_dialog`, `_ubo_register_dialog`, `_delete_act`, `_delete_selected_action`, `_save_acts` ; `governance_data` |
| clés de `meta.json` lues par les vues : `annee`, `solde_initial_banque`, `solde_initial_caisse` | `year`, `initial_bank_balance`, `initial_cash_balance` (celles que l'assistant d'exercice écrit) |
| `creer_nouvel_exercice` (`MainWindow`, appelé par `ShortcutManager`) | `new_fiscal_year` |
| `basculer_gel_exercice` (`MainWindow`) | `toggle_freeze` |
| `_lancer_campagne_csv` (`CampaignsView`, appelé par `ShortcutManager`) | `_launch_campaign_action` |
| autres méthodes de `CampaignsView` : `_rapprocher_paiements_vcs`, `_synthese_fournisseur`, `_cloturer_operation`, `_supprimer_campagne_ou_bon`, `_exporter_nomade`, `_fusionner_nomade`, `_sauvegarder_campagnes`, `_on_commande_updated`, `_supprimer_commande` | `_match_payments_action`, `_supplier_summary_action`, `_close_campaign_action`, `_delete_campaign_action`, `_export_campaign_action`, `_merge_campaign_action`, `_save_campaigns`, `_on_order_updated`, `_delete_order` |
| clés des membres de `members.json` : `nom`, `qualite`, `telephone`, `adresse`, `date_admission`, `cotisation_montant`, `statut_cotisation` | `name`, `member_type`, `phone`, `address`, `admission_date`, `dues_amount`, `dues_status` (comme `Member`) |
| méthodes de `MembersDuesView` : `_modifier_selection_action`, `_imprimer_appel_action`, `_generer_registre_pdf`, `_supprimer_membre_action`, `_supprimer_membre_item`, `_sauvegarder_membres` | `_edit_selected_action`, `_print_dues_call_action`, `_register_pdf_action`, `_delete_selected_action`, `_delete_member`, `_save_members` |
| clés de `governance.json` : `nature`, `date`, `organe`, `fichier`, `statut`, `resolutions` | `kind`, `date`, `body`, `file_name`, `status`, `resolutions` (celles que documente `GovernanceManager.load_governance_acts`) |
| clé `effectifs` lue par `GovernanceView` dans le résultat de `calculate_member_stats` | `effective` (clé réelle du manager) |
| `GeneralAssembly.assembly_type` reçu comme libellé affiché | codes `AGO`, `AGE`, `CA`, `BUREAU` (la vue passe le code, pas le libellé) |
| `SatellitesView` / attribut `satellites_data` | `RegulatoryToolsView` / `tools_data` (la clé de module `satellites` de `main_window` et de `I18nManager` est conservée) |
| clés des fiches de `RegulatoryToolsView` : `nom`, `plafond`, `desc`, `montant`, `statut` | `name`, `ceiling`, `description`, `amount`, `status` |
| méthodes de `RegulatoryToolsView` : `_volunteer_allowances_dialog` | `_volunteer_dialog` (les autres noms de la liste ci-dessus sont appliqués) |
| méthodes de `DocumentsArchiveView` : `_charger_meta`, `_sauvegarder_meta`, `_joindre_piece_action`, `_affecter_categorie_dialog`, `_gerer_categories_action`, `_sauvegarder_exercice_action`, `_calculer_sha256_action`, `_sauvegarder_cloud_action`, `_supprimer_document_action`, `_appliquer_filtre_categorie`, `refresh_data_with_list` | `_load_meta`, `_save_meta`, `_attach_document_action`, `_assign_category_dialog`, `_manage_categories_action`, `_save_fiscal_year_action`, `_sha256_action`, `_external_backup_action`, `_delete_selected_action`, `_apply_category_filter`, `_fill_table` |
| méthodes de `ReportsView` : `_generer_pdf_journal`, `_generer_annexe_8`, `_generer_annexe_7`, `_generer_budget_pdf`, `_load_journal_data` | `_journal_pdf_action`, `_annex_8_action`, `_annex_7_action`, `_budget_pdf_action`, `_load_journal` (le code commun est dans `_export_report`) |
| clés des rapports de `ReportsView` : `titre`, `desc`, `montant`, `statut`, `fichier` | `title`, `description`, `amount`, `status`, `file_name` |

## 6. Textes

- Docstrings et commentaires en anglais : une ligne de résumé, puis `Args` et `Returns` quand c'est utile.
- Les textes affichés à l'utilisateur restent en français jusqu'au chantier de l'internationalisation, qui les fera passer par `I18nManager.tr()`.

## 7. Processus de travail

- Un fichier n'est modifié que si son contenu complet est dans le chat.
- **Une seule passe par fichier** : imports, identifiants, docstrings et commentaires sont traités ensemble.
- Les lots comptent de 3 à 5 fichiers complets. Ordre : `core`, puis `ui`, puis `tests`.
- Pour un fichier à déplacer : `git mv` d'abord, puis `/add` du nouveau chemin, puis correction du contenu.
- À la fin de chaque lot, la réponse rappelle à l'utilisateur de faire un `/commit`.
- Après chaque lot : `git log --oneline -3` pour confirmer le commit, et `python -m compileall -q core ui tests` pour détecter les erreurs de syntaxe.
- Si, après une réponse, `git status --short` ne montre aucune modification sur les fichiers annoncés, le lot n'a pas été écrit : vérifier avec `/ls` que les fichiers sont dans le chat, puis redemander le lot.
- Ne jamais faire de `/drop` d'un fichier avant d'avoir confirmé son commit avec `git log`.
- Les façades et doublons ne sont supprimés qu'à la fin, quand `grep` ne trouve plus aucun importeur.
- Quand un renommage change une signature ou une clé de retour, les appelants non encore traités restent cassés jusqu'à leur lot : c'est attendu, la liste en est donnée dans la réponse du lot.
- Pytest est lancé à la fin du chantier, quand tous les renommages sont terminés. L'exécution automatique des tests par aider (`auto-test`) est désactivée pendant le chantier.
- À la fin : regroupement des doublons (`_to_money`, `_read_json`), mise à jour de `PLAN_NETTOYAGE.md`, `CONVENTIONS.md` et `ARCHITECTURE.md`. Les alias temporaires de `ui/utils/assets.py` et `core/utils/helpers.py` sont supprimés.

## 8. Règles de couche et carte des modules

**Règle de couche** : `core/` ne dépend jamais de `ui/` ni de Qt. Une fonction du `core` qui appelle l'interface est une erreur d'architecture.

**Un objet, un chemin d'import.** Chaque ancien chemin est remplacé par le nouveau dans tous les fichiers, puis supprimé.

| Ancien chemin | Nouveau chemin |
|---|---|
| `core.storage.session` | `core.managers.session` |
| `core.storage.config` | `core.managers.config` |
| `core.storage.container` | `core.managers.container` |
| `core.managers.regulatory` | `core.calculators.regulatory` (le code y est déplacé, `core.managers` ne le réexporte plus) |
| `core.modules.business` | supprimé (façade) |
| `core.modules.order_form` | `core.managers.order_form` (fait) |
| `ui.components.dialog_manager` | `ui.managers.dialog` |
| `ui.components.sidebar` | `ui.managers.sidebar` |
| `ui.components.table_manager` | `ui.managers.table` |
| `ui.utils.factory` | `ui.managers.factory` |
| `ui.utils.icons` | `ui.managers.icons` |
| `ui.styles.theme` | `ui.managers.theme` |
| `ui/views/satellites_view.py` | `ui/views/regulatory_tools_view.py` (fait) |
| `ui/dialogs/import_model_dialog.py` | `ui/dialogs/import_preset_dialogs.py` (fait) |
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

## 9. Problèmes constatés hors renommage

Ces points ne relèvent pas du chantier de nommage. Ils sont repérés en passant. Les plus graves sont déjà reversés dans `PLAN_NETTOYAGE.md` (priorité 5) ; ce tableau reste la liste complète. À compléter à chaque lot. Les problèmes de génération PDF et de gel d'interface figurent dans `PLAN_NETTOYAGE.md` (1.3).

| Fichier | Problème | Gravité |
|---|---|---|
| `ui/views/dashboard_view.py` (`_on_import`) | Les opérations importées sont ajoutées à une liste locale, jamais écrite dans `journal.json`, et elles n'ont pas de numéro d'ordre. Le message annonce un succès alors que rien n'est enregistré. Il faudrait passer par `JournalView` (numérotation et sauvegarde). | Critique |
| `ui/views/dashboard_view.py` (`_on_counter`, `_on_campaigns`) | Appel de `window().display_module(...)`, méthode absente de `MainWindow`, qui expose `switch_view(index)`. Les deux boutons ne font rien. À traiter dans le lot `main_window`. | Haute |
| `ui/views/journal_view.py`, `ui/views/dashboard_view.py` | Les fichiers `.ofx` et `.qfx` sont acceptés mais pas analysés. Le journal affiche quand même « traité avec succès », et le tableau de bord ne fait rien. | Haute |
| `ui/views/journal_view.py`, `ui/views/dashboard_view.py` | Calculs financiers en `float` (convention 1 : `Decimal`). | Moyenne |
| `ui/views/journal_view.py`, `ui/views/dashboard_view.py` | Le formatage `.replace(",", "").replace(".", ",")` supprime le séparateur de milliers (« 1234,50 ») et, appliqué à toute une phrase, supprime aussi les virgules du texte. Corrigé seulement dans le suivi des pièces manquantes. `counter_view._format_eur` fait bien (Decimal, espace) : prévoir un formateur commun. | Moyenne |
| `ui/views/journal_view.py` | Couleurs en dur (`#059669`, `#dc2626`) au lieu de `ThemeManager.get_color_hex`, et couleurs fixes des `StatCard` du tableau de bord (plan 2, thème). | Moyenne |
| `ui/views/journal_view.py` | `filtered_data` vide signifie « pas de filtre » : un filtre sans résultat est confondu avec l'absence de filtre dans les actions sur la sélection. | Basse |
| `ui/views/dashboard_view.py` | La séparation banque / caisse repose sur la présence de « Espèces » ou « Cash » dans le champ `mode` : fragile. | Basse |
| `ui/views/*.py` | Les attributs `lbl_t` et `mat_tbl` (noms obscurs) sont conservés car les dialogues déjà traités les lisent. À renommer dans une passe dédiée, avec les dialogues. | Basse |
| clés de `meta.json` | Les vues lisaient des clés françaises alors que l'assistant d'exercice écrit des clés anglaises : soldes et année toujours à 0 et 2026. Corrigé dans les vues journal et tableau de bord. Les autres lecteurs de `meta.json` (managers, `main_window`, calendrier légal) sont à contrôler avec `git grep`. | Haute |
| `ui/views/governance_view.py` (`_draft_minutes_dialog`) | « Organe / Participants » est saisi mais jamais transmis au PDF. Toutes les résolutions sont « Approuvée » avec le titre « Décision AG ». La date est un texte libre non validé. Une saisie non numérique des effectifs est remplacée en silence par 1 et 0. | Moyenne |
| `ui/views/governance_view.py` (`_delete_selected_action`) | La suppression d'un acte ne supprime pas le PDF archivé et ne vérifie pas que l'exercice est gelé. | Moyenne |
| clés de `governance.json` | Passées en anglais dans la vue (`kind`, `body`, `file_name`, `status`), comme le documente le manager. Le type de fiche `gouvernance` de `show_entry_details` (`detail_dialogs.py`) lit sans doute encore les anciennes clés, et son nom devrait peut-être passer en anglais : à vérifier. | Haute |
| `ui/dialogs/search_dialogs.py` (`export_pdf`) | « Exporter la Sélection en PDF » écrit du texte brut dans un fichier `.pdf` : le fichier est illisible. À remplacer par `PdfReportManager.generate_journal_pdf`, après vérification des clés d'identité que lit `_org_fields`. | Haute |
| `ui/dialogs/search_dialogs.py` (`edit_selection`) | La liste des résultats est une copie du journal de la vue. Si le dialogue d'écriture modifie le dictionnaire sur place, la vue sauvegarde sa propre liste, qui ne contient pas la modification. À vérifier avec `journal_dialogs.py`. | Haute |
| `ui/views/main_window.py` | Les attributs de widgets (`btn_new_ex`, `btn_open_ex`, `btn_save_ex`, `btn_asbel_meta`, `btn_echeances`, `btn_help_sc`, `lbl_ex_info`) et `active_asbel_file` gardent leur nom : `ResponsiveManager`, les tests ou d'autres vues les lisent peut-être. À renommer après `git grep`. | Basse |
| `ui/views/main_window.py` (`update_fiscal_year_display`) | `setObjectName` est appelé sur `btn_freeze` sans réappliquer le style : le bouton ne change probablement pas de couleur selon l'état gelé. | Basse |
| `ui/views/members_dues_view.py` (`_print_dues_call_action`, `_register_pdf_action`) | Les « PDF » (appel de cotisation, registre des membres) sont du texte brut écrit dans un fichier `.pdf` : illisible dans un lecteur PDF. L'année `2026` est écrite en dur dans les noms de fichiers. À remplacer par un export ReportLab (`core/managers/pdf_report.py`). | Haute |
| `ui/views/members_dues_view.py` | Le bouton « Ajouter » appelait `_edit_member_dialog` directement : Qt passait `checked` comme `item`. Corrigé par une lambda. | Basse (corrigé) |
| `ui/views/campaigns_view.py` (`_on_cell_double_clicked`) | Le test `"" in cur` était toujours vrai (un emoji a disparu) : le double clic ne ramenait jamais le statut à « En attente ». Corrigé en testant `"En attente" in current`. | Moyenne (corrigé) |
| `ui/views/campaigns_view.py` | La clé `classe` des commandes n'est pas dans la décision de `NAMING.md` : elle est conservée telle quelle. À aligner avec `campaign_dialogs.py` (à vérifier avec `git grep -n "classe"`). | Basse |
| `ui/views/campaigns_view.py` (`refresh_data`) | Repli sur `campaign_sales.json` quand `campaigns.json` est absent, mais la sauvegarde écrit toujours dans `campaigns.json` : à clarifier (un seul fichier). | Basse |
| `ui/views/settings_view.py` | Les libellés des listes (thèmes, langues, tailles de police) sont en français brut et la taille « 10 pt » n'est pas liée à `get_qss_font_px`. À traiter avec le chantier I18n. | Basse |
| `ui/managers/responsive.py` | L'import local de `ResponsiveGrid` dans `handle_window_resize` est conservé pour éviter un import circulaire possible avec `ui.managers`. À vérifier lors de la migration de `ui/managers/*`. | Basse |
| `ui/views/reports_view.py` (`refresh_data`) | Le tableau des rapports est fictif : montants fixes (3264,50 € et 5260,00 €), date du jour, année 2026 en dur, affichés dès que `journal.json` existe, que les PDF aient été générés ou non. Il faudrait lister les PDF réellement présents dans `documents/` avec les montants calculés. | Haute |
| `ui/views/reports_view.py` | `PdfReportManager` reçoit les métadonnées de `get_organization_metadata()` (clés `name`, `cbe_number`, `iban`, `year`). À vérifier que `pdf_report.py` lit bien ces clés (et pas d'anciennes clés françaises). Le nom des fichiers contient aussi `2026` en dur. | Haute |
| `ui/views/documents_archive_view.py` | Quand le filtre de catégorie ne donne aucun résultat, `filtered_files` est vide et la vue retombe sur `files` pour la sélection : si le tableau affiche une ligne de message, un clic dessus cible le premier document. | Moyenne |
| `ui/views/documents_archive_view.py` (`_external_backup_action`) | L'année `2026` en dur est remplacée par `active_year` de la fenêtre principale. | Basse (corrigé) |
| `ui/views/documents_archive_view.py` (`_sha256_action`) | Le hachage lit chaque fichier entier en mémoire dans le thread de l'interface (voir `PLAN_NETTOYAGE.md`, 1.3). Seuls les 8 premiers fichiers sont traités sans le dire à l'utilisateur. | Basse |

## 10. État d'avancement (à mettre à jour à chaque lot)

**Terminé** : `core/utils/filenames.py`, `core/managers/order_form.py`, `core/sepa/qr_generator.py`, `core/managers/bank_parser.py`, `core/models/journal_entry.py`, `ui/dialogs/import_preset_dialogs.py`, `ui/dialogs/fiscal_year_wizard.py`, `ui/dialogs/messages.py`, `ui/dialogs/search_dialogs.py`, `ui/dialogs/legal_dialogs.py`, `ui/dialogs/member_dialogs.py`, `ui/dialogs/journal_dialogs.py`, `ui/dialogs/reasons_dialog.py`, `ui/dialogs/campaign_dialogs.py`, `ui/dialogs/__init__.py`. Les autres modules de `core/models` ont déjà leurs nouveaux noms de fichiers (noms des classes à vérifier avec `git grep -n "^class " core/models`).

**Terminé (suite)** : `ui/dialogs/counter_dialogs.py`, `ui/dialogs/detail_dialogs.py`, `ui/dialogs/document_dialogs.py` ; `core/models/counter.py` était déjà conforme.

**Terminé (suite 2)** : `core/utils/session_files.py` (nouveau), `ui/views/journal_view.py`, `ui/views/dashboard_view.py`, `ui/views/counter_view.py`. Les trois vues lisent et écrivent leurs fichiers par `read_session_json` / `write_session_json` et les constantes de `filenames.py`.

**Terminé (suite 3)** : `ui/views/governance_view.py`. Au passage, `journal_view.py` et `dashboard_view.py` lisent les clés anglaises de `meta.json` (`year`, `initial_bank_balance`, `initial_cash_balance`). Les autres lecteurs de ces clés restent à vérifier avec `git grep -nE "\"(annee|solde_initial_banque|solde_initial_caisse)\"" -- '*.py'`.

**Terminé (suite 4)** : `ui/dialogs/search_dialogs.py` (reprise : noms de fichiers en dur), `ui/managers/shortcut.py`, `ui/views/governance_view.py` (clés alignées sur `GovernanceManager`, codes d'assemblée, affirmation UBO retirée), `core/managers/governance.py` (docstring). `ShortcutManager` appelle déjà `new_fiscal_year`, `open_fiscal_year`, `save_fiscal_year`, `_launch_campaign_action` et `_edit_member_dialog` : ces méthodes doivent exister dans `main_window`, `campaigns_view` et `members_dues_view`.

**Terminé (suite 5)** : `ui/views/main_window.py`. Les noms `new_fiscal_year_wizard`, `show_overdue_reminder` et la clé `year` renvoyée par `unpack_asbel` sont supposés d'après ce document : à vérifier avec `git grep`. L'import de `SatellitesView` reste en place jusqu'au `git mv` de `satellites_view.py`.

**Terminé (suite 6)** : `ui/views/members_dues_view.py`, `ui/views/campaigns_view.py`. Les signatures `edit_member(parent, members, item=, on_updated=)`, `delete_member(parent, members, item, on_updated=)` et `edit_order(parent, order, all_campaigns=, on_updated=)` sont supposées d'après ce document : à vérifier avec `git grep -nE "def (edit_member|delete_member|edit_order|launch_campaign)"`. `show_entry_details(..., sheet_type="sale")` est utilisé pour les commandes.

**Terminé (suite 7)** : `ui/views/settings_view.py`, `ui/managers/responsive.py` (import `core.managers.session`, appel à `update_fiscal_year_display`), `tests/unit/test_shortcut_manager.py` (`DummyWindow` avec `save_fiscal_year`, `open_fiscal_year`, `new_fiscal_year`).

**Terminé (suite 8)** : `ui/dialogs/member_dialogs.py` (clés des membres et `Member(...)`, échéances via `session_files`), `ui/views/reports_view.py`, `ui/views/documents_archive_view.py`, `ui/views/regulatory_tools_view.py` (ex `satellites_view.py`), `ui/views/main_window.py` (`RegulatoryToolsView`), `ui/dialogs/detail_dialogs.py` (libellés `ceiling`, `description`, `amount`, `ref`, `campaign`, `form_status`). Toutes les vues sont traitées. Noms supposés : `PdfReportManager` dans `core.managers.pdf_report`, `get_organization_metadata` dans `core.utils.organization`, `DOCUMENTS_META_FILE` dans `filenames.py`.

**Terminé (suite 9)** : migration `core.storage` vers `core.managers` terminée dans `core/managers/i18n.py`, `main.py` (imports directs depuis `ui.utils.assets`, plus de passage par `core.utils.helpers`), `ui/managers/` (`icons`, `sidebar`, `theme`, `dialog`, `notification`, `print`), `ui/components/` (`material_table`, `responsive_grid`), `ui/utils/assets.py` et les tests `test_container`, `test_members_dues`, `test_config`, `test_icons`, `test_legal_calendar`, `test_campaigns`. `test_final_managers.py` : seuls l'import de `SessionManager` et les docstrings sont traités ; son corps attend les modèles `counter`, `member`, `journal_entry`, `fixed_asset` et les managers `counter` et `member`.

**Terminé (suite 10)** : éclatement de `core/utils/helpers.py` terminé. `core/managers/member.py` importe `get_organization_metadata` depuis `core.utils.organization` (import au niveau du module) et `tests/static/test_structure.py` utilise `get_organization_metadata` et `next_structured_reference`. `helpers.py` est supprimé (`git rm`), ainsi que ses façades vers `ui`.

**Terminé (suite 11)** : suppression des six alias français de `ui/utils/assets.py` (`git grep` ne trouvait plus aucun appelant). Tests : `test_pdf_report` (clés `name`, `cbe_number`, `iban`, `year`, `JournalEntry`), `test_governance_manager` (modèles `GeneralAssembly` et `AssemblyResolution`, arguments de `verify_quorum`, clés des membres et des actes), `test_new_managers` (import et classe `FiscalYearManager` seulement), `test_final_managers` (setters des modèles, `CounterManager`, constructeur de `Member`).

**Terminé (suite 12)** : `test_new_managers.py` scindé en `test_fiscal_year_manager.py`, `test_campaign_manager.py` et `test_export_manager.py` (clés alignées sur les retours réels des managers). `CampaignManager` ne lit plus que la clé `structured_reference`. `SearchFilterManager` lit les clés anglaises. `PLAN_NETTOYAGE.md` : `generate_annex_8_pdf`.

**Terminé (suite 13)** : `test_final_managers.py` scindé en `test_counter_manager.py`, `test_member_manager.py`, `test_filter.py` et `test_models.py` (clés de `calculate_stats` en anglais, données de `SearchFilterManager` en anglais). `test_governance_manager` : clés `associates`, `gazette_required`, `form`.

**Terminé (suite 14)** : `test_sepa.py` (`generate_sepa_qr`, clé `amount_text`, textes en anglais) et `test_core_managers.py` (calculateurs importés depuis `core.calculators.regulatory`, `check_threshold`, clé `compliant`). Noms supposés des classes : `VATCalculator`, `HeritageTaxCalculator`, `VolunteerExpenseCalculator`, `DepreciationCalculator` (à vérifier avec `git grep -n "^class " core/calculators`).

**Pytest complet (suite 15)** : 119 réussis, 8 échecs sur 127. Les classes des calculateurs sont vérifiées (`VATCalculator`, `HeritageTaxCalculator`, `VolunteerExpenseCalculator`, `DepreciationCalculator`). `RegulatoryManager` a été supprimé en suite 20.

**Terminé (suite 16)** : `test_bank_parser.py` (`normalize_date`, `col_counterparty`), `test_legal_calendar.py` (`load_deadlines`, `add_deadline`, `toggle_deadline_status`, attributs `title` et `status`), `ui/managers/form.py` (imports `validate_*` au niveau du module, `validate_cbe_field`, textes en anglais, bug 1.2 de `PLAN_NETTOYAGE.md` corrigé : lecture de `widget.value()` pour les spin boxes).

**Terminé (suite 17)** : `ui/views/reports_view.py` appelle `generate_annex_8_pdf` et `generate_annex_7_pdf` (les anciens noms levaient une `AttributeError`). `tests/static/test_structure.py` : `on_updated` et `generate` ajoutés aux callbacks connus. `test_campaigns.py` : clé `org_name` dans `meta.json`, ressources `layout_1.png` et `layout_2.png`.

**Terminé (suite 18)** : `ui/dialogs/legal_dialogs.py` (appels `load_deadlines`, `add_deadline`, `toggle_deadline_status`, `get_overdue_deadlines`, attributs `due_date`, `title`, `recipient`, `status`, `validate_cbe_field`, constante `DEFAULT_DEADLINES` supprimée car doublon de `DEFAULT_LEGAL_DEADLINES`, helper `_log_ignored`) et `tests/unit/test_form_manager.py`. `test_campaigns.py` et `test_structure.py` passent (21 réussis).

**Terminé (suite 19)** : `tests/integration/test_container.py` écrit les clés `org_name` et `cbe_number` dans `meta.json`. Pytest complet : 126 réussis, 1 échec sur 127.

**Terminé (suite 20)** : `ui/dialogs/member_dialogs.py` ajoute l'échéance de départ d'un membre par `LegalCalendarManager.load_deadlines` / `save_deadlines` et `LegalDeadline` (l'ancien code importait `DEFAULT_DEADLINES` et écrivait les clés `ech`, `titre`, `dest`, `statut`, illisibles par le manager). `RegulatoryManager` supprimé de `core/calculators/regulatory.py`.

**Terminé (suite 21)** : regroupement des doublons. `to_money` est dans `core/utils/money.py` (copies supprimées de `campaign.py`, `fiscal_year.py` et `fiscal_year_wizard.py`). `read_json_file(path, default)` est dans `core/utils/session_files.py`, et `read_session_json` s'appuie dessus. `ARCHITECTURE.md` et `CONVENTIONS.md` sont à jour. `PLAN_NETTOYAGE.md` n'est pas concerné. Reste à faire à la fin : fusion de `NAMING.md` dans `CONVENTIONS.md`.

**Pytest complet (suite 21)** : 127 réussis sur 127.

**Terminé (suite 22)** : la constante des motifs est unique. `REASONS_CATEGORIES_FILE` (`filenames.py`) vaut `reasons.json`, et `ui/dialogs/reasons_dialog.py` l'importe au lieu de définir `REASONS_FILE`. Le dialogue et l'assistant d'exercice utilisent désormais le même fichier.

**Tests et appelants encore à finir** : aucun.

**Imports cassés connus** : aucun.

**Appelants cassés par le renommage des dialogues** (à corriger dans le lot des vues) :

| Fichier | Ancien appel | Nouvel appel |
|---|---|---|
| `ui/views/campaigns_view.py` | attributs lus par `delete_campaign_or_order` : `campaigns_data`, `filtered_campaigns_data`, `mat_tbl`, `container` | gardent leur nom (la vue est traitée, mais les dialogues les lisent) |
| tout appelant de `ui.dialogs.motifs_dialog` | `charger_motifs_categories`, `sauvegarder_motifs_categories`, `ajouter_ou_mettre_a_jour_motif_categorie`, `editer_motifs_categories_dialog`, `DEFAULT_MOTIFS_CATEGORIES`, `MODELES_MOTIFS_PREDEFINIS` | `load_reasons_categories`, `save_reasons_categories`, `add_or_update_reason_category`, `edit_reasons_categories_dialog`, `DEFAULT_REASONS`, `REASON_PRESETS` (module `ui.dialogs.reasons_dialog`) |

**Dépendances en attente** : `REASONS_FILE` est à déplacer dans `core/utils/filenames.py` ; `ask_file_path` doit accepter `mode` et `default_name` (à vérifier dans `messages.py`) ; `ask_text` utilise le paramètre `default_value` (vérifié) ; `OrderFormPdfExporter.export_order_forms` génère ses propres références structurées, différentes de celles enregistrées dans les commandes (le rapprochement des paiements en dépend) : à corriger en lui passant les références en paramètre. Attention à l'alignement des lignes : `pandas.read_csv` consomme toujours la première ligne comme en-tête, alors que `_read_recipients` de `campaign_dialogs.py` ne l'ignore que si elle ressemble à un en-tête.

**Reste à faire, dans cet ordre** :

1. Dialogues : terminés. Vérifier avec la commande de contrôle qu'aucun ancien nom ne subsiste dans `ui/dialogs`. Si `ui/dialogs/__init__.py` importe encore `assign_category_dialog` ou `manage_categories_dialog`, l'ajouter au chat pour le corriger.
2. Vues : terminées. Vérifier avec la commande de contrôle qu'aucun ancien nom ne subsiste dans `ui/views`.
3. Migration `core.storage` vers `core.managers` : terminée. `core/storage/` et `core/modules/` sont supprimés (`git rm`).
4. Éclatement et suppression de `core/utils/helpers.py` : terminé (`git rm`).
5. Tests restants à aligner : aucun (suite 20).
6. Fin du chantier : pytest complet, `PLAN_NETTOYAGE.md`, `CONVENTIONS.md`.

**Commande de contrôle** (à utiliser plutôt que `grep -r`, qui fouille aussi `.cache` quand on lance depuis le dossier personnel) :
`git grep -lE "EcheanceLegale|EcritureComptable|MembreASBL|SessionComptoir|TicketVente|AssembleeGenerale|ResolutionAG|ExerciseManager|core\.storage|core\.modules|afficher_message_asbel|demander_fichier_asbel|check_exercise_or_prompt" -- '*.py'`
