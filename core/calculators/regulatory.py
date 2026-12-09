"""
Calculators Regulatory Facade — Référence vers core.managers.regulatory
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.regulatory import (
    DepreciationCalculator,
    HeritageTaxCalculator,
    RegulatoryManager,
    VATCalculator,
    VolunteerExpenseCalculator,
)

VATFranchiseCalculator = VATCalculator

__all__ = [
    "DepreciationCalculator",
    "HeritageTaxCalculator",
    "RegulatoryManager",
    "VATCalculator",
    "VATFranchiseCalculator",
    "VolunteerExpenseCalculator"
]
