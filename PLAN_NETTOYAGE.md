# PLAN_NETTOYAGE.md — Plan de Correctifs, Risques de Blocage et Optimisations ASB€L

Ce document recense l'intégralité des anomalies, risques de blocage d'interface (UI thread), fuites mémoire et incohérences d'architecture identifiés, classés du plus critique au moins critique ainsi que les améliorations possibles.

## 0. RÈGLES DE MISE À JOUR (À CONSERVER EN PERMANENCE EN TÊTE DE FICHIER)

Ce fichier recense l'état d'avancement du projet. Mets-le à jour uniquement lorsqu'une tâche complète est terminée et validée (pour éviter le bruit dans Git) :

1. **Nettoyage :** Supprime immédiatement de cette liste toute tâche ou correction entièrement réalisée et fonctionnelle.
2. **Amélioration continue ciblée :** En parcourant le code, évalue s'il est pertinent de refactoriser, simplifier, supprimer du code mort ou optimiser l'existant pour mieux servir les objectifs définis dans `CONVENTIONS.md`.
3. **Prévention de la dérive (Anti-Scope Creep) :** N'ajoute de nouvelles tâches ou idées que si elles apportent une valeur directe et mesurable aux objectifs actuels des modules. Évite la sur-ingénierie, les optimisations prématurées ou les fonctionnalités secondaires non demandées.
4. **Format des ajouts :** Toute nouvelle entrée ajoutée ici doit être concise, actionnable et justifiée par un besoin réel constaté dans le code. Reformule éventuellement le contenu déjà présent.


---

## 📘 Priorité 6 : DOCUMENTATION (README MULTILINGUE)

### 6.1 Réécrire `README.md` et le traduire en 4 langues
- **Symptôme** : `README.md` est très ancien : architecture dépassée (`core/storage/`, 9 vues), lancement des tests par `python main.py --test` (remplacé par `QT_QPA_PLATFORM=offscreen uv run pytest`), nombre de tests faux, police Noto Emoji citée, aucun crédit pour les polices et les icônes.
- **Piste de correction** : un README par langue (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) avec, en tête de chaque fichier, une ligne de liens pour passer d'une langue à l'autre. Reprendre l'architecture du chapitre 2 de `CONVENTIONS.md` et les modules actuels.
- **Crédits à ajouter** : polices Hack et Andika, icônes Lucide, avec un lien vers leur fichier de licence déjà présent dans le dépôt.
- **Avancement** : les 4 README sont rédigés (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) et `pyproject.toml` déclare `requires-python = ">=3.10"` (les README l'indiquent, avec Python 3.15 comme version de développement). La relecture NL et DE est jugée acceptée. Reste à faire : retirer ou compléter la mention des exécutables GitHub Actions une fois la compilation en place. Supprimer ensuite cette tâche.

---

## 📗 Priorité 7 : MANUEL UTILISATEUR

### 7.1 Terminer le manuel utilisateur multilingue
- **État** : chaîne de build (`tools/build_manual.py`), manuel français sans images et bouton « Manuel utilisateur » de l'aide sont en place (règles : chapitre 10 de `CONVENTIONS.md`).
- **Reste à faire** :
  1. Script `tools/generate_screenshots.py` écrit (isolation de `config.json` et de la session, données factices pour le journal, les membres, les campagnes, le comptoir, les immobilisations et la gouvernance, 10 modules et les fenêtres de tous les modules sauf les fichiers nomades). Reste à contrôler les captures (colonnes vides, fenêtres manquantes), puis à committer les images des 4 langues.
  2. Images insérées dans `user_manual.fr.md` (42 images, chemins `images/fr/<nom>.png`) et captures des 4 langues générées. Reste à contrôler que chaque image correspond à sa légende (HTML et PDF), puis à committer les images des 4 langues.
  3. Manuels `nl`, `de` et `en` rédigés à partir du français et test de cohérence `tests/unit/test_user_manual.py` écrits. Reste à lancer `tools/build_manual.py`, à relire les traductions (NL et DE surtout) et à committer les HTML et PDF des 4 langues.
  5. Générer aussi les PDF (`sudo dnf install weasyprint`, puis `tools/build_manual.py`), les committer, et contrôler leur rendu (images, tableaux, polices, logo de la page de garde). Les polices Andika et Hack sont embarquées par `@font-face` dans `docs/manual/fonts.css`, pour les PDF seulement : vérifier leur rendu. Les HTML et les PDF utilisent des captures réduites à 256 couleurs (les HTML avec les polices du lecteur et le sommaire en barre latérale) : vérifier leur taille et leur lisibilité. Le PDF français reste à 2,6 Mo malgré cette réduction, sans doute parce que WeasyPrint ré-encode les images en RGB : pour le réduire, redimensionner les captures à environ 1000 px de large ou les passer en JPEG dans `tools/build_manual.py`, au prix d'un texte un peu moins net.
  6. Manuel mentionné dans les 4 README (section « Manuel utilisateur »). Une fois les contrôles ci-dessus faits et les fichiers générés committés, supprimer cette tâche.

