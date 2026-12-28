---
title: "ASB€L — Manuel utilisateur"
subtitle: "Comptabilité et gestion simplifiée pour les nano-ASBL belges"
author: "Hervé Mathy"
lang: fr
toc-title: "Sommaire"
---

# Présentation

ASB€L est un logiciel de comptabilité simplifiée et de gestion pour les petites associations belges (nano-ASBL). Il fonctionne **entièrement hors ligne** : vos données restent sur votre ordinateur et aucun serveur externe n'est utilisé. C'est un logiciel libre, distribué sous licence GNU GPL version 3 ou ultérieure.

## Ce que vous pouvez faire

- tenir le **livre-journal** des recettes et des dépenses, avec leurs pièces justificatives ;
- importer vos extraits de compte bancaires et repérer les écarts de solde ;
- gérer le registre des **membres** et le suivi des cotisations ;
- organiser des **campagnes** de vente avec bons de commande et code QR de paiement ;
- tenir une **caisse** lors d'un événement (bar, marché, stand) ;
- préparer les assemblées générales : convocations, règles de vote, procès-verbaux ;
- suivre vos échéances légales et vos obligations fiscales ;
- produire les documents officiels en PDF : livre-journal, annexes 7 et 8, budget.

## Comment sont rangées vos données

Chaque année comptable est enregistrée dans un seul fichier d'extension `.asbel`, appelé **exercice**. Il contient les écritures, les membres, les pièces justificatives, la gouvernance, etc. Vous pouvez le copier, l'archiver ou le sauvegarder comme n'importe quel fichier.

Vos préférences (langue, thème, taille des polices) sont propres à votre ordinateur et valables pour tous les exercices.

Un second type de fichier, le **fichier nomade** (`.pasbel`), est une version allégée de l'exercice, limitée aux campagnes et à la caisse. Il sert à encoder des commandes ou des ventes sur un autre appareil (voir les chapitres Campagnes et Comptoir).

## Les langues

ASB€L existe en français, néerlandais, allemand et anglais. L'acronyme de l'association s'adapte à la langue : ASBL, VZW, WBO ou NPO.

# Prise en main

## Créer un nouvel exercice

Cliquez sur **Nouveau** (Ctrl+Shift+N). Un assistant vous guide :

1. **L'année** du nouvel exercice.
2. **Le mode de démarrage** : reprendre les données d'un exercice précédent (recommandé) ou démarrer un exercice totalement vierge.
3. **Les soldes initiaux** de la banque et de la caisse au 1er janvier.
4. **Les éléments à reporter** : coordonnées de l'association, report à nouveau, registre des membres, modèles et procès-verbaux de gouvernance, registre des immobilisations, modèles d'importation bancaire personnalisés.
5. **La liste de motifs** de départ (reprise de l'exercice précédent, motifs par défaut ou l'un de vos modèles).
6. **Les fichiers annexes** de l'exercice précédent à importer, que vous cochez un à un.

Cliquez ensuite sur **Créer l'exercice** et choisissez où enregistrer le fichier `.asbel`.

![L'assistant de création d'un nouvel exercice](images/fr/new_fiscal_year.png)

## Ouvrir un exercice existant

Cliquez sur **Ouvrir** (Ctrl+O) et choisissez un fichier `.asbel`. Si le fichier est une sauvegarde chiffrée, ASB€L vous demande son mot de passe.

![Demande du mot de passe d'une sauvegarde chiffrée](images/fr/password_open.png)

Si vous utilisez une fonction sans exercice ouvert, ASB€L vous propose d'en ouvrir un ou d'en créer un.

## Renseigner l'identité de l'association

Le bouton **Identité** permet de saisir le nom, le numéro d'entreprise (BCE), l'IBAN et l'objet de l'association. Ces informations figurent sur l'annexe 8, sur les reçus et sur les documents officiels de l'exercice.

![Les coordonnées de l'association](images/fr/identity.png)

## L'écran principal

- **En haut** : le menu **Fichier** (créer, ouvrir, enregistrer, exporter, geler ou dégeler l'exercice), les boutons **Identité** et **Aide**, ainsi que l'état de l'exercice (année, fichier, statut).
- **À gauche** : la barre latérale, avec les dix modules. Vous pouvez la réduire à ses icônes avec le bouton prévu à cet effet.
- **Au centre** : le module sélectionné.

Les modules s'ouvrent aussi au clavier : Ctrl+1 à Ctrl+0 (voir la liste des raccourcis en fin de manuel).

Le bouton **Aide** (F1) ouvre les guides intégrés au logiciel. Son bouton **Manuel utilisateur** ouvre le présent manuel dans votre navigateur, dans la langue de l'interface.

![La fenêtre d'aide et ses guides](images/fr/help.png)

## Enregistrer, exporter, geler

- **Enregistrer** (Ctrl+S) écrit l'exercice dans son fichier `.asbel`. L'exercice est aussi enregistré automatiquement à la fermeture de l'application. Avant d'écraser un fichier, ASB€L en conserve la version précédente dans une copie `.bak`.
- **Exporter** enregistre l'exercice sous un autre nom ou à un autre emplacement.
- **Geler** : une fois les comptes approuvés par l'assemblée générale, choisissez l'entrée **Exercice actif** du menu **Fichier** : elle devient **Exercice gelé**. L'exercice est alors en lecture seule : aucune modification accidentelle n'est possible. Pour le modifier à nouveau, dégelez-le avec la même entrée.

# Tableau de Bord

Le tableau de bord résume l'exercice actif :

- les cartes **Compte Bancaire**, **Caisse Espèces** et **Trésorerie Totale**, avec le résultat net de l'exercice ;
- la **Prochaine Échéance** légale, avec le nombre de formalités en retard ;
- les **dernières écritures** du livre-journal ;
- un raccourci pour **importer un extrait bancaire** (fichier CSV ou TXT de votre banque).

![L'écran principal et le tableau de bord](images/fr/dashboard.png)

# Livre-Journal

Le livre-journal est le cœur de la comptabilité simplifiée : chaque recette ou dépense est enregistrée avec sa date, son tiers, son motif, sa sous-catégorie, son montant, son compte (banque ou caisse) et son compte du plan comptable (PCMN).

![Le livre-journal](images/fr/journal.png)

## Encoder une écriture

Cliquez sur **Saisie caisse/banque** (Ctrl+N). Le **motif** choisi adapte la liste des **sous-catégories** et propose un compte du plan comptable. Vous pouvez joindre une **pièce justificative** : facture, reçu, extrait...

![Le formulaire de saisie d'une écriture](images/fr/journal_entry.png)

Pour modifier ou supprimer une écriture, sélectionnez sa ligne dans le tableau, puis cliquez sur **Modifier écriture** ou **Supprimer écriture**. Si l'écriture supprimée avait une pièce justificative qu'aucune autre écriture n'utilise, cette pièce est supprimée avec elle (ASB€L vous le signale avant).

## Joindre une pièce justificative

Chaque écriture doit correspondre à une pièce. Glissez un fichier sur la ligne de l'écriture, ou utilisez **Pièce existante** dans le formulaire pour rattacher une pièce déjà archivée dans l'exercice. Le menu **Contrôles** et son entrée **Pièces manquantes** listent les écritures sans pièce.

![La liste des écritures sans pièce justificative](images/fr/missing_documents.png)

## Importer un extrait bancaire

Cliquez sur **Importer extrait** et choisissez le fichier CSV téléchargé depuis votre banque. Pour les banques courantes (Beobank, Belfius, BNP Paribas Fortis, KBC/CBC, ING, Argenta), ASB€L reconnaît le fichier et vous propose de l'importer directement ou de vérifier d'abord la correspondance des colonnes. Pour une autre banque, créez votre propre modèle depuis l'éditeur de modèles d'import (menu **Outils**) : l'aperçu se met à jour en direct.

- Les **doublons** sont détectés : une opération déjà présente à l'identique n'est pas importée deux fois.
- Les **soldes** de l'extrait sont contrôlés. Si une ligne ne suit pas la précédente, ou si le solde de l'extrait ne correspond pas à celui du journal, ASB€L vous avertit : une opération manque probablement ou est en double.

Les écritures concernées sont marquées **en rouge** dans le journal. Utilisez **À vérifier** (menu **Contrôles**) pour passer à la suivante, puis **Marquer vérifié** pour retirer la marque une fois l'écart expliqué.

![L'éditeur de modèles d'import bancaire](images/fr/import_presets.png)

## Rechercher et filtrer

**Recherche et Filtres** (Ctrl+F) permet de chercher par mot-clé, période, type d'écriture, montant, motif ou sous-catégorie. Le résultat peut être exporté en PDF.

![La recherche et les filtres du journal](images/fr/journal_search.png)

## Les outils du journal

Le menu **Outils** regroupe :

- les **modèles d'import** bancaire ;
- les **motifs et catégories** : vos propres listes, que vous pouvez enregistrer comme modèles réutilisables dans tous les exercices ;
- la **renumérotation** chronologique, qui remet les numéros d'ordre dans l'ordre des dates (les pièces suivent) ;
- le **solde d'ouverture** de la banque et de la caisse au 1er janvier. Cette modification est sensible : le solde alimente les annexes 7 et 8 et le contrôle des extraits importés.

![La gestion des motifs et des catégories](images/fr/reasons_categories.png)

# Membres et Cotisations

Ce module tient le registre officiel des membres.

![Le registre des membres](images/fr/members.png)

- **Ajouter un Membre**, **Modifier un Membre**, **Supprimer un Membre** : la fiche contient le nom, la qualité (membre effectif, administrateur, président, trésorier, secrétaire, membre adhérent ou membre d'honneur), les coordonnées, la date d'admission, le montant et le statut de la cotisation.
- **Appel cotisation** : ouvre dans votre messagerie un e-mail prérempli pour le membre sélectionné, avec le montant, l'IBAN et une **communication structurée** propre à ce membre. Si le membre paie avec cette communication, son paiement est reconnu automatiquement lors de l'import de l'extrait bancaire. Le montant de la cotisation doit être supérieur à 0 € et le membre doit avoir une adresse e-mail.
- **Registre membres** : génère le registre officiel en PDF.
- **Export Contacts** : exporte la liste au format CSV.

![La fiche d'un membre](images/fr/member_form.png)

Quand vous supprimez un administrateur ou un membre effectif, ASB€L vous propose d'ajouter un rappel à l'échéancier : la publication au Moniteur belge et la mise à jour du registre UBO sont en effet obligatoires.

# Campagnes

Une campagne organise une vente avec **bons de commande**, paiement par virement et rapprochement automatique.

![Le module Campagnes](images/fr/campaigns.png)

## Lancer une campagne

Cliquez sur **Lancer campagne** et suivez l'assistant :

1. le nom de la campagne et sa sous-catégorie comptable ;
2. le fichier CSV des participants ;
3. le catalogue des produits et leurs prix ;
4. la mise en page du bon (trois modèles, avec un schéma explicatif) ;
5. votre PDF de fond, créé par vos soins.

ASB€L génère un PDF avec un bon par participant. Chaque bon porte une **communication structurée** unique et un **code QR de paiement SEPA**.

![L'assistant de lancement d'une campagne](images/fr/campaign_wizard.png)

![Modèle 1 : deux bons par page A4 paysage](images/fr/layout_model_1.png)

![Modèle 2 : une zone gauche et une zone droite](images/fr/layout_model_2.png)

![Modèle 3 : un bon par page A4](images/fr/layout_model_3.png)

## Suivre les commandes

- Le filtre affiche les campagnes actives, clôturées ou toutes.
- Double-cliquez sur une commande pour la modifier : bon rendu ou non, quantités, statut du paiement.
- **Ajouter un bon** crée un bon supplémentaire dans une campagne en cours, par exemple pour un oubli. Sans quantités, vous obtenez un bon vierge à imprimer. Avec une commande, le code QR de versement est affiché et vous pouvez enregistrer une fiche de versement en PDF.
- **Rapprocher Paiements** relie les virements importés dans le livre-journal aux commandes, grâce à la communication structurée. Un paiement dont le montant diffère de la commande reçoit le statut **Montant à vérifier**.
- **Synthèse fournisseur** totalise les quantités à commander et la liste des bons payés.
- **Clôturer Campagne** génère un bilan en PDF, rattaché comme pièce justificative aux écritures concernées. Si des commandes ne sont pas soldées, ASB€L vous en avertit.
- **Supprimer campagne** supprime une commande ou toute une campagne.

![La modification d'une commande](images/fr/order_edit.png)

![Le code QR de versement d'une commande](images/fr/payment_qr.png)

## Encoder sur un autre appareil

**Export Nomade** crée un fichier `.pasbel` avec les campagnes en cours et la session de la caisse. Ouvrez-le avec **Ouvrir** sur un autre appareil : seuls les campagnes et le comptoir y sont disponibles. Au retour, **Import Nomade** fusionne le fichier dans l'exercice. Il doit concerner le même exercice. Les références de paiement générées sur l'autre appareil ne peuvent pas entrer en conflit avec celles de l'exercice principal.

# Comptoir

Le comptoir sert à encaisser les ventes d'un événement, puis à clôturer la caisse.

![Le module Comptoir](images/fr/counter.png)

## Ouvrir le comptoir

Cliquez sur **Ouvrir Comptoir**, indiquez l'événement et le fond de caisse initial, puis choisissez une formule :

- **Formule A, tickets et buvette** : jusqu'à trois valeurs de tickets, définies à l'ouverture. Vous indiquez le nombre de tickets vendus, le montant se calcule seul. Paiement en espèces ou par code QR SEPA.
- **Formule B, produits et marché** : un catalogue de produits (nom et prix) que vous composez vous-même, un panier et un total calculé automatiquement. Paiement en espèces, par code QR SEPA ou par carte.

Pour modifier la configuration d'une session ouverte, revenez à **Ouvrir Comptoir** puis **Modifier la session**.

![La configuration du comptoir](images/fr/counter_config.png)

## Encaisser

**Encaissement Direct** ouvre l'écran de vente de la formule choisie. Pour un paiement par QR, le client scanne le code, puis vous validez avec **Paiement reçu**.

![La vente par tickets (formule A)](images/fr/counter_sale_tickets.png)

![La vente de produits (formule B)](images/fr/counter_sale_products.png)

## Clôturer la caisse

**Clôture et comptage** : saisissez le décompte des billets et des pièces. ASB€L calcule la recette nette en espèces et la recette électronique, puis génère une **feuille de caisse** en PDF, qui sert de pièce justificative. La clôture ne se fait pas dans un fichier nomade : fusionnez-le d'abord dans l'exercice principal.

![Le décompte de la caisse à la clôture](images/fr/counter_close.png)

## Rapprocher avec le journal

La clôture se fait le jour de l'événement. Plus tard, une fois les opérations bancaires importées dans le journal, **Rapprocher Paiements** relie :

- les paiements QR, par leur communication structurée ;
- le versement des espèces et des cartes, par leur montant exact.

La feuille de caisse est jointe aux écritures qui n'avaient pas de pièce. Si plusieurs écritures ont le même montant, le rapprochement n'est pas fait : joignez la feuille à la bonne écriture à la main.

**Supprimer** retire une ligne de vente ou réinitialise toute la session.

# Fiscalité et Calculs

Ce module regroupe des outils de contrôle réglementaire :

- **Franchise TVA** : vérifie que le chiffre d'affaires de l'exercice reste sous le seuil de 25 000 € du régime de franchise des petites entreprises.
- **Taxe patrimoine** : simule la taxe annuelle sur le patrimoine (IPM) à partir de l'avoir net de l'association.
- **Immobilisations** : tient le registre des biens amortissables. Chaque bien est amorti de façon linéaire, au prorata des mois ; la valeur résiduelle au 31 décembre alimente l'annexe 7. L'achat du bien doit aussi être encodé comme dépense dans le livre-journal.

Les boutons de guide de chaque calculateur expliquent la règle applicable.

![Le module Fiscalité et Calculs](images/fr/regulatory_tools.png)

![Le calculateur de la franchise TVA](images/fr/vat_calculator.png)

![Le registre des immobilisations](images/fr/fixed_assets.png)

# Gouvernance et AG

Ce module prépare vos assemblées et conserve leurs procès-verbaux.

![Le module Gouvernance et AG](images/fr/governance.png)

- **Convocation AG** : choisissez la nature de la séance (assemblée générale ordinaire ou extraordinaire, conseil d'administration, bureau), la date, l'heure, le lieu et l'ordre du jour. Un e-mail de convocation est préparé dans votre messagerie pour tous les membres qui ont une adresse e-mail, en copie cachée, et la convocation est enregistrée. ASB€L vous prévient si le délai de convocation est trop court.
- **Règles de vote** : majorité et quorum pour chaque type de point (approbation des comptes, décharge, budget, nominations, statuts, objet, dissolution...). Les valeurs proposées sont indicatives : adaptez-les à vos statuts.
- **Rédaction PV d'AG** : à partir d'une convocation enregistrée. Vous indiquez les présences (avec mandataires), les votes de chaque point (pour, contre, abstentions), la clôture et les annexes. Le résultat de chaque point est calculé selon les règles de vote. ASB€L génère le procès-verbal en PDF et l'archive avec l'acte.
- **Échéances légales** : le calendrier des formalités (assemblée, dépôt des comptes, TVA, IPM, UBO). Double-cliquez sur une ligne pour changer son statut (à réaliser, effectuée, dispensée), ou ajoutez vos propres échéances.

![La convocation d'une assemblée](images/fr/convocation.png)

![Les règles de vote et de quorum](images/fr/voting_rules.png)

![La rédaction d'un procès-verbal](images/fr/minutes.png)

![Le calendrier des échéances légales](images/fr/deadlines.png)

La procédure de publication au Moniteur belge (JustAct) et la confirmation annuelle du registre UBO sont décrites dans les guides de l'aide (bouton **Aide**).

# Documents et Archives

Ce module conserve dans l'exercice les pièces et les documents officiels, classés par catégorie.

![Le module Documents et Archives](images/fr/documents.png)

- **Joindre un Document** : choisissez un fichier (ou glissez-le dans le tableau), sa catégorie et une note.
- **Gérer les Catégories** : les catégories par défaut sont les pièces justificatives, les statuts et le Moniteur, les extraits bancaires, les membres et cotisations, les rapports et annexes, et les documents divers. Vous pouvez ajouter les vôtres, les renommer ou les supprimer (une catégorie qui contient des documents ne peut pas être supprimée).
- **Remplacer** : remplace le contenu d'un document en gardant son nom et ses liens avec le journal. Le nouveau fichier doit avoir la même extension.
- **Supprimer** : retire définitivement un document. Un document rattaché à une écriture du journal ne peut pas être supprimé : remplacez-le.
- **Sauvegarder Exercice** : enregistre l'exercice dans son fichier `.asbel`.
- **Sauvegarde Cloud** : crée une copie externe de l'exercice, **chiffrée par un mot de passe** de votre choix, que vous pouvez déposer sur le support de votre choix. **Conservez ce mot de passe** : sans lui, la sauvegarde est définitivement irrécupérable. Pour la restaurer, ouvrez-la avec **Ouvrir**.

![Le classement d'un document dans une catégorie](images/fr/document_classify.png)

![La gestion des catégories de documents](images/fr/document_categories.png)

## Rappel des extraits de compte

Les extraits de compte sont obligatoires dans la comptabilité. ASB€L vous rappelle les mois dont les extraits ne sont pas encore confirmés. Archivez les extraits manquants, puis cliquez sur **Tout en ordre** pour confirmer la période.

![Le rappel des extraits de compte](images/fr/statements_reminder.png)

# Rapports PDF

Ce module produit les documents à présenter à l'assemblée générale et à déposer au greffe :

- **Livre-Journal PDF** : toute la chronologie de l'exercice, en A4 paysage ;
- **Annexe 8 PDF** : le compte de résultats, avec les recettes et les dépenses par compte ;
- **Annexe 7 PDF** : l'état du patrimoine, avec les avoirs en banque et en caisse, les créances, les dettes et le report à nouveau ;
- **Budget PDF** : le budget prévisionnel, après l'avoir saisi avec **Saisir le budget**.

La colonne **Statut Impression** indique si un rapport est à jour ou **À régénérer** après une modification du journal. Le contenu des PDF suit la langue choisie dans les paramètres.

![Le module Rapports PDF](images/fr/reports.png)

![La saisie du budget prévisionnel](images/fr/budget.png)

# Paramètres et Thème

Ces préférences sont propres à votre ordinateur.

- **Langue** : français, néerlandais, allemand ou anglais. Les textes par défaut créés ensuite suivent la langue choisie.
- **Thème Visuel** : clair, sombre ou haute lisibilité (contraste renforcé).
- **Échelle des polices** : normale, grande ou très grande.
- **Densité d'affichage** : confortable ou compacte.
- **Rappels d'échéance** : affiche, à l'ouverture d'un exercice, les formalités légales en retard.
- **Raccourcis (F1)** : affiche la liste des raccourcis clavier.

![Les paramètres et le thème](images/fr/settings.png)

# Bonnes pratiques

- **Enregistrez souvent** (Ctrl+S) et faites une **Sauvegarde Cloud** régulière, sur un support différent de votre ordinateur.
- **Joignez une pièce justificative** à chaque écriture, au moment de l'encodage ou avec le glisser-déposer.
- **Importez vos extraits bancaires chaque mois** et vérifiez les écarts de solde signalés.
- **Gelez l'exercice** une fois les comptes approuvés.
- **Notez votre mot de passe** de sauvegarde en lieu sûr.

# Dépannage

**Un message indique qu'un exercice est requis.**
L'action demande un exercice ouvert. Cliquez sur **Ouvrir** ou **Nouveau**.

**Un message indique que l'exercice est gelé.**
L'exercice est en lecture seule. Dégelez-le avec l'entrée **Exercice gelé** du menu **Fichier**, faites votre modification, puis gelez-le à nouveau.

**Un fichier ne s'ouvre pas, ou ASB€L parle de fichiers corrompus.**
ASB€L n'ouvre pas un conteneur douteux, pour ne rien perdre. S'il existe un fichier `.bak` à côté, renommez-le en `.asbel` et ouvrez-le.

**Un fichier utilise une version du format inconnue.**
Il a été créé avec une version plus récente d'ASB€L. Installez la dernière version.

**Le mot de passe d'une sauvegarde est refusé.**
Vérifiez les majuscules et les chiffres. Le message est le même si le fichier est abîmé. Sans le bon mot de passe, la sauvegarde ne peut pas être récupérée.

**L'e-mail d'appel de cotisation ou de convocation ne s'ouvre pas.**
ASB€L utilise votre logiciel de messagerie par défaut. Il doit être configuré. Une convocation n'est enregistrée que si l'e-mail a pu s'ouvrir.

**Un paiement n'est pas reconnu automatiquement.**
Le virement doit porter la communication structurée du bon ou de l'appel de cotisation, et avoir été importé dans le journal. Si le montant diffère, la commande passe en **Montant à vérifier** : contrôlez-la à la main.

**Des écritures sont en rouge dans le journal.**
Le solde de l'extrait bancaire ne suit pas celui du journal. Cherchez une opération manquante ou en double, puis utilisez **Marquer vérifié**.

**Un module n'est pas disponible.**
Vous avez ouvert un fichier nomade `.pasbel` : seuls les campagnes et le comptoir y sont disponibles. Ouvrez l'exercice complet pour les autres modules.

# Raccourcis clavier

| Raccourci | Action |
|---|---|
| Ctrl+N | Créer ou encoder un nouvel élément dans le module actif |
| Ctrl+F | Rechercher et filtrer dans le livre-journal |
| Ctrl+S | Enregistrer l'exercice |
| Ctrl+O | Ouvrir un exercice |
| Ctrl+Shift+N | Créer un nouvel exercice |
| F1 ou Ctrl+H | Ouvrir l'aide |
| Ctrl+1 à Ctrl+0 | Passer directement à l'un des dix modules |

![La liste des raccourcis clavier](images/fr/shortcuts.png)
