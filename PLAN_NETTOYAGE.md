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
  - Le contenu du PDF du procès-verbal (`GovernanceManager.generate_pv_pdf` : résolutions « Décision AG » / « Approuvée », lieu « Siège Social »), du bilan de clôture des campagnes, de la feuille de caisse et du détail des tickets, ainsi que le message renvoyé par `OrderFormPdfExporter`.
  - Les valeurs par défaut « Participant 1 », « Souscription Événement », « Bar / Buvette » et « Votre ASBL », le nom des articles du catalogue du comptoir, les valeurs par défaut de `meta.json` (« Votre Nano-ASBL », « Exercice comptable AAAA ») et le nom de fichier proposé « exercice_AAAA.asbel ».
- **Limite du contrôle de longueur des boutons** : `tests/unit/test_factory.py` ne voit que les clés passées directement à `create_button`, pas celles passées par variable (la règle elle-même figure au chapitre 4 de `CONVENTIONS.md`).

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

## 📘 Priorité 8 : DOCUMENTATION (README MULTILINGUE)

### 8.1 Réécrire `README.md` et le traduire en 4 langues
- **Symptôme** : `README.md` est très ancien : architecture dépassée (`core/storage/`, 9 vues), lancement des tests par `python main.py --test` (remplacé par `QT_QPA_PLATFORM=offscreen uv run pytest`), nombre de tests faux, police Noto Emoji citée, aucun crédit pour les polices et les icônes.
- **Piste de correction** : un README par langue (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) avec, en tête de chaque fichier, une ligne de liens pour passer d'une langue à l'autre. Reprendre l'architecture du chapitre 2 de `CONVENTIONS.md` et les modules actuels.
- **Crédits à ajouter** : polices Hack et Andika, icônes Lucide, avec un lien vers leur fichier de licence déjà présent dans le dépôt.
- **Avancement** : les 4 README sont rédigés (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) et `pyproject.toml` déclare `requires-python = ">=3.10"` (les README l'indiquent, avec Python 3.15 comme version de développement). La relecture NL et DE est jugée acceptée. Reste à faire : retirer ou compléter la mention des exécutables GitHub Actions une fois la compilation en place. Supprimer ensuite cette tâche.
