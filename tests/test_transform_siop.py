import pandas as pd

from src.transform.siop.kpi_calc import SIOPKPICalc
from src.transform.siop.lag_pivot import SIOPLagPivot
from src.transform.siop.merge_actuals import SIOPMergeActuals


class TestSIOPLagPivot:
    def test_pivot_creates_lag_columns(self, sample_forecast_df):
        pivot = SIOPLagPivot()
        result = pivot.transform(sample_forecast_df)
        assert "Resultant_Revenue_Forecast" in result.columns
        assert "Lag0_Revenue_Forecast" in result.columns
        assert "Lag1_Revenue_Forecast" in result.columns

    def test_pivot_handles_few_periods(self):
        df = pd.DataFrame({
            "Item": ["A"], "Country": ["US"], "AsOfPeriod": ["2023 P12"],
            "Period": ["2024 P01"], "PeriodOffset": [1],
            "Revenue Forecast": [100],
        })
        pivot = SIOPLagPivot()
        result = pivot.transform(df)
        assert len(result) == 1

    def test_pivot_fills_zeroes(self, sample_forecast_df):
        pivot = SIOPLagPivot()
        result = pivot.transform(sample_forecast_df)
        assert result["Lag0_Revenue_Forecast"].isnull().sum() == 0


class TestSIOPMergeActuals:
    def test_merge_adds_actual_columns(self, sample_forecast_df, sample_actual_df):
        pivot = SIOPLagPivot()
        pivoted = pivot.transform(sample_forecast_df)
        merger = SIOPMergeActuals()
        result = merger.transform(pivoted, sample_actual_df)
        assert "Actuals___Revenue_Qty" in result.columns

    def test_merge_empty_actuals(self, sample_forecast_df):
        pivot = SIOPLagPivot()
        pivoted = pivot.transform(sample_forecast_df)
        empty_actuals = pd.DataFrame(columns=["Item", "Country", "Period", "Actuals___Revenue_Qty"])
        merger = SIOPMergeActuals()
        result = merger.transform(pivoted, empty_actuals)
        assert len(result) > 0

    def test_merge_keys_normalized(self, sample_forecast_df, sample_actual_df):
        sample_forecast_df["Period"] = sample_forecast_df["Period"].astype(str)
        sample_actual_df["Period"] = sample_actual_df["Period"].astype(str)
        pivot = SIOPLagPivot()
        pivoted = pivot.transform(sample_forecast_df)
        merger = SIOPMergeActuals()
        result = merger.transform(pivoted, sample_actual_df)
        assert len(result) > 0


class TestSIOPKPICalc:
    def test_accuracy_and_bias_calculated(self, sample_forecast_df, sample_actual_df):
        pivot = SIOPLagPivot()
        pivoted = pivot.transform(sample_forecast_df)
        merger = SIOPMergeActuals()
        merged = merger.transform(pivoted, sample_actual_df)
        kpi = SIOPKPICalc()
        result = kpi.transform(merged)
        acc_cols = [c for c in result.columns if "Accuracy_" in c]
        bias_cols = [c for c in result.columns if "Bias_" in c]
        assert len(acc_cols) > 0
        assert len(bias_cols) > 0

    def test_accuracy_in_range_zero_to_one(self, sample_forecast_df, sample_actual_df):
        pivot = SIOPLagPivot()
        result = pivot.transform(sample_forecast_df)
        merger = SIOPMergeActuals()
        merged = merger.transform(result, sample_actual_df)
        kpi = SIOPKPICalc()
        result = kpi.transform(merged)
        for col in result.columns:
            if "Accuracy_" in col:
                assert result[col].dropna().between(0, 1).all()

    def test_kpi_handles_missing_columns(self):
        df = pd.DataFrame({"Item": ["A"], "Dummy": [1]})
        kpi = SIOPKPICalc()
        result = kpi.transform(df)
        assert len(result) == 1
