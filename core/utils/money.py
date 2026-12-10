"""
Money — Conversion of amounts to ``Decimal``
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Any


def to_money(value: Any) -> Decimal:
    """
    Convert a value to a ``Decimal`` quantized to 2 decimals (``ROUND_HALF_UP``).

    Args:
        value: Number, numeric string or None.

    Returns:
        The amount as a ``Decimal`` (0.00 when the value is empty).
    """
    return quantize_money(Decimal(str(value or 0)))


def to_decimal(value: Any) -> Decimal:
    """
    Convert a value to an exact ``Decimal`` through ``str`` (no rounding).

    Args:
        value: Number, numeric string or None.

    Returns:
        The exact ``Decimal``, or 0 when the value is empty or not a number.
    """
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return Decimal(0)


def quantize_money(value: Decimal) -> Decimal:
    """Quantize a ``Decimal`` to 2 decimals (``ROUND_HALF_UP``)."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
