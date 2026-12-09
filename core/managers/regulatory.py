"""
RegulatoryManager — Calculateurs et Gestionnaires Réglementaires Belges (TVA, IPM, Volontaires, Amortissements)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from typing import Dict, Any

_CENT = Decimal("0.01")


def _d(value) -> Decimal:
    """Convertit une valeur numérique en Decimal exact (via str) ; 0 si la conversion échoue."""
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return Decimal("0")


def _q(value: Decimal) -> Decimal:
    """Quantize à 2 décimales avec ROUND_HALF_UP."""
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)


class VATCalculator:
    VAT_EXEMPTION_THRESHOLD = 25000.0

    @classmethod
    def check_exemption_status(cls, annual_turnover: float) -> Dict[str, Any]:
        exceeded = _d(annual_turnover) > _d(cls.VAT_EXEMPTION_THRESHOLD)
        return {
            "turnover": annual_turnover,
            "threshold": cls.VAT_EXEMPTION_THRESHOLD,
            "exceeded": exceeded,
            "status": "Franchise Dépassée (TVA Due)" if exceeded else "Régime Franchise Valide"
        }

    check_threshold = check_exemption_status


VATFranchiseCalculator = VATCalculator


class HeritageTaxCalculator:
    EXEMPTION_THRESHOLD = 50000.0
    TAX_RATE = 0.0015

    @classmethod
    def calculate_tax(cls, net_patrimony: float) -> Dict[str, Any]:
        patrimony = _d(net_patrimony)
        threshold = _d(cls.EXEMPTION_THRESHOLD)
        if patrimony <= threshold:
            tax = Decimal("0.00")
        else:
            tax = _q((patrimony - threshold) * _d(cls.TAX_RATE))
        return {
            "patrimony": net_patrimony,
            "exemption_limit": cls.EXEMPTION_THRESHOLD,
            "tax_due": float(tax),
            "is_exempt": tax == 0
        }


class VolunteerExpenseCalculator:
    MAX_DAILY_ALLOWANCE = 41.48
    MAX_ANNUAL_ALLOWANCE = 1659.29

    @classmethod
    def validate_allowance(cls, daily_amount: float, annual_amount: float) -> Dict[str, Any]:
        daily_ok = _d(daily_amount) <= _d(cls.MAX_DAILY_ALLOWANCE)
        annual_ok = _d(annual_amount) <= _d(cls.MAX_ANNUAL_ALLOWANCE)
        is_valid = daily_ok and annual_ok
        return {
            "daily_ok": daily_ok,
            "annual_ok": annual_ok,
            "is_valid": is_valid,
            "compliant": is_valid,
            "status": "Conforme ONSS / Fisc" if is_valid else "Dépassement de Plafond Légitime"
        }


class DepreciationCalculator:
    @classmethod
    def linear_annual(cls, asset_value: float, duration_years: int) -> float:
        if duration_years <= 0:
            return 0.0
        return float(_q(_d(asset_value) / _d(duration_years)))


class RegulatoryManager:
    """Façade regroupant l'ensemble des contrôles et calculateurs réglementaires ASBL."""
    vat = VATCalculator
    heritage_tax = HeritageTaxCalculator
    volunteer = VolunteerExpenseCalculator
    depreciation = DepreciationCalculator
