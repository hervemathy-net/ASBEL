"""
PCMNManager — Gestionnaire du Plan Comptable Normalisé Belge (Modèle Abrégé ASBL AR/CSA)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json
from pathlib import Path

from core.managers.session import SessionManager


def _log_ignored(err):
    """Journalise un incident ignoré sans jamais lever d'exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans pcmn.py: {err}")


class PCMNManager:
    _cached_pcmn = None

    @classmethod
    def get_pcmn_file_path(cls) -> Path:
        base_dir = Path(__file__).resolve().parent.parent
        return base_dir / "regulatory" / "pcmn_asbel.json"

    @classmethod
    def load_accounts(cls) -> dict[str, dict[str, str]]:
        if cls._cached_pcmn is not None:
            return dict(cls._cached_pcmn)

        p = cls.get_pcmn_file_path()
        if p.exists():
            try:
                with open(p, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        cls._cached_pcmn = data
                        return dict(data)
            except Exception as err:
                _log_ignored(err)

        default_pcmn = {
            "600000": {"label": "Achats de marchandises et fournitures", "type": "Dépense", "classe": "60"},
            "610000": {"label": "Services et biens divers (Loyer, Énergie)", "type": "Dépense", "classe": "61"},
            "612000": {"label": "Assurances (RC, Incendie)", "type": "Dépense", "classe": "61"},
            "613000": {"label": "Publications Moniteur Belge et Greffe", "type": "Dépense", "classe": "61"},
            "614000": {"label": "Frais postaux et Télécom", "type": "Dépense", "classe": "61"},
            "615000": {"label": "Impression et Communication", "type": "Dépense", "classe": "61"},
            "620000": {"label": "Rémunérations et Indemnités Volontaires", "type": "Dépense", "classe": "62"},
            "650000": {"label": "Frais financiers et bancaires", "type": "Dépense", "classe": "65"},
            "660000": {"label": "Dotations aux amortissements", "type": "Dépense", "classe": "66"},
            "700000": {"label": "Cotisations et adhésions des membres", "type": "Recette", "classe": "70"},
            "701000": {"label": "Ventes, Buvette, Comptoir et Événements", "type": "Recette", "classe": "70"},
            "730000": {"label": "Subsides et Subventions publiques", "type": "Recette", "classe": "73"},
            "740000": {"label": "Dons, Legs et Mécénat", "type": "Recette", "classe": "74"},
            "750000": {"label": "Produits financiers et divers", "type": "Recette", "classe": "75"},
        }
        cls._cached_pcmn = default_pcmn
        return dict(default_pcmn)

    @classmethod
    def get_account_label(cls, code: str) -> str:
        accs = cls.load_accounts()
        if code in accs:
            return f"{code} — {accs[code]['label']}"
        return str(code)

    @classmethod
    def detect_pcmn_code(cls, motif: str, category: str = "", is_recipe: bool = False) -> str:
        m_txt = (str(motif) + " " + str(category)).lower()
        if is_recipe:
            if "cotisation" in m_txt or "adhésion" in m_txt or "membre" in m_txt:
                return "700000"
            if "subside" in m_txt or "subvention" in m_txt or "aide" in m_txt:
                return "730000"
            if "don" in m_txt or "mécénat" in m_txt or "legs" in m_txt:
                return "740000"
            if "buvette" in m_txt or "comptoir" in m_txt or "vente" in m_txt or "fête" in m_txt or "billet" in m_txt:
                return "701000"
            return "750000"
        else:
            if "bancaire" in m_txt or "carte" in m_txt or "compte" in m_txt or "frais de compte" in m_txt:
                return "650000"
            if "assurance" in m_txt or "rc" in m_txt:
                return "612000"
            if "moniteur" in m_txt or "greffe" in m_txt or "ubo" in m_txt or "publication" in m_txt:
                return "613000"
            if "timbre" in m_txt or "post" in m_txt or "télécom" in m_txt or "internet" in m_txt:
                return "614000"
            if "volontaire" in m_txt or "indemnité" in m_txt or "défraiement" in m_txt or "salaire" in m_txt:
                return "620000"
            if "achat" in m_txt or "fourniture" in m_txt or "marchandise" in m_txt:
                return "600000"
            if "amortissement" in m_txt:
                return "660000"
            return "610000"
