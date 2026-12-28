[English](README.md) | **Français** | [Nederlands](README.nl.md) | [Deutsch](README.de.md)

# ASB€L — Comptabilité et Gestion simplifiée des Nano-ASBL belges

**Logiciel libre de bureau 100 % local, hors-ligne et pensé pour le Code des sociétés et des associations (CSA) belge.**

---

## Présentation et philosophie

**ASB€L** est une suite de gestion intégrée conçue pour répondre aux obligations légales, comptables et administratives des petites et nano-associations sans but lucratif (ASBL) belges.

### Pourquoi ASB€L ?

Les petites associations (écoles, clubs sportifs, comités de quartier, cercles culturels) manquent souvent d'outils simples, gratuits et adaptés aux spécificités réglementaires belges. ASB€L propose une alternative éthique et souveraine :

* **100 % locale et confidentielle :** aucun serveur web externe n'intervient. Les données financières, le registre des membres et les pièces justificatives restent sous le contrôle exclusif des administrateurs.
* **Conteneur d'exercice autonome (`.asbel`) :** un exercice comptable annuel complet (comptabilité, coordonnées, registre des membres, procès-verbaux et fichiers joints) est regroupé dans un fichier unique, avec contrôle d'intégrité. Les sauvegardes externes sont chiffrées par un mot de passe (AES-256).
* **Pensé pour la législation belge :**
  * Comptabilité simplifiée recettes / dépenses, avec l'Annexe 8 en PDF (A4 paysage).
  * État du patrimoine à la clôture, avec l'Annexe 7 en PDF (A4 portrait).
  * Bulletins de virement avec QR Code EPC-SEPA, conformes aux standards bancaires européens.
  * Suivi des seuils légaux : franchise TVA art. 56bis (25 000 €), exonération de l'impôt sur le patrimoine (IPM) (50 000 €), plafonds des indemnités de volontaires (41,48 € par jour).
* **Quatre langues d'interface :** français, néerlandais, allemand et anglais, au choix dans les réglages. L'acronyme de l'association suit la langue (ASBL, VZW, WBO, NPO).

---

## Origine du projet et transparence

> **Note de l'auteur :**
> Ce logiciel est conçu, sur le plan fonctionnel et métier, par un instituteur primaire belge, administrateur de l'ASBL de son établissement scolaire.
> L'ensemble de l'architecture et du code Python / Qt est développé de manière itérative en collaboration avec l'intelligence artificielle.
>
> Chaque module et chaque calculateur fait l'objet de tests automatisés et de vérifications rigoureuses.

---

## Modules et fonctionnalités clés

L'application compte dix vues principales, accessibles depuis la barre latérale.

| Vue | Description |
| :--- | :--- |
| **Tableau de bord** | Soldes de trésorerie (banque et caisse), dernières écritures du livre-journal et rappel des prochaines formalités légales. |
| **Livre-journal** | Encodage chronologique des recettes et dépenses, recherche multicritère, rattachement des pièces justificatives, import d'extraits bancaires (CSV) avec modèles d'importation réutilisables, motifs et catégories, résultat net de l'exercice. |
| **Campagnes** | Bons de commande avec communications structurées (VCS), rapprochement des paiements avec l'extrait bancaire, clôture de campagne et export pour usage nomade. |
| **Comptoir** | Caisse événementielle : tickets, fonds de caisse, ouverture et clôture de session, feuille de caisse et export. |
| **Membres et cotisations** | Registre des membres, cotisations annuelles, appel de cotisation avec QR Code EPC-SEPA, registre officiel en PDF, export CSV des contacts. |
| **Gouvernance** | Actes d'assemblée générale, vérification du quorum, obligations de publication, procès-verbal en PDF. |
| **Documents** | Classement des pièces justificatives par catégorie, sauvegarde externe chiffrée par un mot de passe (AES-256). |
| **Outils réglementaires** | Calculateurs belges : seuil de franchise TVA, impôt sur le patrimoine (IPM), indemnités de volontaires et amortissement des immobilisations. |
| **Rapports** | Rapports PDF : Annexe 8 (comptes annuels), Annexe 7 (patrimoine), livre-journal complet et budget prévisionnel, avec un indicateur « à jour » ou « à régénérer ». |
| **Réglages** | Langue, thème (clair, sombre, haute lisibilité), taille de police et autres préférences. |

On retrouve aussi, à travers l'application :

* un **calendrier légal** des formalités et échéances belges (AG, greffe, TVA, IPM, UBO) ;
* le **PCMN** (plan comptable minimum normalisé), avec suggestion automatique du compte ;
* un **budget prévisionnel** et son PDF ;
* le **gel** d'un exercice, qui le passe en lecture seule ;
* des **sauvegardes de sécurité** (`.bak`) automatiques des fichiers de travail ;
* des raccourcis clavier (récapitulatif avec `F1` ou `Ctrl+H`).

### Assistant de création et de reprise d'exercice

Lors du passage à une nouvelle année, l'assistant guidé permet de :

1. Calculer et reporter le solde initial (report à nouveau) de trésorerie au 01/01, sans polluer l'historique du livre-journal.
2. Déclarer directement un solde initial de banque et de caisse pour un exercice vierge.
3. Choisir au cas par cas les documents joints et les catégories à reprendre de l'exercice précédent.

---

## Manuel utilisateur

Un manuel utilisateur complet existe dans les quatre langues de l'interface, sous la forme d'un fichier HTML autonome et d'un fichier PDF :

| Langue | HTML | PDF |
| :--- | :--- | :--- |
| Français | [`user_manual.fr.html`](assets/manual/user_manual.fr.html) | [`user_manual.fr.pdf`](assets/manual/user_manual.fr.pdf) |
| Nederlands | [`user_manual.nl.html`](assets/manual/user_manual.nl.html) | [`user_manual.nl.pdf`](assets/manual/user_manual.nl.pdf) |
| Deutsch | [`user_manual.de.html`](assets/manual/user_manual.de.html) | [`user_manual.de.pdf`](assets/manual/user_manual.de.pdf) |
| English | [`user_manual.en.html`](assets/manual/user_manual.en.html) | [`user_manual.en.pdf`](assets/manual/user_manual.en.pdf) |

Depuis l'application, ouvrez l'aide (`F1`), puis cliquez sur **Manuel utilisateur** : le manuel de la langue de l'interface s'ouvre dans votre navigateur. Les sources se trouvent dans `docs/manual/src` et les fichiers sont générés avec `uv run python tools/build_manual.py` (voir [`ARCHITECTURE.md`](ARCHITECTURE.md)).

---

## Installation et lancement

### Prérequis

* **Python 3.10 ou plus récent** (le développement se fait avec Python 3.15).
* [uv](https://docs.astral.sh/uv/), qui crée l'environnement virtuel et installe les dépendances (PySide6, ReportLab, pandas...).

### Depuis les sources

Clonez le dépôt puis, depuis son dossier racine :

```bash
uv sync
uv run python main.py
```

### Exécutables prêts à l'emploi

Des exécutables compilés automatiquement par GitHub (GitHub Actions) ne demandent aucune installation de Python. Téléchargez l'archive de votre système depuis la page **Releases** du dépôt GitHub, extrayez-la, puis lancez `ASBEL` (`ASBEL.exe` sous Windows) :

| Système | Archive |
| :--- | :--- |
| Windows | `ASBEL-<version>-windows.zip` |
| macOS | `ASBEL-<version>-macos.tar.gz` |
| Linux | `ASBEL-<version>-linux.tar.gz` |

Sous Linux, l'exécutable demande une distribution avec glibc 2.35 ou plus récent (par exemple Ubuntu 22.04, Debian 12, Fedora 36 ou plus récents) et la bibliothèque XCB cursor (`libxcb-cursor0` sous Debian et Ubuntu, `xcb-util-cursor` sous Fedora). La version macOS est conçue pour les processeurs Intel et fonctionne aussi sur Apple Silicon grâce à Rosetta 2.

Sous Linux, vous pouvez aussi installer le paquet Flatpak de la même Release, avec `flatpak install --user ASBEL-<version>-linux.flatpak`, puis le lancer avec `flatpak run io.github.hervemathy_net.ASBEL`. Il fonctionne sur toute distribution disposant de Flatpak et ne demande aucune bibliothèque supplémentaire.

L'archive macOS contient l'application `ASBEL.app`. Les exécutables ne sont pas signés. Windows (SmartScreen) et macOS (Gatekeeper) peuvent donc afficher un avertissement au premier lancement : sous Windows, choisissez « Informations complémentaires », puis « Exécuter quand même » ; sous macOS, lancez `xattr -dr com.apple.quarantine ASBEL.app` dans le dossier extrait.

---

## Tests automatisés

Les tests (unitaires, d'intégration et statiques) s'exécutent hors-ligne. La plateforme `offscreen` permet de lancer les tests Qt sans écran :

```bash
QT_QPA_PLATFORM=offscreen uv run pytest
```

---

## Architecture technique

La couche métier (`core/`) est strictement séparée de l'interface utilisateur (`ui/`) : `core/` ne dépend jamais de Qt. Les montants utilisent toujours `decimal.Decimal`, arrondi à 2 décimales (`ROUND_HALF_UP`).

* [`ARCHITECTURE.md`](ARCHITECTURE.md) : organisation des dossiers, rôle de chaque module, cycle de vie d'un exercice, polices.
* [`CONVENTIONS.md`](CONVENTIONS.md) : règles de code, d'internationalisation et règles métier.

### Contenu d'un conteneur `.asbel`

| Fichier | Contenu |
| :--- | :--- |
| `meta.json` | Coordonnées de l'association et informations de l'exercice. |
| `journal.json` | Écritures du livre-journal. |
| `members.json` | Membres et cotisations. |
| `deadlines.json` | Échéances légales. |
| `campaigns.json` | Campagnes et commandes. |
| `counter_tickets.json`, `counter_session.json` | Tickets et session du comptoir. |
| `governance.json` | Actes d'assemblée générale. |
| `budget.json` | Budget prévisionnel. |
| `fixed_assets.json` | Registre des immobilisations. |
| `import_presets.json` | Modèles d'importation bancaire. |
| `reasons.json` | Motifs et catégories. |
| `documents_meta.json`, `documents/` | Pièces justificatives et leurs métadonnées. |
| `asbel_session.log` | Journal de session. |

Les préférences de l'utilisateur (langue, thème...) sont conservées à part, dans `config.json`.

### Fichier nomade (`.pasbel`)

Un fichier `.pasbel` est un conteneur partiel qui ne contient que les campagnes et le comptoir. Il se transporte sur un autre appareil, puis se fusionne dans l'exercice. Il n'est pas chiffré, et il ne peut être fusionné que dans l'exercice dont il provient. Chaque fichier nomade réserve son propre bloc de 1000 communications structurées, pour que celles générées sur l'autre appareil n'entrent jamais en conflit avec celles de l'appareil principal.

---

## Contribuer : des relectures sont bienvenues

ASB€L est un projet jeune, développé par une seule personne avec l'aide de l'intelligence artificielle. Trois types de relecture sont particulièrement précieux :

* **Développeurs et développeuses expérimentés (Python / Qt) :** relecture du code, de l'architecture et des tests. Points de départ : [`ARCHITECTURE.md`](ARCHITECTURE.md) et [`CONVENTIONS.md`](CONVENTIONS.md).
* **Comptables et experts des ASBL :** vérification de la conformité réglementaire : plan comptable (PCMN), Annexes 7 et 8, calculateurs (franchise TVA, IPM, volontaires, amortissements) et échéances légales.
* **Locuteurs natifs (néerlandais, allemand, anglais) :** vérification des traductions de l'interface et de la terminologie comptable et juridique. Les textes se trouvent dans le dictionnaire `TRANSLATIONS` de `core/managers/i18n.py`.

La section « Guide de relecture » de [`ARCHITECTURE.md`](ARCHITECTURE.md) indique où regarder selon votre profil. Pour signaler une erreur ou proposer une amélioration, ouvrez une *issue* ou une *pull request* sur le dépôt du projet. Une remarque courte est déjà très utile.

---

## Crédits

ASB€L embarque les ressources tierces suivantes, qui gardent leur propre licence :

| Ressource | Usage | Licence |
| :--- | :--- | :--- |
| [Hack](https://sourcefoundry.org/hack/) | Police à chasse fixe | Licence MIT, avec la licence Bitstream Vera pour les glyphes dont elle dérive. Voir [`assets/fonts/LICENSE.md`](assets/fonts/LICENSE.md). |
| [Andika](https://software.sil.org/andika/) | Police principale | SIL Open Font License 1.1, copyright SIL Global. Voir [`assets/fonts/OFL.txt`](assets/fonts/OFL.txt). |
| [Lucide](https://lucide.dev/) | Icônes (SVG) | Licence ISC, et licence MIT pour les icônes dérivées de Feather. Voir [`assets/icons/lucide/LICENSE`](assets/icons/lucide/LICENSE). |

L'interface repose sur [Qt for Python (PySide6)](https://doc.qt.io/qtforpython/), les documents PDF sur [ReportLab](https://www.reportlab.com/) et le chiffrement des sauvegardes sur [cryptography](https://cryptography.io/).

---

## Licence

Ce projet est distribué sous licence libre **GNU General Public License v3.0 (GPLv3)**.
*Copyright (C) 2026 Hervé Mathy.*
