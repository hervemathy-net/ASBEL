"""
FixedAssetManager — Register of the fixed assets of a fiscal year and its yearly totals
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import logging
from decimal import Decimal

from core.models.fixed_asset import FixedAsset
from core.utils.filenames import FIXED_ASSETS_FILE
from core.utils.session_files import read_session_json, write_session_json

logger = logging.getLogger("ASBEL.FixedAssetManager")


class FixedAssetManager:
    """
    Loads and saves the register of fixed assets stored in the active fiscal year.

    The register keeps the acquisition date of every asset, so the residual value of any year is
    computed from the same file: carrying the register over to the next fiscal year is enough.
    """

    @classmethod
    def load_assets(cls) -> list[FixedAsset]:
        """Return the assets of the active fiscal year; invalid entries are skipped and logged."""
        data = read_session_json(FIXED_ASSETS_FILE, [])
        if not isinstance(data, list):
            return []

        assets = []
        for item in data:
            if not isinstance(item, dict):
                continue
            try:
                asset = FixedAsset.from_dict(item)
                datetime.date.fromisoformat(asset.acquisition_date)
            except (ValueError, TypeError, ArithmeticError) as err:
                logger.warning(f"Skipping an invalid fixed asset: {err}")
                continue
            assets.append(asset)
        return assets

    @classmethod
    def save_assets(cls, assets: list[FixedAsset]) -> bool:
        """Write the register into the active fiscal year; return True on success."""
        return write_session_json(FIXED_ASSETS_FILE, [asset.to_dict() for asset in assets])

    @classmethod
    def summarize(cls, assets: list[FixedAsset], year: int) -> dict[str, Decimal]:
        """
        Compute the movements of the fixed assets during ``year``.

        Returns:
            ``opening`` (residual value on 1 January), ``acquisitions``, ``depreciation`` and ``closing``
            (residual value on 31 December), with ``opening + acquisitions - depreciation == closing``.
        """
        zero = Decimal("0.00")
        return {
            "opening": sum((asset.opening_value(year) for asset in assets), zero),
            "acquisitions": sum((asset.acquired_in(year) for asset in assets), zero),
            "depreciation": sum((asset.depreciation_for_year(year) for asset in assets), zero),
            "closing": sum((asset.residual_value(year) for asset in assets), zero),
        }
