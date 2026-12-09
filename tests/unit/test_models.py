"""
Tests unitaires pour les Modèles Typés (core/models/) et PCMNManager
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest
from decimal import Decimal
from core.models import (
    EcritureComptable, MembreASBL, EcheanceLegale, CommandeCampagne,
    ProduitCatalogue, TicketVente, SessionComptoir,
    ResolutionAG, AssembleeGenerale, BienImmobilise, ModeleImportationCSV
)
from core.managers.pcmn import PCMNManager

class TestModels(unittest.TestCase):

    def test_ecriture_comptable_decimal(self):
        ecr = EcritureComptable(
            tiers="Proximus",
            motif="Abonnement internet",
            depense=Decimal("54.30")
        )
        self.assertIsInstance(ecr.depense, Decimal)
        self.assertEqual(ecr.depense, Decimal("54.30"))
        self.assertFalse(ecr.est_recette)
        self.assertEqual(ecr.montant_net, Decimal("-54.30"))

        d = ecr.to_dict()
        self.assertEqual(d["depense"], 54.30)
        
        ecr2 = EcritureComptable.from_dict(d)
        self.assertIsInstance(ecr2.depense, Decimal)
        self.assertEqual(ecr2.depense, Decimal("54.30"))

    def test_membre_asbl_decimal(self):
        m = MembreASBL(nom="Dupont Marc", cotisation_montant=Decimal("30.00"))
        self.assertIsInstance(m.cotisation_montant, Decimal)
        self.assertEqual(m.cotisation_montant, Decimal("30.00"))

    def test_pcmn_manager_detection(self):
        c1 = PCMNManager.detect_pcmn_code("Cotisation membre effectif", is_recipe=True)
        self.assertEqual(c1, "700000")

        c2 = PCMNManager.detect_pcmn_code("Frais de compte bancaire", is_recipe=False)
        self.assertEqual(c2, "650000")

    def test_comptoir_models(self):
        prod = ProduitCatalogue(name="Pain saucisse", price=Decimal("4.50"))
        self.assertEqual(prod.price, Decimal("4.50"))
        self.assertEqual(prod.to_dict()["price"], 4.50)

        tkt = TicketVente(ticket_id="TKT-001", total=Decimal("12.00"))
        self.assertEqual(tkt.total, Decimal("12.00"))

        sess = SessionComptoir(
            event_name="Bar Fête",
            fond_caisse_initial=Decimal("100.00"),
            fond_caisse_final_compte=Decimal("250.00"),
            total_recettes_cash=Decimal("150.00")
        )
        self.assertEqual(sess.solde_theorique_cash, Decimal("250.00"))
        self.assertEqual(sess.ecart_caisse, Decimal("0.00"))

    def test_gouvernance_models(self):
        res = ResolutionAG(titre="Approbation des comptes 2025")
        self.assertEqual(res.statut, "Approuvée")
        ag = AssembleeGenerale(type_ag="AGO", membres_presents=15)
        self.assertEqual(ag.membres_presents, 15)

    def test_immobilisation_model(self):
        bien = BienImmobilise(
            designation="Projecteur HD",
            valeur_acquisition=Decimal("1500.00"),
            duree_amortissement_annees=5
        )
        self.assertEqual(bien.dotation_annuelle, Decimal("300.00"))

    def test_import_preset_model(self):
        preset = ModeleImportationCSV(name="Beobank", delimiter=";")
        self.assertEqual(preset.name, "Beobank")
        self.assertEqual(preset.delimiter, ";")

if __name__ == '__main__':
    unittest.main()
