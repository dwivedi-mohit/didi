from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from src.extract.validator import RawDataValidator


class TestRawDataValidator:
    def test_validate_forecast_valid(self, sample_forecast_df):
        validator = RawDataValidator()
        errors = validator.validate_forecast(sample_forecast_df)
        assert len(errors) == 0

    def test_validate_forecast_missing_column(self):
        df = pd.DataFrame({"Item": ["A"], "Country": ["US"]})
        validator = RawDataValidator()
        errors = validator.validate_forecast(df)
        assert any("AsOfPeriod" in e for e in errors)

    def test_validate_forecast_period_offset_range(self):
        df = pd.DataFrame({
            "Item": ["A"], "Country": ["US"],
            "AsOfPeriod": ["2023 P10"], "Period": ["2024 P01"],
            "PeriodOffset": [99],
        })
        validator = RawDataValidator()
        errors = validator.validate_forecast(df)
        assert any("outside" in e for e in errors)

    def test_validate_actual_valid(self, sample_actual_df):
        validator = RawDataValidator()
        errors = validator.validate_actual(sample_actual_df)
        assert len(errors) == 0

    def test_validate_actual_negative_values(self):
        df = pd.DataFrame({
            "Item": ["A"], "Country": ["US"], "Period": ["2024 P01"],
            "Actuals___Revenue_Qty": [-5],
            "Actuals___NonRevenue_Qty": [0],
            "Actuals___Capex_Qty": [0],
        })
        validator = RawDataValidator()
        errors = validator.validate_actual(df)
        assert any("negative" in e for e in errors)

    def test_validate_forecast_duplicates(self, sample_forecast_df):
        duped = pd.concat([sample_forecast_df, sample_forecast_df.iloc[:1]], ignore_index=True)
        validator = RawDataValidator()
        errors = validator.validate_forecast(duped)
        assert any("duplicate" in e for e in errors)
