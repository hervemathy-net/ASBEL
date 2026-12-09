# 🇧🇪 ASB€L — Comptabilité et Gestion simplifiée des Nano-ASBL Belges

**Logiciel libre de bureau (Desktop) 100 % local, hors-ligne et conforme au Code des sociétés et des associations (CSA) belge.**

---

## 📌 Présentation et Philosophie

**ASB€L** est une suite de gestion intégrée conçue spécifiquement pour répondre aux obligations légales, comptables et administratives des petites et nano-associations sans but lucratif (ASBL) belges.

### 🎯 Pourquoi ASB€L ?
Les petites associations (écoles, clubs sportifs, comités de quartier, cercles culturels) manquent souvent d'outils simples, gratuits et adaptés aux spécificités réglementaires belges. ASB€L propose une alternative éthique et souveraine :

* **100 % Locale et Confidentielle :** Aucune dépendance à un serveur web externe. Toutes les données financières, le registre des membres et les pièces justificatives restent sous le contrôle exclusif des administrateurs.
* **Conteneur d'exercice autonome (`.asbel`) :** L'ensemble d'un exercice comptable annuel (comptabilité, coordonnées, registre des membres, PV et fichiers joints) est empaqueté dans un fichier unique avec contrôle d'intégrité cryptographique SHA-256.
* **Respect strict de la législation belge :**
  * Comptabilité simplifiée recettes / dépenses conforme à l'Annexe 8 PDF (A4 Paysage).
  * État du patrimoine à la clôture conforme à l'Annexe 7 PDF (A4 Portrait).
  * Génération de bulletins de virement avec QR Code EPC-SEPA conforme aux standards bancaires européens.
  * Suivi automatique des seuils légaux : Franchise TVA Art. 56bis (25 000 €), Exonération IPM Taxe Patrimoine (50 000 €), Plafonds d'indemnités de volontaires (41,48 € / jour).

---

## 💡 Origine du projet et Transparence

> **Note de l'auteur :**  
> Ce logiciel est conçu sur le plan fonctionnel et métier par un instituteur primaire belge, administrateur de l'ASBL de son établissement scolaire.  
> L'intégralité de l'architecture et du code Python / Qt est développée de manière itérative en collaboration avec l'intelligence artificielle (Gemini Notebook).  
> 
> Chaque module et chaque calculateur fait l'objet de tests automatisés et de vérifications rigoureuses.

---

## ✨ Modules et Fonctionnalités Clés

| Module | Icône | Description et Fonctionnalités |
| :--- | :---: | :--- |
| **Tableau de Bord** | 📊 | Synthèse visuelle des solde de trésorerie (Banque et Caisse), dernières opérations du livre-journal et rappel des prochaines formalités légales. |
| **Livre-Journal** | 📖 | Encodage chronologique des recettes et dépenses, recherche multi-critères, raccordement des pièces justificatives et calcul du bilan d'exercice net. |
| **Ventes et Caisse** | 🛒 | Encodage des bons de commande, gestion de comptoir caisse événementiel et export des registres de ventes. |
| **Membres et Cotisations** | 👥 | Registre des membres effectifs et adhérents, édition d'appels de cotisation avec QR Code EPC-SEPA dynamique et impression du registre officiel PDF. |
| **Fiscalité et Satellites** | 🛡️ | Simulateurs réglementaires belges : Seuil de franchise TVA (25k€), Taxe sur le Patrimoine IPM (50k€), Plafond Volontaires (41,48€/j) et Amortissements. |
| **Gouvernance et AG** | 📜 | Modèles officiels de convocations d'AG, procès-verbaux, formulaires de présence et procurations. |
| **Documents et Archives** | 📁 | Classement et archivage des pièces justificatives physiques, sauvegarde et vérification d'empreinte SHA-256. |
| **Rapports PDF** | 🖨️ | Éditeur haute définition d'Annexe 8 PDF (Comptes annuels), Annexe 7 PDF (Patrimoine) et Livre-Journal complet. |
| **Paramètres et Thème** | ⚙️ | Personnalisation visuelle réactive : Thème Clair (Slate Material), Sombre (Dark Mode) et Haute Lisibilité (Contraste). |

### 📑 Assistant de Création et Reprise d'Exercice
Lors du passage à une nouvelle année, l'assistant guidé vous permet de :
1. Calculer et reporter le Solde Initial / Report à Nouveau de trésorerie au 01/01 sans polluer l'historique du livre-journal.
2. Déclarer directement un Solde initial Banque et Caisse pour les exercices vierges.
3. Sélectionner au cas par cas les documents joints et catégories à dupliquer de l'exercice précédent.

---

## 🛠️ Architecture Technique et Organisation du Code

L'application respecte un découplage strict entre la couche métier (`core/`) et l'interface utilisateur (`ui/`), garantissant une excellente lisibilité et maintenabilité du code :

```text
asbel/
├── main.py                    # Point d'entrée principal et lanceur de tests (--test)
├── README.md                  # Présentation et manuel d'utilisation
├── ARCHITECTURE.md            # Spécifications de l'architecture technique
├── assets/                    # Polices TTF (Andika, Noto Emoji, Hack) et icônes
├── core/                      # Moteur métier indépendant de toute GUI
│   ├── calculators/           # Simulateurs légaux belges (TVA, IPM, Volontaires, Amortissements)
│   ├── sepa/                  # Générateur du QR Code EPC-SEPA
│   ├── storage/               # Gestionnaires de session temporaire et de conteneurs .asbel
│   └── utils/                 # Validateurs (BCE modulo 97, IBAN, Comm. structurée, NRN) et Formatters
├── ui/                        # Interface Graphique (PySide6 / PyQt6)
│   ├── components/            # Composants réutilisables (MaterialTable, ResponsiveGrid, StatCard)
│   ├── dialogs/               # Assistant de reprise, Échéancier, Pop-ups et Fiches
│   ├── styles/                # Feuille de style QSS centralisée (Thèmes Clair, Sombre, Contraste)
│   ├── utils/                 # Utilitaires de polices et d'icônes
│   └── views/                 # Les 9 vues principales de l'application
└── tests/                     # Suite de tests automatisés modulaires
    ├── unit/                  # Tests unitaires ciblés (Validateurs, Calculateurs, QR SEPA, Thèmes)
    ├── integration/           # Tests d'intégration (Conteneurs, Reprise, Interface)
    └── static/                # Contrôle de syntaxe AST et vérification des ressources
```

---

## 🧪 Suite de Tests Automatisés

Le projet intègre une suite de **21 tests automatisés** exécutables hors-ligne :

```bash
python main.py --test
```

---

## 🚀 Installation et Démarrage Rapide

### 1. Démarrage
```bash
python main.py
```

---

## 📄 Licence

Ce projet est distribué sous licence libre **GNU General Public License v3.0 (GPLv3)**.  
*Copyright (C) 2026 Hervé Mathy.*
