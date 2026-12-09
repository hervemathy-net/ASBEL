"""
HelpManager — Gestionnaire Centralisé de l'Aide Contextuelle, des Guides Réglementaires et des Raccourcis Clavier
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.qt_compat import (
    QT_AVAILABLE,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    Qt,
    QTextEdit,
    QVBoxLayout,
)

HELP_TOPICS = {
    "guide_general": {
        "title": "📚 Guide Général de Gestion des Nano-ASBL",
        "icon": "book-open",
        "content": """
<h3><b>Présentation Générale d'ASB€L</b></h3>
<p><b>ASB€L</b> est une application complète et 100% hors-ligne conçue spécifiquement pour simplifier la comptabilité en partie simple et les obligations administratives des petites associations belges (Nano-ASBL / CSA).</p>
<hr>
<h4><b>Principes Clés de la Comptabilité Simplifiée Belge :</b></h4>
<ul>
  <li><b>Livre-Journal Chronologique :</b> Enregistre toutes les opérations financières (recettes et dépenses) par ordre de date.</li>
  <li><b>Pièces Justificatives Obligatoires :</b> Chaque recette ou dépense doit correspondre à une facture, un reçu, une souche bancaire ou une fiche justificative.</li>
  <li><b>Annexes Légales Annuelles (AR CSA) :</b>
    <ul>
      <li><b>Annexe 8 :</b> Compte de résultats (synthèse des recettes et dépenses de l'exercice).</li>
      <li><b>Annexe 7 :</b> État du patrimoine (situation des avoirs banques, caisses, créances et dettes).</li>
    </ul>
  </li>
</ul>
<p><i>💡 Toutes vos données sont stockées localement dans des conteneurs sécurisés <b>.asbel</b>. Aucune donnée ne quitte votre ordinateur.</i></p>
""",
    },
    "raccourcis": {
        "title": "⌨️ Raccourcis Clavier et Navigation Rapide",
        "icon": "keyboard",
        "content": """
<h3><b>Raccourcis Clavier Principaux d'ASB€L</b></h3>
<p>Gagnez un temps précieux lors de vos encodages grâce aux combinaisons de touches ci-dessous :</p>
<ul>
  <li><b>Ctrl + N :</b> Créer / Encoder immédiatement une nouvelle écriture ou fiche dans le module actif.</li>
  <li><b>Ctrl + F :</b> Ouvrir la recherche globale et les filtres avancés du Livre-Journal.</li>
  <li><b>Ctrl + S :</b> Enregistrer l'exercice comptable actif sous forme de conteneur <b>.asbel</b>.</li>
  <li><b>Ctrl + O :</b> Ouvrir et charger un conteneur d'exercice <b>.asbel</b>.</li>
  <li><b>Ctrl + Shift + N :</b> Lancer l'assistant de création d'un nouvel exercice comptable.</li>
  <li><b>F1 ou Ctrl + H :</b> Ouvrir ce guide d'aide et le récapitulatif interactif.</li>
  <li><b>Ctrl + 1 à Ctrl + 0 :</b> Basculer directement vers les 10 modules d'ASB€L.</li>
</ul>
<p><i>💡 Cliquez sur le bouton 'Raccourcis' ci-dessous pour ouvrir la grille complète des raccourcis enregistrés.</i></p>
""",
    },
    "tva": {
        "title": "💶 Régime de Franchise TVA (Art. 56bis)",
        "icon": "pie-chart",
        "content": """
<h3><b>Régime de Franchise pour Petites Entreprises et ASBL (Art. 56bis C.TVA)</b></h3>
<p>Le régime de franchise TVA permet aux petites ASBL de ne pas facturer de TVA à leurs membres ou clients et de ne pas déposer de déclarations trimestrielles.</p>
<hr>
<h4><b>Règles Réglementaires Belges :</b></h4>
<ul>
  <li><b>Seuil Légal :</b> Chiffre d'affaires annuel soumis < <b>25 000,00 € / an</b>.</li>
  <li><b>Obligation d'Information :</b> Mention obligatoire sur les factures et reçus : <i>« Régime particulier de franchise des petites entreprises, TVA non applicable »</i>.</li>
  <li><b>Listing Annuel des Clients :</b> Déclaration annuelle (avant le 31 mars) récapitulant les assujettis belges ayant acheté pour plus de 250 € sur l'année.</li>
</ul>
<p><i>⚠️ En cas de dépassement du seuil de 25 000 €, l'ASBL doit immédiatement contacter son bureau TVA pour basculer sous le régime normal.</i></p>
""",
    },
    "ipm": {
        "title": "🏛️ Taxe sur le Patrimoine des ASBL (IPM)",
        "icon": "building",
        "content": """
<h3><b>Impôt des Personnes Morales (IPM) et Taxe sur le Patrimoine</b></h3>
<p>Toute ASBL belge résidente est soumise à la déclaration annuelle à l'Impôt des Personnes Morales (IPM) et à la taxe annuelle sur les avoirs de l'association.</p>
<hr>
<h4><b>Seuils et Exonération Légale :</b></h4>
<ul>
  <li><b>Seuil d'Exonération Légitime :</b> Patrimoine net global au 31/12 < <b>50 000,00 €</b>. Si votre patrimoine est sous ce seuil, aucune taxe n'est due.</li>
  <li><b>Taux de Taxe (si > 50k €) :</b>
    <ul>
      <li>Tranche de 50 000 € à 250 000 € : <b>0,15 %</b> par an.</li>
      <li>Tranche de 250 000 € à 500 000 € : <b>0,25 %</b> par an.</li>
      <li>Tranche > 500 000 € : <b>0,45 %</b> par an.</li>
    </ul>
  </li>
  <li><b>Échéance Légale :</b> Déclaration à souscrire annuellement avant le 31 mars sur le portail Myminfin (SPF Finances).</li>
</ul>
""",
    },
    "ubo": {
        "title": "⚖️ Registre UBO et Publication au Moniteur Belge",
        "icon": "shield-check",
        "content": """
<h3><b>Formalités Légales : Registre UBO et Moniteur Belge</b></h3>
<p>Chaque changement dans l'administration ou la gouvernance d'une ASBL impose des démarches obligatoires auprès des autorités belges.</p>
<hr>
<h4><b>1. Registre UBO (Bénéficiaires Effectifs) :</b></h4>
<ul>
  <li>Toute ASBL doit encoder ses administrateurs et membres effectifs clés sur le registre UBO (SPF Finances).</li>
  <li><b>Confirmation Annuelle :</b> Confirmation obligatoire au moins une fois par an (avant le 31 décembre) sur Myminfin, même en l'absence de changement.</li>
  <li><b>Modification sous 30 jours :</b> Tout remplacement d'administrateur doit être mis à jour dans les 30 jours.</li>
</ul>
<h4><b>2. Publications au Moniteur Belge (Greffe du Tribunal d'Entreprise) :</b></h4>
<ul>
  <li>Toute modification de statuts, changement d'administrateur ou transfert de siège social doit faire l'objet du formulaire I (Volet B) déposé au Greffe.</li>
</ul>
""",
    },
    "volontaires": {
        "title": "🤝 Defraiements et Indemnités des Volontaires",
        "icon": "users",
        "content": """
<h3><b>Plafonds Légaux des Defraiements Forfaitaires de Volontaires</b></h3>
<p>Les ASBL peuvent indemniser forfaitairement leurs volontaires bénévoles sans cotisations sociales ONSS ni précompte professionnel, à condition de respecter strictly les plafonds réglementaires.</p>
<hr>
<h4><b>Plafonds Réglés pour l'Exercice en Cours :</b></h4>
<ul>
  <li><b>Plafond Journalier :</b> Maximum <b>41,48 € / jour</b> par volontaire.</li>
  <li><b>Plafond Annuel Global :</b> Maximum <b>1 659,29 € / an</b> par volontaire (toutes associations confondues).</li>
  <li><b>Registre Obligatoire :</b> L'ASBL doit tenir la liste nominative des volontaires défrayés avec les dates et montants versés.</li>
</ul>
<p><i>⚠️ Tout dépassement entraîne la soumission de la TOTALITÉ des défraiements aux cotisations sociales ONSS et à l'impôt !</i></p>
""",
    },
    "exercices": {
        "title": "📦 Gestion des Exercices Comptables (.asbel)",
        "icon": "archive",
        "content": """
<h3><b>Fonctionnement des Conteneurs d'Exercice .asbel</b></h3>
<p>Chaque année comptable d'une ASBL fait l'objet d'un fichier conteneur autonome d'extension <b>.asbel</b>.</p>
<hr>
<h4><b>Fonctionnalités Principales :</b></h4>
<ul>
  <li><b>Archivage Autonome :</b> Le conteneur regroupe les écritures du journal, les fiches membres, les modèles CSV, la configuration et les pièces justificatives numérisées.</li>
  <li><b>Gel d'Exercice (Lecture seule) :</b> Lorsque les comptes annuels sont approuvés en Assemblée Générale, geler l'exercice empêche toute modification accidentelle des écritures.</li>
  <li><b>Report à Nouveau Automatique :</b> Lors de la création de l'exercice N+1, l'assistant calcule automatiquement les soldes de clôture de banque et de caisse pour les reporter au 1er janvier.</li>
</ul>
""",
    },
}


class HelpManager:
    """
    Gestionnaire centralisé pour afficher les aides contextuelles,
    les fiches réglementaires belges et les raccourcis clavier.
    """

    @classmethod
    def get_topic_info(cls, topic_key: str) -> dict:
        return HELP_TOPICS.get(topic_key, HELP_TOPICS.get("guide_general"))

    @classmethod
    def show_help_dialog(cls, parent_widget, initial_topic: str = "guide_general"):
        """
        Affiche une fenêtre modale récapitulative et interactive de tous les guides
        d'aide d'ASB€L avec navigation par sujets.
        """
        if not QT_AVAILABLE:
            return

        from ui.managers.dialog import DialogManager
        from ui.managers.factory import create_button
        from ui.managers.shortcut import ShortcutManager

        dlg = DialogManager.create_dialog(parent_widget, "Guide Réglementaire et Aide Contextuelle ASB€L", min_width=820, min_height=560)

        main_lay = QVBoxLayout(dlg)
        main_lay.setContentsMargins(18, 18, 18, 18)
        main_lay.setSpacing(12)

        hdr = QLabel("<b>📚 Centre d'Aide et Guides Réglementaires des ASBL</b>")
        hdr.setObjectName("viewTitle")
        main_lay.addWidget(hdr)

        body_lay = QHBoxLayout()
        body_lay.setSpacing(14)

        # Liste latérale des sujets
        topic_list = QListWidget(dlg)
        topic_list.setFixedWidth(250)

        topic_keys = list(HELP_TOPICS.keys())
        selected_row = 0

        for idx, key in enumerate(topic_keys):
            info = HELP_TOPICS[key]
            item = QListWidgetItem(info["title"])
            item.setData(Qt.UserRole, key)
            topic_list.addItem(item)
            if key == initial_topic:
                selected_row = idx

        topic_list.setCurrentRow(selected_row)
        body_lay.addWidget(topic_list)

        # Zone d'affichage du texte d'aide HTML
        txt_display = QTextEdit(dlg)
        txt_display.setReadOnly(True)
        txt_display.setStyleSheet("font-size: 13px; line-height: 1.5; padding: 12px;")

        def update_content():
            cur_item = topic_list.currentItem()
            if cur_item:
                t_key = cur_item.data(Qt.UserRole)
                t_info = HELP_TOPICS.get(t_key, {})
                txt_display.setHtml(t_info.get("content", ""))

        topic_list.currentRowChanged.connect(lambda _: update_content())
        update_content()

        body_lay.addWidget(txt_display, 1)
        main_lay.addLayout(body_lay, 1)

        btn_bar = QHBoxLayout()

        btn_sc = create_button(
            "⌨️ Voir tous les Raccourcis (F1)",
            role="secondary",
            icon="eye",
            on_click=lambda: (dlg.accept(), ShortcutManager.show_shortcuts_dialog(parent_widget)),
        )
        btn_close = create_button("Fermer", role="cancel", icon="close", on_click=dlg.accept)

        btn_bar.addWidget(btn_sc)
        btn_bar.addStretch()
        btn_bar.addWidget(btn_close)
        main_lay.addLayout(btn_bar)

        dlg.exec()

    @classmethod
    def create_help_button(
        cls, parent_widget, topic_key: str = "guide_general", text: str = "Aide ?", tooltip: str = "Consulter l'aide contextuelle"
    ) -> QPushButton:
        """
        Crée un bouton d'aide compact '?' connecté directement au sujet d'aide spécifié.
        """
        from ui.managers.factory import create_button

        btn = create_button(text, role="secondary", icon="eye", tooltip=tooltip, on_click=lambda: cls.show_help_dialog(parent_widget, topic_key))
        btn.setStyleSheet("min-height: 26px; max-height: 28px; padding: 2px 10px; font-size: 11.5px;")
        return btn

    @classmethod
    def attach_tooltip(cls, widget, help_text: str):
        """Attache une bulle d'aide textuelle à un composant Qt."""
        if widget and hasattr(widget, "setToolTip"):
            widget.setToolTip(help_text)
