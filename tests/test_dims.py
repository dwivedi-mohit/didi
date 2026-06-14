import pandas as pd

from src.dims.builder import DimensionBuilder
from src.dims.type import TypeDimensionBuilder


class TestDimensionBuilder:
    def test_build_country(self, sample_forecast_df):
        builder = DimensionBuilder()
        result = builder.build_country(sample_forecast_df)
        assert "CountryID" in result.columns
        assert "Country" in result.columns
        assert len(result) > 0

    def test_build_period(self, sample_forecast_df):
        builder = DimensionBuilder()
        result = builder.build_period(sample_forecast_df)
        assert "PeriodID" in result.columns
        assert "Period" in result.columns
        assert "Year" in result.columns
        assert "Month" in result.columns
        assert "Quarter" in result.columns
        assert "PeriodSort" in result.columns
        assert result["PeriodSort"].is_monotonic_increasing

    def test_build_item(self, sample_forecast_df):
        builder = DimensionBuilder()
        result = builder.build_item(sample_forecast_df)
        assert "ItemID" in result.columns
        assert "Item" in result.columns
        assert len(result) == sample_forecast_df["Item"].nunique()

    def test_build_as_of_period(self, sample_forecast_df):
        builder = DimensionBuilder()
        result = builder.build_as_of_period(sample_forecast_df)
        assert "AsOfPeriodID" in result.columns
        assert "AsOfPeriod" in result.columns
        assert "SnapshotLabel" in result.columns

    def test_build_all(self, sample_forecast_df):
        builder = DimensionBuilder()
        dims = builder.build_all(sample_forecast_df)
        assert "DimCountry" in dims
        assert "DimPeriod" in dims
        assert "DimItem" in dims
        assert "DimAsOfPeriod" in dims
        assert len(dims) == 4


class TestTypeDimension:
    def test_build_returns_two_types(self):
        result = TypeDimensionBuilder.build()
        assert len(result) == 2
        assert result["Type"].tolist() == ["Excess", "Obsolete"]
        assert "TypeID" in result.columns
