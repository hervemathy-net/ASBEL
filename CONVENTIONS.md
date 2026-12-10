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
│   ├── managers/          # 13 Managers Métier (Session, Conteneur, PCMN, PDF...)
│   ├── models/            # 8 Modèles de données typés (Decimal, Dataclasses)
│   ├── regulatory/        # Nomenclature PCMN légale JSON (AR/CSA)
│   └── utils/             # Validateurs, noms des fichiers de données, montants (money), lecture et écriture JSON (session_files)
├── ui/                    # Interface Graphique (PySide6 / PyQt6)
│   ├── components/        # Tableaux Material, Grilles réactives, Carte KPI
│   ├── dialogs/           # Sub-dialogues d'encodage et fenêtres modales
│   ├── managers/          # 13 Managers Graphiques (Thème, Icones, Formulaires...)
│   ├── styles/            # Moteur de thèmes QSS (Clair, Sombre, Haute Lisibilité)
│   └── views/             # 10 Vues principales (Livre-Journal, Membres, AG...)
└── assets/                # Ressources embarquées (Polices TTF, Icônes Lucide SVG, i18n .qm)
```

---

## 3. Conventions de Code Python
1. **Types Monétaires** : Tout calcul financier, solde, recette ou dépense DOIT utiliser le type `decimal.Decimal` quantizé à 2 décimales (`ROUND_HALF_UP`). Aucun calcul flottant direct. Pour convertir une valeur (nombre, texte ou `None`) en montant, utiliser `to_money` (`core/utils/money.py`) : ne jamais réécrire de copie locale.
2. **Propriétés & Setters** : Chaque `@property` sur un modèle de données DOIT être accompagnée de son setter `@<property_name>.setter` sécurisé contre les erreurs de conversion.
3. **Interdiction du caractère `&`** : Ne JAMAIS utiliser le caractère `&` dans les libellés de l'interface GUI (remplacé par "et" en FR, "en" en NL, "und" en DE, "and" en EN) pour éviter les bogues de mnémoniques Qt.
4. **Absence d'Émojis Texte** : Aucun émoji texte brut (ex. `➕`, `💾`, `✏️`) ne doit figurer dans les boutons ou dialogues. Utiliser exclusivement la bibliothèque vectorielle Lucide SVG HD via `get_hd_action_icon()`.
5. **Gestion de la Compatibilité Qt** : Les imports Qt doivent passer par `ui/qt_compat.py` avec repli gracieux si PySide6/PyQt6 est absent.
6. **Lecture et écriture JSON** : les fichiers de la session passent par `read_session_json` et `write_session_json`, et un fichier situé à un chemin quelconque par `read_json_file(path, default)` (tous dans `core/utils/session_files.py`). Les noms de fichiers viennent de `core/utils/filenames.py`. Aucune fonction `_read_json` locale.

---

## 4. Règle d'Internationalisation (I18n)
- Toutes les chaînes de l'interface doivent faire appel au gestionnaire `I18nManager.tr("cle")`.
- L'acronyme officiel de l'association doit s'adapter automatiquement à la langue :
  - **FR** : ASBL (*Association sans but lucratif*)
  - **NL** : VZW (*Vereniging zonder winstoogmerk*)
  - **DE** : WBO (*Vereinigung ohne Gewinnzweck*)
  - **EN** : NPO (*Non-profit Organization*)
