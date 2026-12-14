# PLAN_NETTOYAGE.md — Plan de Correctifs, Risques de Blocage et Optimisations ASB€L

Ce document recense l'intégralité des anomalies, risques de blocage d'interface (UI thread), fuites mémoire et incohérences d'architecture identifiés dans la version v0.7.73, classés du plus critique au moins critique ainsi que les améliorations possibles.

## 0. RÈGLES DE MISE À JOUR (À CONSERVER EN PERMANENCE EN TÊTE DE FICHIER)

Ce fichier recense l'état d'avancement du projet. Mets-le à jour uniquement lorsqu'une tâche complète est terminée et validée (pour éviter le bruit dans Git) :

1. **Nettoyage :** Supprime immédiatement de cette liste toute tâche ou correction entièrement réalisée et fonctionnelle.
2. **Amélioration continue ciblée :** En parcourant le code, évalue s'il est pertinent de refactoriser, simplifier, supprimer du code mort ou optimiser l'existant pour mieux servir les objectifs définis dans `CONVENTIONS.md`.
3. **Prévention de la dérive (Anti-Scope Creep) :** N'ajoute de nouvelles tâches ou idées que si elles apportent une valeur directe et mesurable aux objectifs actuels des modules. Évite la sur-ingénierie, les optimisations prématurées ou les fonctionnalités secondaires non demandées.
4. **Format des ajouts :** Toute nouvelle entrée ajoutée ici doit être concise, actionnable et justifiée par un besoin réel constaté dans le code. Reformule éventuellement le contenu déjà présent.

## 🌐 Priorité 4 : DÉPLOIEMENT TRADUCTION MULTILINGUE (FR / NL / DE / EN)

### 4.1 Textes encore en français
- **État** : toutes les vues et tous les dialogues passent par `I18nManager.tr()`, le contrôle par `grep` des textes en dur de `ui/` est terminé et le chapitre 4 de `CONVENTIONS.md` est à jour. Les clés NL et DE n'ont pas été relues par un locuteur de ces langues (relecture jugée acceptée).
- **Reste en français** (hors messages de journalisation, volontairement en français) :
  - `TableManager.format_status_item` ne colore pas encore selon `status_type`.
  - Le titre et la date de la prochaine échéance du tableau de bord viennent de `LegalCalendarManager` : à traduire avec le calendrier légal.
  - Le contenu du PDF du procès-verbal (`GovernanceManager.generate_pv_pdf` : résolutions « Décision AG » / « Approuvée », lieu « Siège Social »), du bilan de clôture des campagnes, de la feuille de caisse et du détail des tickets, ainsi que le message renvoyé par `OrderFormPdfExporter`.
  - Les valeurs par défaut « Participant 1 », « Souscription Événement », « Bar / Buvette », « Votre ASBL », « Administration » et « À réaliser », le nom des articles du catalogue du comptoir, les valeurs par défaut de `meta.json` (« Votre Nano-ASBL », « Exercice comptable AAAA ») et le nom de fichier proposé « exercice_AAAA.asbel ».
- **Limite du contrôle de longueur des boutons** : `tests/unit/test_factory.py` ne voit que les clés passées directement à `create_button`, pas celles passées par variable (la règle elle-même figure au chapitre 4 de `CONVENTIONS.md`).

### 4.2 Codes indépendants de la langue pour les valeurs stockées
- **Symptôme** : quelques valeurs des fichiers de l'exercice restent des textes français, comparés tels quels dans le code ou imprimés tels quels. Les statuts de cotisation, de commande et de ticket, le mode d'encaissement, la qualité des membres, la nature et le statut des actes de gouvernance, les catégories de documents par défaut et le compte `bank` / `cash` du livre-journal sont déjà des codes, traduits à l'affichage par les fonctions `get_*_label` des dialogues (qui laissent passer les valeurs inconnues).
- **Piste de correction** : stocker un code stable (`"paid"`, `"pending"`, `"not_applicable"`...) dans le fichier et dans les comparaisons, et traduire à l'affichage par une clé `I18nManager.tr()`. Aucune lecture de repli : les anciens conteneurs ne sont plus pris en charge (chapitre 6 de `CONVENTIONS.md`). Un domaine par lot, avec test unitaire du modèle ou du manager à chaque fois.
- **Reste à faire** :
  1. Compte du livre-journal : `PdfReportManager` (`core/managers/pdf_report.py`) imprime `entry.account` tel quel (« bank » / « cash » dans le PDF du journal) et la fiche détaillée d'écriture (`detail_dialogs.py`) affiche la valeur brute. Utiliser `I18nManager.tr("bank")` / `tr("cash")` dans le `core` et `get_account_label` côté interface.
  2. Gouvernance : le champ `registry_status` de `GeneralAssembly` et le `status` des résolutions, imprimés dans le PV, sont encore stockés en français.
  3. Valeurs encore stockées et affichées en français : le format de date « JJ/MM/AAAA » des modèles d'import, les motifs par défaut `DEFAULT_REASONS`, les modèles de motifs `REASON_PRESETS`, les noms de banques des modèles d'import, l'échéance créée au départ d'un membre et les échéances du calendrier légal (titre, destinataire, statut, mois et date). Les catégories de documents ajoutées par l'utilisateur restent stockées telles que saisies.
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
