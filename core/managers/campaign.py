"""
CampaignManager — Gestionnaire des Campagnes de Ventes et Commandes
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import logging
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Any, Tuple
from core.models.campagne import CommandeCampagne
from core.utils.validators import valider_communication_structuree

logger = logging.getLogger("ASBEL.CampaignManager")

class CampaignManager:
    """
    Gestionnaire métier pour le traitement des campagnes, des statistiques de commandes
    et du rapprochement automatique par communication structurée (VCS).
    """

    @classmethod
    def calculate_campaign_stats(cls, orders_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calcule la synthèse financière et le suivi des règlements d'une campagne.
        """
        tot_orders = len(orders_list)
        tot_amount = Decimal("0.00")
        paid_amount = Decimal("0.00")
        pending_amount = Decimal("0.00")
        paid_count = 0
        pending_count = 0

        product_breakdown: Dict[str, Decimal] = {}

        for item in orders_list:
            amt = Decimal(str(item.get("montant", item.get("total", 0.0)) or 0.0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            tot_amount += amt

            st = str(item.get("statut", item.get("status", ""))).lower()
            if "payé" in st or "paye" in st or "livré et payé" in st or "livre et paye" in st:
                paid_amount += amt
                paid_count += 1
            else:
                pending_amount += amt
                pending_count += 1

            prod = str(item.get("produit", item.get("article", "Produits divers")))
            product_breakdown[prod] = product_breakdown.get(prod, Decimal("0.00")) + amt

        return {
            "nombre_commandes": tot_orders,
            "montant_total": tot_amount,
            "montant_paye": paid_amount,
            "montant_en_attente": pending_amount,
            "commandes_payees": paid_count,
            "commandes_en_attente": pending_count,
            "ventes_par_produit": product_breakdown
        }

    @classmethod
    def reconcile_vcs_payments(cls, orders_list: List[Dict[str, Any]], journal_data: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
        """
        Compare les écritures bancaires au Livre-Journal avec les communications VCS des commandes.
        Marque automatiquement les commandes comme 'Payé' en cas de correspondance.
        """
        matched_count = 0
        journal_vcs_map: Dict[str, Decimal] = {}

        for op in journal_data:
            rec = Decimal(str(op.get("recette", 0) or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if rec <= Decimal("0.00"):
                continue

            txt = f"{op.get('motif', '')} {op.get('note', '')} {op.get('tiers', '')}"
            import re
            m = re.search(r'\+{3}\s*\d{3}/\d{4}/\d{5}\s*\+{3}', txt)
            if m:
                vcs_clean = m.group(0).replace(" ", "")
                journal_vcs_map[vcs_clean] = rec

        updated_orders = []
        for order in orders_list:
            order_copy = dict(order)
            vcs_ref = str(order_copy.get("vcs", order_copy.get("ref", ""))).replace(" ", "")

            if vcs_ref in journal_vcs_map:
                paid_amt = journal_vcs_map[vcs_ref]
                ord_amt = Decimal(str(order_copy.get("montant", 0.0) or 0.0)).quantize(Decimal("0.01"))

                if paid_amt >= ord_amt and "payé" not in str(order_copy.get("statut", "")).lower():
                    order_copy["statut"] = "Payé"
                    matched_count += 1
                    logger.info(f"Commande {vcs_ref} réconciliée avec succès ({paid_amt} €).")

            updated_orders.append(order_copy)

        return updated_orders, matched_count
