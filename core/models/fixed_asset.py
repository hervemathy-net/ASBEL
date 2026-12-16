"""
FixedAsset — Typed model of a fixed asset and its straight-line depreciation (Decimal, PCMN)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


@dataclass
class FixedAsset:
    """
    Equipment or property owned by the association and depreciated over several years.

    Attributes:
        name: Label of the asset.
        acquisition_date: Acquisition date, ISO format (YYYY-MM-DD).
        acquisition_value: Purchase value (``Decimal``, 2 decimals).
        depreciation_years: Depreciation duration in years.
        pcmn_code: Account code of the Belgian standard chart of accounts (PCMN).
    """

    name: str
    acquisition_date: str = field(default_factory=lambda: datetime.date.today().strftime("%Y-%m-%d"))
    acquisition_value: Decimal = Decimal("0.00")
    depreciation_years: int = 5
    pcmn_code: str = "240000"

    def __post_init__(self):
        """Coerce the acquisition value to ``Decimal`` quantized to 2 decimals."""
        if not isinstance(self.acquisition_value, Decimal):
            self.acquisition_value = Decimal(str(self.acquisition_value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @property
    def annual_depreciation(self) -> Decimal:
        """Yearly straight-line depreciation (0.00 when the duration is not strictly positive)."""
        if self.depreciation_years <= 0:
            return Decimal("0.00")
        yearly = self.acquisition_value / Decimal(str(self.depreciation_years))
        return yearly.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @annual_depreciation.setter
    def annual_depreciation(self, value: Any):
        """Derived value: assignment is ignored (change ``acquisition_value`` or ``depreciation_years``)."""

    def _acquired_on(self) -> datetime.date:
        """Return the acquisition date as a ``date`` (raises ``ValueError`` when it is not ISO formatted)."""
        return datetime.date.fromisoformat(self.acquisition_date)

    def residual_value(self, year: int) -> Decimal:
        """
        Residual (book) value on 31 December of ``year``.

        The depreciation is straight-line and prorated by month: the acquisition month counts as a full
        month. The asset is worth 0.00 before the year of its acquisition.
        """
        acquired = self._acquired_on()
        if year < acquired.year:
            return Decimal("0.00")
        total_months = self.depreciation_years * 12
        if total_months <= 0:
            return self.acquisition_value
        elapsed = min((year - acquired.year) * 12 + 13 - acquired.month, total_months)
        depreciated = (self.acquisition_value * elapsed / total_months).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return self.acquisition_value - depreciated

    def acquired_in(self, year: int) -> Decimal:
        """Return the acquisition value when the asset was acquired during ``year``, otherwise 0.00."""
        return self.acquisition_value if self._acquired_on().year == year else Decimal("0.00")

    def opening_value(self, year: int) -> Decimal:
        """Residual value on 1 January of ``year`` (0.00 for an asset acquired during or after that year)."""
        if year <= self._acquired_on().year:
            return Decimal("0.00")
        return self.residual_value(year - 1)

    def depreciation_for_year(self, year: int) -> Decimal:
        """Depreciation charge booked during ``year``: opening value + acquisition - residual value."""
        return self.opening_value(year) + self.acquired_in(year) - self.residual_value(year)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the asset to a JSON-compatible dictionary (amounts as floats)."""
        return {
            "name": self.name,
            "acquisition_date": self.acquisition_date,
            "acquisition_value": float(self.acquisition_value),
            "depreciation_years": self.depreciation_years,
            "pcmn_code": self.pcmn_code,
            "annual_depreciation": float(self.annual_depreciation),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FixedAsset":
        """Build an asset from a dictionary produced by ``to_dict``; missing keys use the defaults."""
        return cls(
            name=str(data.get("name", "Équipement")),
            acquisition_date=str(data.get("acquisition_date", datetime.date.today().strftime("%Y-%m-%d"))),
            acquisition_value=Decimal(str(data.get("acquisition_value", 0.0) or 0.0)).quantize(Decimal("0.01")),
            depreciation_years=int(data.get("depreciation_years", 5)),
            pcmn_code=str(data.get("pcmn_code", "240000")),
        )
