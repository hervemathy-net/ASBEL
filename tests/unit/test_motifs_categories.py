"""
Tests unitaires pour la gestion et l'adaptation dynamique des Motifs et Sous-catégories.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, tempfile, os, json
from ui.dialogs.motifs_dialog import (
    charger_motifs_categories, sauvegarder_motifs_categories,
    ajouter_ou_mettre_a_jour_motif_categorie, DEFAULT_MOTIFS_CATEGORIES
)

class TestMotifsCategories(unittest.TestCase):

    def test_default_motifs_exist(self):
        motifs = charger_motifs_categories()
        self.assertIn("Cotisations", motifs)
        self.assertIn("Événements et Fêtes", motifs)
        self.assertIn("Frais bancaires", motifs)

    def test_ajouter_nouveau_motif_et_categorie(self):
        ajouter_ou_mettre_a_jour_motif_categorie("Subventions", "Subside Région Wallonne")
        motifs = charger_motifs_categories()
        self.assertIn("Subventions", motifs)
        self.assertIn("Subside Région Wallonne", motifs["Subventions"])

if __name__ == '__main__':
    unittest.main()
