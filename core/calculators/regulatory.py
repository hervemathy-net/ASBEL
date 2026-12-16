"""
Regulatory calculators — Belgian VAT franchise and heritage tax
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
