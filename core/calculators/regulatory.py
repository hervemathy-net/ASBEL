"""
Regulatory calculators — Belgian VAT franchise, heritage tax, volunteer allowances and depreciation
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal
from typing import Any

from core.utils.money import quantize_money, to_decimal


class VATCalculator:
    """VAT franchise scheme for small enterprises (article 56bis of the VAT Code)."""

    VAT_EXEMPTION_THRESHOLD = 25000.0

    @classmethod
    def check_threshold(cls, annual_turnover: float) -> dict[str, Any]:
        """
        Check whether the annual turnover keeps the association under the VAT franchise threshold.

        Returns:
            A dictionary with ``turnover``, ``threshold``, ``exceeded`` (bool) and a display ``status``.
        """
        exceeded = to_decimal(annual_turnover) > to_decimal(cls.VAT_EXEMPTION_THRESHOLD)
        return {
            "turnover": annual_turnover,
            "threshold": cls.VAT_EXEMPTION_THRESHOLD,
            "exceeded": exceeded,
            "status": "Franchise Dépassée (TVA Due)" if exceeded else "Régime Franchise Valide",
        }


class HeritageTaxCalculator:
    """Yearly tax on the net patrimony of a legal entity (progressive brackets above an exemption threshold)."""

    EXEMPTION_THRESHOLD = 50000.0
    # (lower bound, upper bound or None, rate): each rate applies only to the slice inside its bracket.
    TAX_BRACKETS = (
        (Decimal("50000"), Decimal("250000"), Decimal("0.0015")),
        (Decimal("250000"), Decimal("500000"), Decimal("0.0030")),
        (Decimal("500000"), None, Decimal("0.0045")),
    )

    @classmethod
    def calculate_tax(cls, net_patrimony: float) -> dict[str, Any]:
        """
        Compute the tax due, bracket by bracket, on the part of the patrimony above the exemption threshold.

        Returns:
            A dictionary with ``patrimony``, ``exemption_limit``, ``tax_due`` (float) and ``is_exempt`` (bool).
        """
        patrimony = to_decimal(net_patrimony)
        tax = Decimal("0.00")
        for lower, upper, rate in cls.TAX_BRACKETS:
            if patrimony <= lower:
                break
            top = patrimony if upper is None else min(patrimony, upper)
            tax += (top - lower) * rate
        tax = quantize_money(tax)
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
            A dictionary with ``daily_ok``, ``annual_ok``, ``compliant`` (both ceilings respected)
            and a display ``status``.
        """
        daily_ok = to_decimal(daily_amount) <= to_decimal(cls.MAX_DAILY_ALLOWANCE)
        annual_ok = to_decimal(annual_amount) <= to_decimal(cls.MAX_ANNUAL_ALLOWANCE)
        compliant = daily_ok and annual_ok
        return {
            "daily_ok": daily_ok,
            "annual_ok": annual_ok,
            "compliant": compliant,
            "status": "Conforme ONSS / Fisc" if compliant else "Dépassement de Plafond Légitime",
        }


class DepreciationCalculator:
    """Straight-line depreciation."""

    @classmethod
    def linear_annual(cls, asset_value: float, duration_years: int) -> float:
        """Return the yearly depreciation of an asset (0.0 when the duration is not strictly positive)."""
        if duration_years <= 0:
            return 0.0
        return float(quantize_money(to_decimal(asset_value) / to_decimal(duration_years)))
