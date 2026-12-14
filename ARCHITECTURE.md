# 🏗️ Architecture du Projet ASB€L (v0.7.73)

## 📌 Principes Fondamentaux

1. **Séparation des couches (Core vs UI)** : Le module `core` ne contient aucune dépendance vers des composants graphiques (PySide6/PyQt6). Toute l'interface utilisateur réside exclusivement dans `ui/`.
2. **Single Responsibility Principle (SRP)** : Chaque fichier a une responsabilité unique et clairement identifiée.
3. **Persistance Autonome (.asbel)** : L'ensemble des données d'un exercice comptable est stocké dans un conteneur `.asbel` (archive ZIP compressée), accompagné d'un contrôle d'intégrité SHA-256. Aucune donnée ne quitte l'ordinateur.
4. **Types monétaires** : tout calcul financier utilise `decimal.Decimal` quantizé à 2 décimales (`ROUND_HALF_UP`). La conversion d'une valeur en montant passe par `to_money`, `to_decimal` et `quantize_money` (`core/utils/money.py`).
5. **Interface sans émoji** : aucun émoji texte dans l'interface. Les icônes sont des SVG vectoriels Lucide (`assets/icons/lucide/`), obtenus via `get_hd_action_icon()`.

---

## 📐 Organisation Modulaire

```text
asbel/
├── main.py                    # Point d'entrée de l'application et runner de tests (--test)
├── README.md                  # Documentation utilisateur et guide de démarrage (anglais)
├── README.fr.md               # Idem en français
├── README.nl.md               # Idem en néerlandais
├── README.de.md               # Idem en allemand
├── ARCHITECTURE.md            # Manuel d'architecture technique
├── CONVENTIONS.md             # Conventions de code, i18n et règles métier
├── assets/                    # Ressources embarquées
│   ├── fonts/                 # Polices TTF/OTF : Andika (interface) et Hack (chasse fixe), avec leurs licences (OFL.txt, LICENSE.md)
│   ├── icons/                 # Icônes de contrôles (cases, flèches) et bibliothèque Lucide SVG (licence dans lucide/LICENSE)
│   ├── i18n/                  # Traductions Qt (.qm) FR / NL / DE / EN
│   └── models/                # Schémas explicatifs des modèles de bons de commande
├── core/                      # Moteur métier (Hors-GUI)
│   ├── calculators/           # Calculateurs légaux belges (TVA, IPM, Volontaires, Amortissements)
│   ├── managers/              # Managers métier (session, conteneur .asbel, configuration, PCMN, PDF, bons de commande, i18n, gouvernance...)
│   ├── models/                # Modèles de données typés (dataclasses, Decimal)
│   ├── regulatory/            # Nomenclature PCMN légale (JSON)
│   ├── sepa/                  # Générateur de payload et QR Code EPC-SEPA
│   └── utils/                 # Validateurs (CBE, IBAN, Comm. structurée, NRN), noms des fichiers de données, métadonnées de l'organisation, références structurées, conversion des montants en Decimal (money), lecture et écriture JSON (session_files)
├── ui/                        # Interface Utilisateur (PySide6 / PyQt6, via ui/qt_compat.py)
│   ├── components/            # Composants réutilisables (MaterialTable, ResponsiveGrid, StatCard, StatusBadge)
│   ├── dialogs/               # Boîtes de dialogue, assistant de reprise et pop-ups sur mesure
│   ├── managers/              # Managers graphiques (thème, icônes, tableaux, formulaires, aide, raccourcis...)
│   ├── styles/                # Feuille de style QSS centralisée (Thèmes Clair, Sombre, Contraste)
│   ├── utils/                 # Chargement des polices, icônes et autres ressources d'interface
│   └── views/                 # Les 10 vues principales de l'application
└── tests/                     # Suite de tests automatisés modulaires
    ├── unit/                  # Tests unitaires ciblés par composant
    ├── integration/           # Tests d'intégration (Conteneurs, UI)
    └── static/                # Contrôle de syntaxe AST et présence des ressources
```

---

## 🔤 Polices de caractères

Deux polices sont embarquées dans `assets/fonts/` :

| Rôle | Famille | Usage |
| :--- | :--- | :--- |
| `main` | **Andika** | Police de toute l'interface |
| `monospace` | **Hack** | Texte à chasse fixe : empreintes SHA-256, contenu brut des pièces (.txt, .json, .csv) |

Licences : Andika est sous SIL Open Font License 1.1 (`assets/fonts/OFL.txt`). Hack est sous licence MIT, avec la licence Bitstream Vera pour les glyphes dont elle dérive (`assets/fonts/LICENSE.md`). Les icônes Lucide sont sous licence ISC, et MIT pour celles dérivées de Feather (`assets/icons/lucide/LICENSE`). Ces fichiers doivent rester présents à côté des ressources, car les licences imposent de les redistribuer avec elles.

Aucune police emoji n'est utilisée. Si un fichier de ce type subsiste dans `assets/fonts/`, il doit être supprimé.

### Ordre d'initialisation (voir `main.py`)

1. `load_custom_fonts(app, font_scale)` (`ui/utils/assets.py`) enregistre les fichiers auprès de Qt via `QFontDatabase`. Elle résout ensuite le **nom réel** de chaque famille, car celui déclaré dans le fichier peut différer du nom attendu. Elle affiche enfin un diagnostic dans le terminal, avec des lignes `[ASBEL fonts]`.
2. `ThemeManager.get_theme_qss(...)` génère la feuille de style avec `font-family: "<famille résolue>"`. Il faut un nom de famille unique entre guillemets : une liste du type `'Andika', sans-serif` est lue par Qt comme un nom inexistant. Cette méthode appelle aussi `reapply_app_font()` pour réaffirmer la famille sur `QApplication`.
3. `app.setStyleSheet(...)` applique la feuille de style.

Les polices doivent toujours être chargées **avant** la génération de la feuille de style.

### Utiliser la police à chasse fixe

Dans un widget, il suffit de lui donner l'un des noms d'objet suivants. La règle QSS correspondante applique Hack :

- `QLabel#monoLabel`
- `QLineEdit#monoField`
- `QTextEdit#monoText` et `QPlainTextEdit#monoText`

Dans du HTML affiché par un `QLabel`, utiliser `ThemeManager.get_mono_font_family()`.

### Résolution de problèmes

- Une ligne `[ASBEL fonts] main: Andika (OK, Qt really uses this family)` signifie que le chargement est correct.
- Le diagnostic `diagnose_widget_font(widget, label)` affiche la famille demandée et la famille réellement utilisée par Qt pour un widget affiché.
- Si l'interface garde malgré tout une autre police, chercher un `setStyleSheet(...)` ou un `setFont(...)` appelé plus tard sur la fenêtre principale ou sur des widgets (vue des paramètres, changement de thème ou d'échelle de police).
