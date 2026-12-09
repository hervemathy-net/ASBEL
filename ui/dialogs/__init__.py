"""
UI Dialogs Package — Dialogues, fenêtres de message et assistants réactifs
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.dialogs.messages import (
    afficher_message_asbel,
    demander_confirmation_asbel,
    saisir_texte_asbel,
    saisir_entier_asbel,
    demander_fichier_asbel
)
from ui.dialogs.exercise_wizard import (
    check_exercise_or_prompt,
    assistant_nouveau_conteneur_qt
)
from ui.dialogs.legal_dialogs import (
    editer_coordonnees_asbel_qt,
    afficher_calendrier_echeances_qt,
    verifier_et_afficher_rappel_echeances_qt
)
from ui.dialogs.detail_dialogs import (
    afficher_piece_justificative,
    afficher_fiche_detaillee_operation
)

from ui.dialogs.motifs_dialog import editer_motifs_categories_dialog, charger_motifs_categories, sauvegarder_motifs_categories, ajouter_ou_mettre_a_jour_motif_categorie
from ui.dialogs.search_dialog import recherche_filtres_journal_dialog

from ui.dialogs.messages import afficher_visuel_modele_dialog, choisir_doublons_a_conserver_dialog
