"""
Tests unitaires pour le générateur de QR Code SEPA.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest

from core.sepa.qr_generator import PureQRCode, generer_sepa_qr

# Jeu de données fictif et fixe : les tests doivent être déterministes.
IBAN_TEST = "BE68 0012 3456 7803"
NOM_TEST = "École ASBL"


class TestSEPA(unittest.TestCase):
    def test_sepa_payload(self):
        sepa = generer_sepa_qr(IBAN_TEST, NOM_TEST, 50.0, "Cotisation 2026")
        self.assertIn("BE68001234567803", sepa["payload"])

    def test_payload_format_epc(self):
        """Le payload respecte la structure EPC : service tag, version, IBAN sans espaces, montant."""
        sepa = generer_sepa_qr(IBAN_TEST, NOM_TEST, 50.0, "Cotisation 2026")
        lignes = sepa["payload"].split("\n")
        self.assertEqual(lignes[0], "BCD")
        self.assertEqual(lignes[1], "002")
        self.assertEqual(lignes[3], "SCT")
        self.assertEqual(lignes[5], "Ecole ASBL")  # accent supprimé
        self.assertEqual(lignes[6], "BE68001234567803")
        self.assertEqual(lignes[7], "EUR50.00")
        self.assertEqual(lignes[9], "")  # pas de communication structurée
        self.assertEqual(lignes[10], "Cotisation 2026")  # communication libre

    def test_communication_structuree(self):
        """Une communication structurée (VCS) est placée dans le champ dédié."""
        vcs = "+++202/6000/00125+++"
        sepa = generer_sepa_qr(IBAN_TEST, NOM_TEST, 12.5, vcs)
        lignes = sepa["payload"].split("\n")
        self.assertEqual(lignes[7], "EUR12.50")
        self.assertEqual(lignes[9], vcs)
        self.assertEqual(lignes[10], "")

    def test_montant_nul_remplace_par_un_centime(self):
        """Un montant nul est remplacé par EUR0.01 (le format EPC exige un montant positif)."""
        sepa = generer_sepa_qr(IBAN_TEST, NOM_TEST, 0.0, "Don libre")
        self.assertEqual(sepa["montant"], "EUR0.01")

    def test_matrice_carree_et_motifs_reperage(self):
        """La matrice est carrée (taille 21 + 4 x (version - 1)) et porte les 3 motifs de repérage."""
        matrice = generer_sepa_qr(IBAN_TEST, NOM_TEST, 50.0, "Cotisation 2026")["matrix"]
        taille = len(matrice)
        self.assertGreaterEqual(taille, 21)
        self.assertEqual((taille - 21) % 4, 0)
        for ligne in matrice:
            self.assertEqual(len(ligne), taille)

        # Aucune case ne doit rester indéterminée (None)
        self.assertTrue(all(case is not None for ligne in matrice for case in ligne))

        # Coins des motifs de repérage : haut-gauche, haut-droite, bas-gauche
        for r, c in [(0, 0), (0, taille - 7), (taille - 7, 0)]:
            self.assertTrue(matrice[r][c])  # coin du carré extérieur
            self.assertTrue(matrice[r + 3][c + 3])  # centre du motif
            self.assertFalse(matrice[r + 1][c + 1])  # anneau clair intérieur

    def test_generation_deterministe(self):
        """Deux appels avec les mêmes données produisent exactement la même matrice."""
        m1 = generer_sepa_qr(IBAN_TEST, NOM_TEST, 50.0, "Cotisation 2026")["matrix"]
        m2 = generer_sepa_qr(IBAN_TEST, NOM_TEST, 50.0, "Cotisation 2026")["matrix"]
        self.assertEqual(m1, m2)

    def test_donnees_differentes_matrices_differentes(self):
        """Des données différentes donnent une matrice différente."""
        m1 = generer_sepa_qr(IBAN_TEST, NOM_TEST, 50.0, "Cotisation 2026")["matrix"]
        m2 = generer_sepa_qr(IBAN_TEST, NOM_TEST, 75.0, "Cotisation 2026")["matrix"]
        self.assertNotEqual(m1, m2)

    def test_encode_text_version_minimale(self):
        """Un texte court tient dans la version 1 (matrice 21 x 21)."""
        matrice = PureQRCode.encode_text("ASBEL", ecc="M")
        self.assertEqual(len(matrice), 21)


if __name__ == "__main__":
    unittest.main()
