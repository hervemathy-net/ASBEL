# PLAN_NETTOYAGE.md — Plan de Correctifs, Risques de Blocage et Optimisations ASB€L

Ce document recense l'intégralité des anomalies, risques de blocage d'interface (UI thread), fuites mémoire et incohérences d'architecture identifiés, classés du plus critique au moins critique ainsi que les améliorations possibles.

## 0. RÈGLES DE MISE À JOUR (À CONSERVER EN PERMANENCE EN TÊTE DE FICHIER)

Ce fichier recense l'état d'avancement du projet. Mets-le à jour uniquement lorsqu'une tâche complète est terminée et validée (pour éviter le bruit dans Git) :

1. **Nettoyage :** Supprime immédiatement de cette liste toute tâche ou correction entièrement réalisée et fonctionnelle.
2. **Amélioration continue ciblée :** En parcourant le code, évalue s'il est pertinent de refactoriser, simplifier, supprimer du code mort ou optimiser l'existant pour mieux servir les objectifs définis dans `CONVENTIONS.md`.
3. **Prévention de la dérive (Anti-Scope Creep) :** N'ajoute de nouvelles tâches ou idées que si elles apportent une valeur directe et mesurable aux objectifs actuels des modules. Évite la sur-ingénierie, les optimisations prématurées ou les fonctionnalités secondaires non demandées.
4. **Format des ajouts :** Toute nouvelle entrée ajoutée ici doit être concise, actionnable et justifiée par un besoin réel constaté dans le code. Reformule éventuellement le contenu déjà présent.


---

## 🔴 Priorité 1 : ROBUSTESSE ET INTÉGRITÉ DES DONNÉES (AVANT PRODUCTION)

### 1.1 Écriture atomique et sauvegarde des JSON
- **Symptôme** : à vérifier dans `write_session_json` (`core/utils/session_files.py`) : une coupure pendant l'écriture peut laisser un JSON tronqué.
- **Piste de correction** : écrire dans un fichier temporaire du même dossier puis `os.replace`. Confirmer qu'une copie `.bak` est faite avant d'écraser le conteneur `.asbel`, et définir le comportement si le conteneur est corrompu (`validate_container_integrity` : message traduit, pas de plantage).

### 1.2 Version du format de données
- **Symptôme** : les anciens conteneurs ne sont plus lus (CONVENTIONS §6), mais `meta.json` ne porte pas de numéro de version du format, donc un conteneur d'une autre version ne peut pas être refusé proprement.
- **Piste de correction** : ajouter une clé `format_version` dans `meta.json` (constante dans `core/utils/filenames.py` ou `core/managers/container.py`) et refuser avec un message traduit un conteneur de version inconnue.

### 1.3 Confidentialité du répertoire de session
- **Symptôme** : le répertoire de session contient les données en clair.
- **Piste de correction** : vérifier qu'il est créé en mode `0700`, et nettoyé au lancement suivant après un plantage (`SessionManager.cleanup`).

### 1.4 Gestion globale des erreurs
- **Symptôme** : `main.py` n'intercepte que l'erreur fatale au démarrage (message en dur en français sur `stderr`). Une exception dans un slot Qt peut fermer l'application sans trace utile.
- **Piste de correction** : installer un `sys.excepthook` qui écrit dans `SESSION_LOG_FILE` (en anglais) et affiche un message traduit via `I18nManager.tr()`.

---

## 🟠 Priorité 2 : OUTILLAGE DE CONTRÔLE

### 2.1 Installer `ruff` et `pytest-cov` comme dépendances de développement
- **Symptôme** : `uv run ruff check` échoue (`ruff` absent) et `pytest --cov` est refusé (`pytest-cov` absent), donc ni lint ni couverture ne sont mesurés.
- **Piste de correction** : `uv add --dev ruff pytest-cov`, puis lancer `uv run ruff check . --select F,E9,B,SIM,PLR0912,PLR0915` et `QT_QPA_PLATFORM=offscreen uv run pytest --cov=core --cov=ui --cov-report=term-missing`. Corriger les alertes, puis décider quelles règles `ruff` garder dans `pyproject.toml`.

### 2.2 Importer uniquement les classes Qt utilisées dans `ui/qt_compat.py`
- **Symptôme** : `vulture` signale `QButtonGroup` et `QMenu` comme inutilisés aux lignes 32 et 112.
- **Piste de correction** : `grep` des importeurs. Si aucun module ne les importe depuis `ui.qt_compat`, retirer les deux imports (PySide6 et PyQt6).

---

## 🟡 Priorité 3 : DOUBLONS ET VESTIGES (CONVENTIONS §6 ET §8)

### 3.1 Un objet, un chemin d'import
- **Symptôme** : `ask_confirmation` existe dans `ui/dialogs/messages.py` et dans `NotificationManager`. `show_message` fait peut-être double emploi avec lui. `get_icon` existe comme méthode de `IconManager` et comme fonction de `ui/managers/icons.py`. `get_icon_paths`, `get_icon_path` et `get_qicon` (`ui/utils/assets.py`) ont des noms très proches.
- **Piste de correction** : `grep` des appelants, garder un seul chemin par fonction, supprimer les fonctions sans appelant, mettre à jour les imports et les tests.

### 3.2 Compatibilité résiduelle dans `ResponsiveGrid`
- **Symptôme** : `ResponsiveGrid.__init__` accepte un `QWidget` en 2e position comme parent (« Compatibility: the views call ResponsiveGrid(items, container) »), ce qui contredit le §6 (aucun alias de compatibilité).
- **Piste de correction** : corriger les appels dans les vues (`parent=` nommé) et simplifier la signature.

### 3.3 Méthodes `get_widget` possiblement inutiles
- **Symptôme** : `MaterialTable`, `StatCard`, `TableManager` et `SidebarManager` exposent `get_widget(self, parent=None)`.
- **Piste de correction** : si elles retournent simplement `self` ou leur argument, supprimer la méthode et ses appels.

### 3.4 Année codée en dur dans `MainWindow`
- **Symptôme** : `self.active_year = 2026` dans `ui/views/main_window.py`.
- **Piste de correction** : initialiser avec `None` (aucun exercice ouvert) ou l'année courante, et vérifier que les vues gèrent ce cas.

### 3.5 Mode test intégré à `main.py`
- **Symptôme** : `main.py` lance la suite de tests quand l'interface est indisponible (messages en dur en français), alors que les tests se lancent par `QT_QPA_PLATFORM=offscreen uv run pytest`.
- **Piste de correction** : supprimer ce repli et afficher une erreur claire si Qt est introuvable. Retirer aussi `print` de l'affichage fatal si le journal suffit.

---

## 🟢 Priorité 4 : CONFORMITÉ AUX CONVENTIONS

### 4.1 Docstrings en anglais (§5.9)
- **Symptôme** : `TableManager` a une docstring en français. D'autres managers sont peut-être dans le même cas.
- **Piste de correction** : les traduire en anglais (résumé, puis `Args` et `Returns` si utile) et chercher les autres cas (`grep -rn "Gestionnaire" core ui`).

### 4.2 `print` résiduels
- **Symptôme** : `print` dans `ui/dialogs/messages.py:90` et dans `ui/utils/assets.py` (lignes 41 et 49, diagnostic des polices). Ceux de `main.py` sont traités en 1.4 et 3.5.
- **Piste de correction** : les remplacer par `SessionManager.get_logger()` (message en anglais), sauf si la sortie console est voulue (repli sans fenêtre).

### 4.3 Style de tests homogène
- **Symptôme** : `tests/unit/test_shortcut_manager.py` utilise `unittest` alors que le reste de la suite utilise `pytest`.
- **Piste de correction** : le convertir en fonctions `pytest` (priorité faible).

---

## 🔵 Priorité 5 : VALIDATION HORS CODE AVANT DIFFUSION

### 5.1 Tests en situation réelle
- **À faire** : valider TVA, IPM, amortissements et PCMN avec un comptable (les tests ne prouvent que la cohérence avec la lecture de la loi). Tester Windows et macOS (chemins, polices, icônes), puis le packaging (PyInstaller, AppImage ou Flatpak). Mesurer les performances avec un journal de plusieurs milliers d'écritures (`populate_table`, génération des PDF).
- **Licence** : ajouter un fichier `LICENSE` (GPLv3), les en-têtes de licence et la liste des dépendances avec leur licence (PySide6 est LGPL, PyQt6 est GPL).

---

## 📘 Priorité 6 : DOCUMENTATION (README MULTILINGUE)

### 6.1 Réécrire `README.md` et le traduire en 4 langues
- **Symptôme** : `README.md` est très ancien : architecture dépassée (`core/storage/`, 9 vues), lancement des tests par `python main.py --test` (remplacé par `QT_QPA_PLATFORM=offscreen uv run pytest`), nombre de tests faux, police Noto Emoji citée, aucun crédit pour les polices et les icônes.
- **Piste de correction** : un README par langue (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) avec, en tête de chaque fichier, une ligne de liens pour passer d'une langue à l'autre. Reprendre l'architecture du chapitre 2 de `CONVENTIONS.md` et les modules actuels.
- **Crédits à ajouter** : polices Hack et Andika, icônes Lucide, avec un lien vers leur fichier de licence déjà présent dans le dépôt.
- **Avancement** : les 4 README sont rédigés (`README.md` en anglais, `README.fr.md`, `README.nl.md`, `README.de.md`) et `pyproject.toml` déclare `requires-python = ">=3.10"` (les README l'indiquent, avec Python 3.15 comme version de développement). La relecture NL et DE est jugée acceptée. Reste à faire : retirer ou compléter la mention des exécutables GitHub Actions une fois la compilation en place. Supprimer ensuite cette tâche.

---

## 🧭 REPRISE (SECTION TEMPORAIRE : À SUPPRIMER UNE FOIS LA VALIDATION TERMINÉE)

### Ce que nous testons : campagnes, bons de commande et rapprochement des paiements

Dernier état : 363 tests verts (`QT_QPA_PLATFORM=offscreen uv run pytest`). Les tests prouvent la logique, pas le comportement dans l'interface, d'où la validation manuelle ci-dessous.

- **Retour du bon.** Double-clic sur « Bon rendu » : une quantité par produit du catalogue, total calculé en direct, statut du bon « Effectué ». Les anciennes commandes sans catalogue gardent la saisie libre du montant.
- **Modification d'une commande.** Statut du bon et statut du paiement (en attente ou effectué), « Statut commande » supprimé, liste « Campagne rattachée » alimentée par les campagnes.
- **Références.** `BC-<année>-<n>` continue d'une campagne à l'autre dans l'exercice. Le compteur de communication structurée est plafonné à 999 999.
- **Fusion nomade.** Plus de doublons : une commande est identifiée par sa communication structurée (à défaut référence, campagne et nom). Elle est mise à jour si elle existe, ajoutée sinon.
- **Rapprochement des paiements.** Critères : communication structurée, référence du bon (`BC-2026-001`), ou nom complet avec montant exact. Montant différent : statut « Montant à vérifier », montant reçu conservé. L'identifiant de l'écriture est noté dans la commande (`journal_entry_id`).
- **Clôture d'une campagne.** Bilan en vrai PDF (`core/utils/text_pdf.py`), copié dans `documents/` et rattaché aux écritures liées qui n'ont pas déjà de pièce. Il distingue encaissé, à vérifier et reste à encaisser, et une confirmation est demandée s'il reste des commandes impayées.

### À vérifier à la main demain

1. **Rapprochement avec ta ligne réelle** (`30/11/2026;…;19,00;Caprasse;;BC-2026-001;…`) : lancer « Rapprocher paiements ». La commande doit passer en « Payé (virement) » si le montant est exact.
2. **Mauvais montant avec la bonne référence.** Le statut doit être « Montant à vérifier », avec le montant reçu affiché.
3. **Si rien n'est rapproché.** Le message affiche le nombre de commandes non payées examinées et de recettes trouvées. Une valeur à 0 oriente le diagnostic : 0 recette signifie que le journal n'est pas enregistré ou que les écritures ne sont pas des recettes ; 0 commande signifie que tout est déjà payé.
4. **Clôture.** Le PDF doit s'ouvrir avec un lecteur PDF, le bilan doit apparaître comme pièce jointe des écritures rapprochées et « Voir la pièce » doit l'ouvrir.
5. **Fusion nomade.** Rejouer ton scénario : exporter, importer sur l'appareil nomade, modifier, puis fusionner dans l'ASBEL d'origine. Il ne doit plus y avoir de doublons.

### Points ouverts à me demander

- **Feuille de caisse du comptoir** (`ui/dialogs/counter_dialogs.py`) : elle écrit probablement aussi du texte brut sous extension `.pdf`. Ajoute le fichier au chat pour que je la fasse passer par `write_text_pdf`.
- **Police du PDF de clôture** : `write_text_pdf` essaie les clés `mono`, `regular`, puis une police quelconque, faute de connaître les clés de `get_pdf_fonts()`. Ajoute `core/utils/pdf_fonts.py` au chat pour cibler la bonne.
- **Ancienne méthode** `CampaignManager.reconcile_vcs_payments` : plus utilisée que par `tests/unit/test_campaign_manager.py`. Ajoute ce fichier pour que je supprime la méthode et adapte le test (règle « un seul chemin »).
- **Imports bancaires.** Les identifiants d'écriture ne sont attribués qu'au rapprochement et à la saisie manuelle. Ajoute le fichier d'import du journal pour qu'ils soient donnés dès l'import.
- **Écritures rapprochées non rattachées.** Si le lien commande/écriture manque après rapprochement, ajoute le fichier de la vue du journal, qui garde peut-être sa liste en mémoire et écrase les identifiants.
- **Clôture à rattacher a posteriori.** Un paiement rapproché après la clôture ne reçoit pas le bilan. Dis-moi si tu veux un bouton pour régénérer ou rattacher le bilan.
- **Fenêtre « Supprimer campagne »** : vérifier visuellement que les boutons ne sont plus collés (hauteur minimale ajoutée).

### Pour reprendre

Commence par la vérification 1 ci-dessus, puis dis-moi ce que tu constates : le message exact affiché, ou ce qui diffère de l'attendu. Si tout est conforme, demande-moi de traiter les points ouverts dans l'ordre : feuille de caisse, ancienne méthode `reconcile_vcs_payments`, identifiants à l'import. Quand la validation est terminée, demande-moi de supprimer cette section.
