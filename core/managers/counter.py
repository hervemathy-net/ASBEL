"""
CounterManager — Gestionnaire Métier du Comptoir, Caisse Enregistreuse et Ventes Directes
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime, logging
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Any, Optional, Tuple

from core.storage.session import SessionManager
from core.models.comptoir import SessionComptoir, TicketVente, ProduitCatalogue
from core.models.ecriture import EcritureComptable
from core.managers.pcmn import PCMNManager

logger = logging.getLogger("ASBEL.CounterManager")

class CounterManager:
    """
    Gestionnaire centralisé pour la caisse enregistreuse, les ventes directes de buvette/comptoir,
    l'arrêté de caisse quotidien et la comptabilisation automatique des recettes.
    """

    @classmethod
    def get_caisse_file_path(cls) -> Path:
        return SessionManager.get_path("caisse.json")

    @classmethod
    def get_session_file_path(cls) -> Path:
        return SessionManager.get_path("caisse_session.json")

    @classmethod
    def load_session_config(cls) -> Dict[str, Any]:
        p = cls.get_session_file_path()
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        return data
            except Exception as err:
                logger.warning(f"Impossible de lire caisse_session.json : {err}")
        
        return {
            "evenement": "Activité ASBL",
            "formule": "tickets",
            "fond_initial": 100.0,
            "statut": "fermee"
        }

    @classmethod
    def save_session_config(cls, config: Dict[str, Any]):
        p = cls.get_session_file_path()
        try:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Erreur d'écriture caisse_session.json : {err}")

    @classmethod
    def load_tickets(cls) -> List[TicketVente]:
        p = cls.get_caisse_file_path()
        tickets = []
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    raw_data = json.load(f)
                    if isinstance(raw_data, list):
                        for item in raw_data:
                            tickets.append(TicketVente.from_dict(item))
            except Exception as err:
                logger.warning(f"Impossible de lire caisse.json : {err}")
        return tickets

    @classmethod
    def save_tickets(cls, tickets: List[TicketVente]):
        p = cls.get_caisse_file_path()
        try:
            data = [t.to_dict() if isinstance(t, TicketVente) else t for t in tickets]
            with open(p, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Erreur d'écriture caisse.json : {err}")

    @classmethod
    def open_session(cls, evenement: str, formule: str = "tickets", fond_initial: Decimal = Decimal("100.00")) -> Dict[str, Any]:
        config = {
            "evenement": str(evenement or "Activité Comptoir").strip(),
            "formule": formule if formule in ["tickets", "produits"] else "tickets",
            "fond_initial": float(Decimal(str(fond_initial or "100.00")).quantize(Decimal("0.01"))),
            "statut": "ouverte",
            "date_ouverture": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        cls.save_session_config(config)
        logger.info(f"Session de caisse ouverte : {config['evenement']} (Fond initial: {config['fond_initial']} €)")
        return config

    @classmethod
    def add_ticket(cls, description: str, montant: Decimal, mode_encaissement: str = "Cash", nb_tickets: int = 1) -> TicketVente:
        tickets = cls.load_tickets()
        num_ticket = f"TK-{len(tickets) + 1:04d}"
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        ticket = TicketVente(
            ticket_id=num_ticket,
            timestamp=now_str,
            mode=str(mode_encaissement or "Cash").strip(),
            total=Decimal(str(montant or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            detail=str(description or "Vente comptoir").strip(),
            quantite_tickets=max(1, int(nb_tickets))
        )
        tickets.append(ticket)
        cls.save_tickets(tickets)
        logger.info(f"Ticket enregistré : {num_ticket} - {ticket.montant} € ({ticket.mode})")
        return ticket

    @classmethod
    def calculate_totals(cls) -> Dict[str, Any]:
        cfg = cls.load_session_config()
        tickets = cls.load_tickets()
        
        fond_init = Decimal(str(cfg.get("fond_initial", 100.0))).quantize(Decimal("0.01"))
        cash_total = Decimal("0.00")
        qr_total = Decimal("0.00")
        nb_cash = 0
        nb_qr = 0

        for t in tickets:
            m = t.montant if isinstance(t, TicketVente) else Decimal(str(t.get("montant", 0)))
            mode_txt = t.mode if isinstance(t, TicketVente) else str(t.get("mode", ""))
            if "QR" in mode_txt or "SEPA" in mode_txt or "Banque" in mode_txt:
                qr_total += m
                nb_qr += 1
            else:
                cash_total += m
                nb_cash += 1

        grand_total = cash_total + qr_total
        solde_theorique_caisse = fond_init + cash_total

        return {
            "evenement": cfg.get("evenement", "Comptoir"),
            "statut": cfg.get("statut", "fermee"),
            "fond_initial": fond_init,
            "cash_total": cash_total,
            "qr_total": qr_total,
            "grand_total": grand_total,
            "solde_theorique_caisse": solde_theorique_caisse,
            "nb_tickets_total": len(tickets),
            "nb_tickets_cash": nb_cash,
            "nb_tickets_qr": nb_qr
        }

    @classmethod
    def close_session(cls, comptage_especes_reel: Decimal) -> Dict[str, Any]:
        totals = cls.calculate_totals()
        reel = Decimal(str(comptage_especes_reel or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        solde_theo = totals["solde_theorique_caisse"]
        ecart = reel - solde_theo

        cfg = cls.load_session_config()
        cfg["statut"] = "fermee"
        cfg["date_cloture"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cfg["comptage_reel"] = float(reel)
        cfg["ecart"] = float(ecart)
        cls.save_session_config(cfg)

        recette_nette = totals["cash_total"]
        code_pcmn = PCMNManager.detect_pcmn_code("Ventes, Buvette, Comptoir et Événements", is_recipe=True)
        
        ecriture_recette = EcritureComptable(
            date=datetime.date.today().strftime("%Y-%m-%d"),
            tiers="Clients Comptoir / Buvette",
            motif=f"Recette Caisse Event '{cfg.get('evenement')}'",
            categorie="Comptoir",
            pcmn_code=code_pcmn,
            recette=recette_nette,
            depense=Decimal("0.00"),
            compte="Caisse",
            note=f"Clôture Caisse. Espèces comptées: {reel:.2f} € (Écart: {ecart:+.2f} €)",
            pj="—"
        )

        logger.info(f"Session caisse fermée. Recette cash : {recette_nette} €, Écart: {ecart} €")

        return {
            "summary": totals,
            "comptage_reel": reel,
            "ecart": ecart,
            "ecriture_journal": ecriture_recette
        }
