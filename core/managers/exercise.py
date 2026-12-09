"""
ExerciseManager — Gestionnaire du Cycle de Vie des Exercices Comptables
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json, logging
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from typing import Union, Dict, Any, List

logger = logging.getLogger("ASBEL.ExerciseManager")

class ExerciseManager:
    """
    Gestionnaire centralisé pour la création, le calcul du report à nouveau,
    le gel/clôture et l'évaluation du statut d'exercice.
    """

    @classmethod
    def calculate_totals_and_carryover(cls, journal_data: List[Dict[str, Any]], initial_bank: Decimal = Decimal("0.00"), initial_cash: Decimal = Decimal("0.00")) -> Dict[str, Decimal]:
        """
        Calcule les recettes, dépenses, résultat net et la trésorerie finale pour le report à nouveau N+1.
        """
        tot_rec = Decimal("0.00")
        tot_dep = Decimal("0.00")
        bank_ops = Decimal("0.00")
        cash_ops = Decimal("0.00")

        for item in journal_data:
            rec = Decimal(str(item.get("recette", 0) or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            dep = Decimal(str(item.get("depense", 0) or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            tot_rec += rec
            tot_dep += dep
            
            mode_str = str(item.get("compte", item.get("mode", "")))
            if "Espèces" in mode_str or "Caisse" in mode_str or "Cash" in mode_str:
                cash_ops += (rec - dep)
            else:
                bank_ops += (rec - dep)

        net_result = tot_rec - tot_dep
        final_bank = initial_bank + bank_ops
        final_cash = initial_cash + cash_ops
        final_treasury = final_bank + final_cash

        return {
            "total_recettes": tot_rec,
            "total_depenses": tot_dep,
            "resultat_net": net_result,
            "initial_banque": initial_bank,
            "initial_caisse": initial_cash,
            "final_banque": final_bank,
            "final_caisse": final_cash,
            "trésorerie_totale": final_treasury
        }

    @classmethod
    def get_exercise_info(cls, session_dir: Union[str, Path]) -> Dict[str, Any]:
        """Retourne un dictionnaire récapitulatif complet de l'exercice actif."""
        p_dir = Path(session_dir).resolve()
        meta_path = p_dir / "meta.json"
        journal_path = p_dir / "journal.json"

        meta_data = {}
        journal_data = []

        if meta_path.exists():
            try:
                with open(meta_path, "r", encoding="utf-8") as f:
                    meta_data = json.load(f)
            except Exception as err:
                logger.warning(f"Erreur de lecture meta.json : {err}")

        if journal_path.exists():
            try:
                with open(journal_path, "r", encoding="utf-8") as f:
                    journal_data = json.load(f)
            except Exception as err:
                logger.warning(f"Erreur de lecture journal.json : {err}")

        init_bq = Decimal(str(meta_data.get("solde_initial_banque", 0.0) or 0.0)).quantize(Decimal("0.01"))
        init_cs = Decimal(str(meta_data.get("solde_initial_caisse", 0.0) or 0.0)).quantize(Decimal("0.01"))

        calc = cls.calculate_totals_and_carryover(journal_data, init_bq, init_cs)

        return {
            "annee": int(meta_data.get("annee", 2026)),
            "nom_asbl": str(meta_data.get("nom_asbl", meta_data.get("asbl_name", "Votre ASBL"))),
            "bce": str(meta_data.get("bce", "")),
            "iban": str(meta_data.get("iban", "")),
            "exercice_gele": bool(meta_data.get("exercice_gele", False) or meta_data.get("cloture", False)),
            "nombre_ecritures": len(journal_data),
            "totaux": {k: float(v) for k, v in calc.items()}
        }

    @classmethod
    def freeze_exercise(cls, session_dir: Union[str, Path]) -> bool:
        """Gèle/clôture l'exercice en positionnant 'exercice_gele': True dans meta.json."""
        p_dir = Path(session_dir).resolve()
        meta_path = p_dir / "meta.json"
        if not meta_path.exists():
            return False

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            meta["exercice_gele"] = True
            meta["cloture"] = True
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
            logger.info(f"Exercice {meta.get('annee', '')} clôturé et gelé avec succès.")
            return True
        except Exception as err:
            logger.error(f"Erreur lors du gel de l'exercice : {err}")
            return False

    @classmethod
    def unfreeze_exercise(cls, session_dir: Union[str, Path]) -> bool:
        """Dégèle/réouvre un exercice pour corrections exceptionnelles."""
        p_dir = Path(session_dir).resolve()
        meta_path = p_dir / "meta.json"
        if not meta_path.exists():
            return False

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            meta["exercice_gele"] = False
            meta["cloture"] = False
            with open(meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
            logger.info(f"Exercice {meta.get('annee', '')} dégelé avec succès.")
            return True
        except Exception as err:
            logger.error(f"Erreur lors du dégel de l'exercice : {err}")
            return False
