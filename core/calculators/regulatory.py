"""
RegulatoryManager — Belgian regulatory calculators (VAT, heritage tax, volunteer allowances, depreciation)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any

_CENT = Decimal("0.01")


def _d(value) -> Decimal:
    """Convert a number to an exact ``Decimal`` (through ``str``); 0 when the conversion fails."""
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return Decimal(0)


def _q(value: Decimal) -> Decimal:
    """Quantize to 2 decimals with ROUND_HALF_UP."""
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)


class VATCalculator:
    """VAT franchise scheme for small enterprises (article 56bis of the VAT Code)."""

    VAT_EXEMPTION_THRESHOLD = 25000.0

    @classmethod
    def check_exemption_status(cls, annual_turnover: float) -> dict[str, Any]:
        """
        Check whether the annual turnover keeps the association under the VAT franchise threshold.

        Returns:
            A dictionary with ``turnover``, ``threshold``, ``exceeded`` (bool) and a display ``status``.
        """
        exceeded = _d(annual_turnover) > _d(cls.VAT_EXEMPTION_THRESHOLD)
        return {
            "turnover": annual_turnover,
            "threshold": cls.VAT_EXEMPTION_THRESHOLD,
            "exceeded": exceeded,
            "status": "Franchise Dépassée (TVA Due)" if exceeded else "Régime Franchise Valide",
        }

    check_threshold = check_exemption_status


VATFranchiseCalculator = VATCalculator


class HeritageTaxCalculator:
    """Yearly tax on the net patrimony of a legal entity (above an exemption threshold)."""

    EXEMPTION_THRESHOLD = 50000.0
    TAX_RATE = 0.0015

    @classmethod
    def calculate_tax(cls, net_patrimony: float) -> dict[str, Any]:
        """
        Compute the tax due on the part of the patrimony above the exemption threshold.

        Returns:
            A dictionary with ``patrimony``, ``exemption_limit``, ``tax_due`` (float) and ``is_exempt`` (bool).
        """
        patrimony = _d(net_patrimony)
        threshold = _d(cls.EXEMPTION_THRESHOLD)
        tax = Decimal("0.00") if patrimony <= threshold else _q((patrimony - threshold) * _d(cls.TAX_RATE))
        return {"patrimony": net_patrimony, "exemption_limit": cls.EXEMPTION_THRESHOLD, "tax_due": float(tax), "is_exempt": tax == 0}


class VolunteerExpenseCalculator:
    """Legal ceilings of the flat-rate expense allowances paid to volunteers."""

    MAX_DAILY_ALLOWANCE = 41.48
    MAX_ANNUAL_ALLOWANCE = 1659.29

    @classmethod
    def validate_allowance(cls, daily_amount: float, annual_amount: float) -> dict[str, Any]:
        """
        Check the daily and yearly allowances of a volunteer against the legal ceilings.

        Returns:
            A dictionary with ``daily_ok``, ``annual_ok``, ``is_valid``, ``compliant`` (same as ``is_valid``)
            and a display ``status``.
        """
        daily_ok = _d(daily_amount) <= _d(cls.MAX_DAILY_ALLOWANCE)
        annual_ok = _d(annual_amount) <= _d(cls.MAX_ANNUAL_ALLOWANCE)
        is_valid = daily_ok and annual_ok
        return {
            "daily_ok": daily_ok,
            "annual_ok": annual_ok,
            "is_valid": is_valid,
            "compliant": is_valid,
            "status": "Conforme ONSS / Fisc" if is_valid else "Dépassement de Plafond Légitime",
        }


class DepreciationCalculator:
    """Straight-line depreciation."""

    @classmethod
    def linear_annual(cls, asset_value: float, duration_years: int) -> float:
        """Return the yearly depreciation of an asset (0.0 when the duration is not strictly positive)."""
        if duration_years <= 0:
            return 0.0
        return float(_q(_d(asset_value) / _d(duration_years)))


class RegulatoryManager:
    """Facade grouping all the regulatory checks and calculators for non-profit associations."""

    vat = VATCalculator
    heritage_tax = HeritageTaxCalculator
    volunteer = VolunteerExpenseCalculator
    depreciation = DepreciationCalculator
