# 🏗️ Architecture du Projet ASB€L (v0.7.53)

## 📌 Principes Fondamentaux

1. **Séparation des couches (Core vs UI)** : Le module `core` ne contient aucune dépendance vers des composants graphiques (PySide6/PyQt6). Toute l'interface utilisateur réside exclusivement dans `ui/`.
2. **Single Responsibility Principle (SRP)** : Chaque fichier a une responsabilité unique et clairement identifiée.
3. **Persistance Autonome (.asbel)** : L'ensemble des données d'un exercice comptable est stocké de manière chiffrée/compressée au format zip conteneur `.asbel`.

---

## 📐 Organisation Modulaire

```text
asbel/
├── main.py                    # Point d'entrée de l'application et runner de tests
├── README.md                  # Documentation utilisateur et guide de démarrage
├── ARCHITECTURE.md            # Manuel d'architecture technique
├── assets/                    # Polices de caractères TTF et icônes
├── core/                      # Moteur métier (Hors-GUI)
│   ├── calculators/           # Calculateurs légaux belges (TVA, IPM, Volontaires, Amortissements)
│   ├── sepa/                  # Générateur de payload QR EPC-SEPA
│   ├── storage/               # Gestion des répertoires temporaires et archives .asbel
│   └── utils/                 # Validateurs (BCE, IBAN, Comm. structurée, NRN) et Formatters
├── ui/                        # Interface Utilisateur (PySide6 / PyQt6)
│   ├── components/            # Composants réutilisables (Tableau Material, Grille réactive, StatCards)
│   ├── dialogs/               # Boîtes de dialogue, Assistant de reprise et Pop-ups sur mesure
│   ├── styles/                # Feuille de style QSS centralisée (Thèmes Clair, Sombre, Contraste)
│   ├── utils/                 # Chargement des ressources d'interface et icônes
│   └── views/                 # Les 9 vues principales de l'application
└── tests/                     # Suite de tests automatisés modulaires
    ├── unit/                  # Tests unitaires ciblés par composant
    ├── integration/           # Tests d'intégration (Conteneurs, UI)
    └── static/                # Contrôle de syntaxe AST et présence des ressources
```
