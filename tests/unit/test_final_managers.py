"""
Tests unitaires pour CounterManager, MemberManager et SearchFilterManager
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, tempfile, os
from decimal import Decimal
from pathlib import Path

from core.storage.session import SessionManager
from core.managers.counter import CounterManager
from core.managers.member import MemberManager
from core.models.membre import MembreASBL
from core.models.comptoir import TicketVente, SessionComptoir, ProduitCatalogue
from core.models.ecriture import EcritureComptable
from core.models.immobilisation import BienImmobilise
from ui.managers.filter import SearchFilterManager

class TestFinalManagers(unittest.TestCase):

    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp(prefix="asbel_test_final_mgrs_")
        SessionManager.set_session_dir(self.tmp_dir)

    def tearDown(self):
        SessionManager.cleanup()

    def test_property_setters_no_error(self):
        """Vérifie qu'aucun objet ne lève d'AttributeError 'object has no setter' lors de l'assignation de propriétés."""
        ecr = EcritureComptable()
        ecr.est_recette = True
        ecr.montant_net = Decimal("100.00")
        self.assertEqual(ecr.recette, Decimal("100.00"))

        tv = TicketVente()
        tv.numero = "T100"
        tv.horodatage = "2026-03-01 12:00:00"
        tv.montant = Decimal("15.50")
        tv.description = "Buvette"
        self.assertEqual(tv.ticket_id, "T100")
        self.assertEqual(tv.total, Decimal("15.50"))

        sc = SessionComptoir()
        sc.total_recettes_globales = Decimal("200.00")
        sc.solde_theorique_cash = Decimal("150.00")
        sc.ecart_caisse = Decimal("0.00")

        bi = BienImmobilise("Projecteur")
        bi.dotation_annuelle = Decimal("50.00")

    def test_counter_manager_session_and_tickets(self):
        # Open session
        cfg = CounterManager.open_session("Fête Annuelle", formule="tickets", fond_initial=Decimal("150.00"))
        self.assertEqual(cfg["evenement"], "Fête Annuelle")
        self.assertEqual(cfg["statut"], "ouverte")

        # Add tickets
        t1 = CounterManager.add_ticket("Buvette 2 bières", Decimal("6.00"), mode_encaissement="Cash", nb_tickets=2)
        t2 = CounterManager.add_ticket("Repas traiteur", Decimal("25.00"), mode_encaissement="QR Code SEPA", nb_tickets=1)

        self.assertEqual(t1.montant, Decimal("6.00"))
        self.assertEqual(t2.montant, Decimal("25.00"))

        # Calculate totals
        totals = CounterManager.calculate_totals()
        self.assertEqual(totals["cash_total"], Decimal("6.00"))
        self.assertEqual(totals["qr_total"], Decimal("25.00"))
        self.assertEqual(totals["grand_total"], Decimal("31.00"))
        self.assertEqual(totals["solde_theorique_caisse"], Decimal("156.00"))

        # Close session
        close_res = CounterManager.close_session(comptage_especes_reel=Decimal("156.00"))
        self.assertEqual(close_res["ecart"], Decimal("0.00"))
        self.assertEqual(close_res["ecriture_journal"].recette, Decimal("6.00"))
        self.assertEqual(close_res["ecriture_journal"].compte, "Caisse")

    def test_member_manager_crud_and_pdf(self):
        # Add members
        m1 = MembreASBL(nom="Dubois Jean", qualite="Membre Effectif", email="jean@example.com", cotisation_montant=Decimal("30.00"), statut_cotisation="Payé")
        m2 = MembreASBL(nom="Laurent Sophie", qualite="Administrateur", email="sophie@example.com", cotisation_montant=Decimal("50.00"), statut_cotisation="En attente")

        MemberManager.add_member(m1)
        MemberManager.add_member(m2)

        loaded = MemberManager.load_members()
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0].nom, "Dubois Jean")

        # Calculate stats
        stats = MemberManager.calculate_stats()
        self.assertEqual(stats["total_membres"], 2)
        self.assertEqual(stats["total_cotisations_encaissees"], Decimal("30.00"))
        self.assertEqual(stats["total_cotisations_en_attente"], Decimal("50.00"))

        # Generate Register PDF
        reg_pdf = SessionManager.get_path("registre_membres.pdf")
        res_p1 = MemberManager.generate_official_register_pdf(str(reg_pdf))
        self.assertTrue(os.path.exists(res_p1))

        # Generate Dues Call PDF
        dues_pdf = SessionManager.get_path("appel_cotisation.pdf")
        res_p2 = MemberManager.generate_dues_call_pdf(m1, str(dues_pdf))
        self.assertTrue(os.path.exists(res_p2))

    def test_search_filter_manager(self):
        dataset = [
            {"date": "2026-01-15", "tiers": "Proximus", "motif": "Abonnement internet", "compte": "Banque", "recette": 0.0, "depense": 45.00},
            {"date": "2026-02-10", "tiers": "Delhaize", "motif": "Achats fournitures", "compte": "Caisse", "recette": 0.0, "depense": 12.50},
            {"date": "2026-03-01", "tiers": "Dupont Marc", "motif": "Cotisation membre", "compte": "Banque", "recette": 30.00, "depense": 0.0}
        ]

        # Keyword filter
        res1 = SearchFilterManager.filter_dataset(dataset, keyword="delhaize")
        self.assertEqual(len(res1), 1)
        self.assertEqual(res1[0]["tiers"], "Delhaize")

        # Account filter
        res2 = SearchFilterManager.filter_dataset(dataset, filters={"compte": "Caisse"})
        self.assertEqual(len(res2), 1)
        self.assertEqual(res2[0]["compte"], "Caisse")

        # Date range filter
        res3 = SearchFilterManager.filter_dataset(dataset, filters={"date_min": "2026-02-01", "date_max": "2026-03-31"})
        self.assertEqual(len(res3), 2)

if __name__ == '__main__':
    unittest.main()
