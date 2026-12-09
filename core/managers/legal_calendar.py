"""
LegalCalendarManager — Gestionnaire Centralisé des Échéances Légales, Fiscales et Formalités Belges
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json, datetime, re, logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from core.models.echeance import EcheanceLegale
from core.storage.session import SessionManager

logger = logging.getLogger("ASBEL.LegalCalendarManager")

MOIS_FR = {
    "janvier": 1, "fevrier": 2, "février": 2, "mars": 3, "avril": 4,
    "mai": 5, "juin": 6, "juillet": 7, "aout": 8, "août": 8,
    "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12, "décembre": 12
}

DEFAULT_LEGAL_DEADLINES = [
    {"ech": "31 Mars", "titre": "Déclaration Taxe sur le Patrimoine (IPM)", "dest": "SPF Finances", "statut": "À réaliser"},
    {"ech": "31 Mars", "titre": "Listing Clients TVA (Franchise Art. 56bis)", "dest": "SPF Finances (TVA)", "statut": "À réaliser"},
    {"ech": "30 Juin", "titre": "AG Ordinaire d'Approbation des Comptes", "dest": "Membres / AG", "statut": "À réaliser (Prioritaire)"},
    {"ech": "31 Juillet", "titre": "Dépôt Comptes Annuels (Annexe 8 PDF)", "dest": "Greffe Tribunal Entreprise", "statut": "À réaliser"},
    {"ech": "31 Décembre", "titre": "Confirmation Annuelle Registre UBO", "dest": "Registre UBO / Myminfin", "statut": "À réaliser"}
]


class LegalCalendarManager:
    """
    Gestionnaire centralisé pour le calcul dynamiques des dates limites légales,
    le suivi des obligations belges pour Nano-ASBL (AG, Greffe, IPM, UBO, TVA)
    et l'alignement réactif du tableau de bord.
    """

    @classmethod
    def get_default_deadlines(cls, annee: int = 2026) -> List[EcheanceLegale]:
        """Retourne la liste par défaut des échéances légales typées pour l'exercice."""
        return [EcheanceLegale.from_dict(d) for d in DEFAULT_LEGAL_DEADLINES]

    @classmethod
    def load_echeances(cls, annee: int = 2026) -> List[EcheanceLegale]:
        """Charge la liste des échéances depuis le fichier echeances.json du conteneur actif."""
        ech_path = SessionManager.get_path("echeances.json")
        if ech_path.exists():
            try:
                with open(ech_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and data:
                        return [EcheanceLegale.from_dict(x) if isinstance(x, dict) else x for x in data]
            except Exception as err:
                logger.warning(f"Impossible de lire echeances.json: {err}")

        # Si inexistant, initialiser avec les échéances par défaut
        defaults = cls.get_default_deadlines(annee)
        cls.save_echeances(defaults)
        return defaults

    @classmethod
    def save_echeances(cls, echeances: List[EcheanceLegale]) -> bool:
        """Enregistre les échéances légales dans le fichier echeances.json du conteneur actif."""
        ech_path = SessionManager.get_path("echeances.json")
        try:
            raw_list = [e.to_dict() if hasattr(e, "to_dict") else e for e in echeances]
            with open(ech_path, "w", encoding="utf-8") as f:
                json.dump(raw_list, f, indent=2, ensure_ascii=False)
            return True
        except Exception as err:
            logger.error(f"Erreur d'écriture dans echeances.json: {err}")
            return False

    @classmethod
    def add_echeance(cls, titre: str, date_limite: str, dest: str = "Administration", annee: int = 2026) -> List[EcheanceLegale]:
        """Ajoute une nouvelle échéance personnalisée."""
        echeances = cls.load_echeances(annee)
        nouvelle = EcheanceLegale(
            ech=date_limite.strip(),
            titre=titre.strip(),
            dest=dest.strip() or "Interne",
            statut="À réaliser"
        )
        echeances.append(nouvelle)
        cls.save_echeances(echeances)
        return echeances

    @classmethod
    def toggle_echeance_status(cls, index: int, annee: int = 2026) -> List[EcheanceLegale]:
        """Bascule le statut d'une échéance (À réaliser <-> Effectuée)."""
        echeances = cls.load_echeances(annee)
        if 0 <= index < len(echeances):
            item = echeances[index]
            cur_st = str(item.statut or "")
            if "Effectuée" in cur_st or "Conforme" in cur_st:
                item.statut = "À réaliser"
            else:
                item.statut = "Effectuée / Conforme"
            cls.save_echeances(echeances)
        return echeances

    @classmethod
    def is_overdue(cls, echeance: EcheanceLegale, annee_active: int = 2026) -> bool:
        """Détermine si une échéance est en retard au regard de la date du jour."""
        statut = str(echeance.statut or "")
        if any(kw in statut for kw in ["Effectuée", "Conforme", "Exonéré", "fait"]):
            return False

        today = datetime.date.today()
        if annee_active < today.year:
            return True
        if annee_active > today.year:
            return False

        ech_str = str(echeance.ech or "").lower().strip()
        parts = ech_str.split()
        if len(parts) >= 2 and parts[0].isdigit():
            try:
                jour = int(parts[0])
                mois_name = parts[1]
                mois = MOIS_FR.get(mois_name, 0)
                if mois > 0:
                    echeance_date = datetime.date(annee_active, mois, jour)
                    return today > echeance_date
            except Exception as err:
                logger.debug(f"Erreur d'analyse de date d'échéance '{ech_str}': {err}")

        return False

    @classmethod
    def get_overdue_echeances(cls, annee_active: int = 2026) -> List[EcheanceLegale]:
        """Retourne la liste des échéances en retard non effectuées."""
        echeances = cls.load_echeances(annee_active)
        return [e for e in echeances if cls.is_overdue(e, annee_active)]

    @classmethod
    def get_next_upcoming_echeance(cls, annee_active: int = 2026) -> Optional[EcheanceLegale]:
        """Retourne la prochaine échéance prioritaire à réaliser."""
        echeances = cls.load_echeances(annee_active)
        overdues = cls.get_overdue_echeances(annee_active)
        if overdues:
            return overdues[0]

        pending = [e for e in echeances if not any(kw in str(e.statut) for kw in ["Effectuée", "Conforme"])]
        if pending:
            return pending[0]
        return None

    @classmethod
    def get_summary(cls, annee_active: int = 2026) -> Dict[str, Any]:
        """Retourne un résumé synthétique réactif pour le tableau de bord."""
        echeances = cls.load_echeances(annee_active)
        overdues = cls.get_overdue_echeances(annee_active)
        completed = [e for e in echeances if any(kw in str(e.statut) for kw in ["Effectuée", "Conforme"])]
        next_ech = cls.get_next_upcoming_echeance(annee_active)

        return {
            "total_count": len(echeances),
            "completed_count": len(completed),
            "overdue_count": len(overdues),
            "next_title": next_ech.titre if next_ech else "Toutes formalités à jour",
            "next_date": next_ech.ech if next_ech else "—",
            "has_overdue": len(overdues) > 0
        }
