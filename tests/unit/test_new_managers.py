"""
Tests unitaires pour ExerciseManager, CampaignManager et ExportManager
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, tempfile, os
from decimal import Decimal
from pathlib import Path
from core.managers.exercise import ExerciseManager
from core.managers.campaign import CampaignManager
from ui.managers.export import ExportManager

class TestNewManagers(unittest.TestCase):

    def test_exercise_manager_totals_and_carryover(self):
        journal_data = [
            {"date": "2026-01-15", "recette": 100.0, "depense": 0.0, "mode": "Banque"},
            {"date": "2026-02-10", "recette": 0.0, "depense": 30.0, "mode": "Espèces"}
        ]
        res = ExerciseManager.calculate_totals_and_carryover(
            journal_data,
            initial_bank=Decimal("1000.00"),
            initial_cash=Decimal("50.00")
        )
        self.assertEqual(res["total_recettes"], Decimal("100.00"))
        self.assertEqual(res["total_depenses"], Decimal("30.00"))
        self.assertEqual(res["resultat_net"], Decimal("70.00"))
        self.assertEqual(res["final_banque"], Decimal("1100.00"))
        self.assertEqual(res["final_caisse"], Decimal("20.00"))
        self.assertEqual(res["trésorerie_totale"], Decimal("1120.00"))

    def test_campaign_manager_stats_and_vcs(self):
        orders = [
            {"ref": "+++202/6001/00014+++", "montant": 25.0, "statut": "En attente"},
            {"ref": "+++202/6001/00025+++", "montant": 50.0, "statut": "Payé"}
        ]
        stats = CampaignManager.calculate_campaign_stats(orders)
        self.assertEqual(stats["nombre_commandes"], 2)
        self.assertEqual(stats["montant_total"], Decimal("75.00"))
        self.assertEqual(stats["commandes_payees"], 1)

        journal = [
            {"date": "2026-03-01", "recette": 25.0, "depense": 0.0, "motif": "Paiement +++202/6001/00014+++"}
        ]
        reconciled, count = CampaignManager.reconcile_vcs_payments(orders, journal)
        self.assertEqual(count, 1)
        self.assertEqual(reconciled[0]["statut"], "Payé")

    def test_export_manager_csv(self):
        data = [
            {"Nom": "Dupont", "Ville": "Bruxelles", "Cotisation": 25.0},
            {"Nom": "Martin", "Ville": "Liège", "Cotisation": 30.0}
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f_path = f.name

        try:
            ok = ExportManager.export_to_csv(None, data, f_path)
            self.assertTrue(ok)
            self.assertTrue(os.path.exists(f_path))
            self.assertGreater(os.path.getsize(f_path), 0)
        finally:
            if os.path.exists(f_path):
                os.unlink(f_path)

if __name__ == '__main__':
    unittest.main()
