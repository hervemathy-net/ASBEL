"""
Money — Conversion of amounts to ``Decimal``
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import ROUND_HALF_UP, Decimal
from typing import Any


def to_money(value: Any) -> Decimal:
    """
    Convert a value to a ``Decimal`` quantized to 2 decimals (``ROUND_HALF_UP``).

    Args:
        value: Number, numeric string or None.

    Returns:
        The amount as a ``Decimal`` (0.00 when the value is empty).
    """
    return Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
