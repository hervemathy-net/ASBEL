"""
PCMNManager — Belgian standard chart of accounts (PCMN, abridged model for non-profit associations)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import json
import re
from pathlib import Path

from core.managers.session import SessionManager


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in pcmn.py: {err}")


# Keywords of each account in the 4 languages of the application (FR, NL, DE, EN), matched in lower case.
# The first matching rule wins.
_INCOME_RULES = tuple(
    (code, re.compile(pattern))
    for code, pattern in (
        ("700000", r"cotisation|adhésion|membre|member|contribution|bijdrage|lidgeld|lidmaatschap|beitrag|mitglied"),
        ("730000", r"subside|subvention|aide|subsid|grant|toelage|zuschuss|zuschüss"),
        ("740000", r"\bdon|mécénat|legs|gift|schenking|nalatenschap|spende|schenkung|vermächtnis|bequest"),
        (
            "701000",
            r"buvette|comptoir|vente|fête|billet|verkoop|kassa|drankstand|feest|ticket|verkauf|getränkestand|kasse|fest|eintritt|sale|counter|refreshment|party",
        ),
    )
)

_EXPENSE_RULES = tuple(
    (code, re.compile(pattern))
    for code, pattern in (
        ("650000", r"bancaire|carte|compte|bank|kaart|rekening|konto|karte|card|account"),
        ("612000", r"assurance|verzekering|versicherung|insurance|\brc\b"),
        (
            "613000",
            r"moniteur|greffe|ubo|publication|staatsblad|griffie|publicatie|staatsblatt|kanzlei|veröffentlichung|gazette|registry",
        ),
        ("614000", r"timbre|post|télécom|internet|postzegel|porto|briefmarke|telefo|phone|stamp"),
        ("620000", r"volontaire|indemnité|défraiement|salaire|vrijwilliger|vergoeding|freiwillig|entschädigung|gehalt|volunteer|allowance|salary|wage"),
        ("600000", r"achat|fourniture|marchandise|aankoop|inkoop|benodigdheden|goederen|einkauf|bedarf|waren|lieferung|purchase|supplies|goods"),
        ("660000", r"amortissement|afschrijving|abschreibung|depreciation"),
    )
)


class PCMNManager:
    """
    Loads the accounts of the PCMN and suggests the account matching an operation.

    An account is described by ``{"label": ..., "type": "Recette" | "Dépense", "account_class": "70"}``.
    """

    _cached_pcmn = None

    @classmethod
    def get_pcmn_file_path(cls) -> Path:
        """Return the path of the regulatory JSON file listing the accounts."""
        base_dir = Path(__file__).resolve().parent.parent
        return base_dir / "regulatory" / "pcmn_asbel.json"

    @classmethod
    def load_accounts(cls) -> dict[str, dict[str, str]]:
        """
        Return the accounts of the chart, keyed by account code.

        The regulatory JSON file is read once and cached; a built-in minimal chart is used
        when the file is missing or invalid.
        """
        if cls._cached_pcmn is not None:
            return dict(cls._cached_pcmn)

        path = cls.get_pcmn_file_path()
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        cls._cached_pcmn = data
                        return dict(data)
            except Exception as err:
                _log_ignored(err)

        default_pcmn = {
            "600000": {"label": "Achats de marchandises et fournitures", "type": "Dépense", "account_class": "60"},
            "610000": {"label": "Services et biens divers (Loyer, Énergie)", "type": "Dépense", "account_class": "61"},
            "612000": {"label": "Assurances (RC, Incendie)", "type": "Dépense", "account_class": "61"},
            "613000": {"label": "Publications Moniteur Belge et Greffe", "type": "Dépense", "account_class": "61"},
            "614000": {"label": "Frais postaux et Télécom", "type": "Dépense", "account_class": "61"},
            "615000": {"label": "Impression et Communication", "type": "Dépense", "account_class": "61"},
            "620000": {"label": "Rémunérations et Indemnités Volontaires", "type": "Dépense", "account_class": "62"},
            "650000": {"label": "Frais financiers et bancaires", "type": "Dépense", "account_class": "65"},
            "660000": {"label": "Dotations aux amortissements", "type": "Dépense", "account_class": "66"},
            "700000": {"label": "Cotisations et adhésions des membres", "type": "Recette", "account_class": "70"},
            "701000": {"label": "Ventes, Buvette, Comptoir et Événements", "type": "Recette", "account_class": "70"},
            "730000": {"label": "Subsides et Subventions publiques", "type": "Recette", "account_class": "73"},
            "740000": {"label": "Dons, Legs et Mécénat", "type": "Recette", "account_class": "74"},
            "750000": {"label": "Produits financiers et divers", "type": "Recette", "account_class": "75"},
        }
        cls._cached_pcmn = default_pcmn
        return dict(default_pcmn)

    @classmethod
    def get_account_label(cls, code: str) -> str:
        """Return ``"<code> — <label>"`` for a known account, or the code itself otherwise."""
        accounts = cls.load_accounts()
        if code in accounts:
            return f"{code} — {accounts[code]['label']}"
        return str(code)

    @classmethod
    def detect_pcmn_code(cls, reason: str, category: str = "", is_income: bool = False) -> str:
        """
        Suggest the PCMN account matching an operation, from keywords of its reason and category.

        Args:
            reason: Reason (nature) of the operation.
            category: Sub-category of the operation.
            is_income: True for an income, False for an expense.

        Returns:
            An account code (fallback: 750000 for an income, 610000 for an expense).
        """
        text = f"{reason} {category}".lower()
        rules, fallback = (_INCOME_RULES, "750000") if is_income else (_EXPENSE_RULES, "610000")
        for code, pattern in rules:
            if pattern.search(text):
                return code
        return fallback
