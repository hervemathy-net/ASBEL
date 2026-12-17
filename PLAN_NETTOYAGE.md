# PLAN_NETTOYAGE.md — Plan de Correctifs, Risques de Blocage et Optimisations ASB€L

Ce document recense l'intégralité des anomalies, risques de blocage d'interface (UI thread), fuites mémoire et incohérences d'architecture identifiés, classés du plus critique au moins critique ainsi que les améliorations possibles.

## 0. RÈGLES DE MISE À JOUR (À CONSERVER EN PERMANENCE EN TÊTE DE FICHIER)

Ce fichier recense l'état d'avancement du projet. Mets-le à jour uniquement lorsqu'une tâche complète est terminée et validée (pour éviter le bruit dans Git) :

1. **Nettoyage :** Supprime immédiatement de cette liste toute tâche ou correction entièrement réalisée et fonctionnelle.
2. **Amélioration continue ciblée :** En parcourant le code, évalue s'il est pertinent de refactoriser, simplifier, supprimer du code mort ou optimiser l'existant pour mieux servir les objectifs définis dans `CONVENTIONS.md`.
3. **Prévention de la dérive (Anti-Scope Creep) :** N'ajoute de nouvelles tâches ou idées que si elles apportent une valeur directe et mesurable aux objectifs actuels des modules. Évite la sur-ingénierie, les optimisations prématurées ou les fonctionnalités secondaires non demandées.
4. **Format des ajouts :** Toute nouvelle entrée ajoutée ici doit être concise, actionnable et justifiée par un besoin réel constaté dans le code. Reformule éventuellement le contenu déjà présent.


---

## 🟡 Priorité 3 : DOUBLONS ET VESTIGES (CONVENTIONS §6 ET §8)

### 3.4 Année codée en dur dans `MainWindow`
- **Symptôme** : `MainWindow.active_year` vaut `None` sans exercice ouvert (corrigé dans `main_window.py` et `documents_archive_view.py`), mais d'autres lectures gardent un repli `2026` : `getattr(main_win, "active_year", 2026)` dans `ui/dialogs/fiscal_year_wizard.py:190`, `_active_year()` dans `ui/dialogs/legal_dialogs.py` et `ui/views/regulatory_tools_view.py`, et les paramètres `active_year: int = 2026` de `core/managers/legal_calendar.py` (`LegalCalendarManager`) et de `is_deadline_overdue` (`legal_dialogs.py`).
- **Piste de correction** : vérifier que ces appelants gèrent `None` (garde `require_fiscal_year` ou année courante) et retirer les valeurs par défaut en dur, en rendant `active_year` obligatoire dans `LegalCalendarManager` (adapter `tests/unit/test_legal_calendar.py`).

---

## 🟢 Priorité 4 : CONFORMITÉ AUX CONVENTIONS

### 4.1 Docstrings en anglais (§5.9)
- **Symptôme** : `TableManager` a une docstring en français. D'autres managers sont peut-être dans le même cas.
- **Piste de correction** : les traduire en anglais (résumé, puis `Args` et `Returns` si utile) et chercher les autres cas (`grep -rn "Gestionnaire" core ui`).

### 4.2 `print` résiduels
- **Symptôme** : `print` dans `ui/dialogs/messages.py:90` et dans `ui/utils/assets.py` (lignes 41 et 49, diagnostic des polices).
- **Piste de correction** : les remplacer par `SessionManager.get_logger()` (message en anglais), sauf si la sortie console est voulue (repli sans fenêtre).

### 4.3 Style de tests homogène
- **Symptôme** : `tests/unit/test_shortcut_manager.py` utilise `unittest` alors que le reste de la suite utilise `pytest`.
- **Piste de correction** : le convertir en fonctions `pytest` (priorité faible).

---

## 📘 Priorité 6 : DOCUMENTATION (README MULTILINGUE)

### 6.1 Réécrire `README.md` et le traduire en 4 langues
- **Symptôme** : `README.md` est très ancien : architecture dépassée (`core/storage/`, 9 vues), lancement des tests par `python main.py --test` (remplacé par `QT_QPA_PLATFORM=offscreen uv run pytest`), nombre de tests faux, police Noto Emoji citée, aucun crédit pour les polices et les icônes.
- **Piste de correction** : un README par langue (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) avec, en tête de chaque fichier, une ligne de liens pour passer d'une langue à l'autre. Reprendre l'architecture du chapitre 2 de `CONVENTIONS.md` et les modules actuels.
- **Crédits à ajouter** : polices Hack et Andika, icônes Lucide, avec un lien vers leur fichier de licence déjà présent dans le dépôt.
- **Avancement** : les 4 README sont rédigés (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) et `pyproject.toml` déclare `requires-python = ">=3.10"` (les README l'indiquent, avec Python 3.15 comme version de développement). La relecture NL et DE est jugée acceptée. Reste à faire : retirer ou compléter la mention des exécutables GitHub Actions une fois la compilation en place. Supprimer ensuite cette tâche.

