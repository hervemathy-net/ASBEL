from decimal import Decimal

from core.managers.fixed_assets import FixedAssetManager
from core.models.fixed_asset import FixedAsset


def make_asset(name="Sono", date="2026-07-15", value="1200.00", years=2) -> FixedAsset:
    return FixedAsset(name=name, acquisition_date=date, acquisition_value=Decimal(value), depreciation_years=years)


def test_residual_value_is_prorated_by_month():
    asset = make_asset()
    assert asset.residual_value(2025) == Decimal("0.00")
    assert asset.residual_value(2026) == Decimal("900.00")
    assert asset.residual_value(2027) == Decimal("300.00")
    assert asset.residual_value(2028) == Decimal("0.00")
    assert asset.residual_value(2040) == Decimal("0.00")


def test_depreciation_for_year():
    asset = make_asset()
    assert asset.depreciation_for_year(2025) == Decimal("0.00")
    assert asset.depreciation_for_year(2026) == Decimal("300.00")
    assert asset.depreciation_for_year(2027) == Decimal("600.00")
    assert asset.depreciation_for_year(2028) == Decimal("300.00")


def test_summarize_balances_every_year():
    assets = [make_asset(), make_asset("Piano", "2025-01-01", "1000.00", 4)]
    for year in range(2024, 2032):
        summary = FixedAssetManager.summarize(assets, year)
        assert summary["opening"] + summary["acquisitions"] - summary["depreciation"] == summary["closing"]


def test_summarize_2026():
    assets = [make_asset(), make_asset("Piano", "2025-01-01", "1000.00", 4)]
    summary = FixedAssetManager.summarize(assets, 2026)
    assert summary["opening"] == Decimal("750.00")
    assert summary["acquisitions"] == Decimal("1200.00")
    assert summary["depreciation"] == Decimal("550.00")
    assert summary["closing"] == Decimal("1400.00")
