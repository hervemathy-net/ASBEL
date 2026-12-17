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

### 3.1 Un objet, un chemin d'import
- **Symptôme** : `ask_confirmation` existe dans `ui/dialogs/messages.py` et comme relais dans `NotificationManager` (aucun appelant des relais vu pour `ask_confirmation`). `ui/dialogs/__init__.py` réexporte des noms de `messages.py` (second chemin d'import). `ui/dialogs/payment_dialogs.py` importe `show_message` sans l'utiliser (`noqa: F401`). `get_icon_paths` (`ui/utils/assets.py`) n'est appelée que dans ce module, et son nom est très proche de `get_icon_path` et `get_qicon`.
- **Décision** : garder `get_icon` (fonction du module `ui/managers/icons.py`, citée au §8) en plus de `IconManager.get_icon`, car elle est utilisée partout.
- **Piste de correction** : `grep` de `NotificationManager` et de `from ui.dialogs import`, supprimer les relais sans appelant et les réexports de `ui/dialogs/__init__.py` (en corrigeant les imports), retirer l'import mort de `payment_dialogs.py`, renommer `get_icon_paths` en `_find_icon_files`, mettre à jour les tests.

### 3.2 Compatibilité résiduelle dans `ResponsiveGrid`
- **Symptôme** : `ResponsiveGrid.__init__` accepte un `QWidget` en 2e position comme parent (« Compatibility: the views call ResponsiveGrid(items, container) »), ce qui contredit le §6 (aucun alias de compatibilité).
- **Piste de correction** : corriger les appels dans les vues (`parent=` nommé) et simplifier la signature.

### 3.3 Méthodes `get_widget` possiblement inutiles
- **Symptôme** : `MaterialTable`, `StatCard`, `TableManager` et `SidebarManager` exposent `get_widget(self, parent=None)`.
- **Piste de correction** : si elles retournent simplement `self` ou leur argument, supprimer la méthode et ses appels.

### 3.4 Année codée en dur dans `MainWindow`
- **Symptôme** : `self.active_year = 2026` dans `ui/views/main_window.py`.
- **Piste de correction** : initialiser avec `None` (aucun exercice ouvert) ou l'année courante, et vérifier que les vues gèrent ce cas.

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

