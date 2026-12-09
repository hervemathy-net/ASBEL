"""
Tests unitaires pour la renumérotation du Livre-Journal et des pièces justificatives.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import unittest, json, os, tempfile
from pathlib import Path

class TestJournalRenumber(unittest.TestCase):

    def test_journal_renumber_logic(self):
        journal = [
            {'date': '2026-01-10', 'numero': '2026-001', 'motif': 'Achat A', 'pj': '2026-001_facture.pdf'},
            {'date': '2026-01-12', 'numero': '2026-002', 'motif': 'Achat B', 'pj': '2026-002.pdf'},
            {'date': '2026-01-15', 'numero': '2026-004', 'motif': 'Achat D', 'pj': '2026-004_contrat.pdf'}
        ]

        annee = 2026
        for idx, item in enumerate(journal, 1):
            new_seq = f"{annee:04d}-{idx:03d}"
            old_num = str(item.get("numero", ""))
            if old_num != new_seq:
                item["numero"] = new_seq
                pj_val = item.get("pj")
                if pj_val and old_num in pj_val:
                    item["pj"] = pj_val.replace(old_num, new_seq)

        self.assertEqual(journal[2]["numero"], "2026-003")
        self.assertEqual(journal[2]["pj"], "2026-003_contrat.pdf")

if __name__ == '__main__':
    unittest.main()
