"""
Calculators Regulatory Facade — Référence vers core.managers.regulatory
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.regulatory import (
    VATCalculator, HeritageTaxCalculator, VolunteerExpenseCalculator,
    DepreciationCalculator, RegulatoryManager
)

VATFranchiseCalculator = VATCalculator

__all__ = [
    "VATCalculator",
    "VATFranchiseCalculator",
    "HeritageTaxCalculator",
    "VolunteerExpenseCalculator",
    "DepreciationCalculator",
    "RegulatoryManager"
]
