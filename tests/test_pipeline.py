"""End-to-end pipeline integration test."""

from src.dims.builder import DimensionBuilder
from src.transform.siop.kpi_calc import SIOPKPICalc
from src.transform.siop.lag_pivot import SIOPLagPivot
from src.transform.siop.merge_actuals import SIOPMergeActuals


class TestFullPipeline:
    def test_siop_transform_pipeline(self, sample_forecast_df, sample_actual_df):
        result = SIOPLagPivot().transform(sample_forecast_df)
        result = SIOPMergeActuals().transform(result, sample_actual_df)
        result = SIOPKPICalc().transform(result)

        assert len(result) > 0
        assert "Resultant_Revenue_Forecast" in result.columns
        assert "Lag0_Revenue_Forecast" in result.columns
        assert "Lag1_Revenue_Forecast" in result.columns
        assert "Actuals___Revenue_Qty" in result.columns

    def test_dim_build_from_forecast(self, sample_forecast_df):
        dims = DimensionBuilder().build_all(sample_forecast_df)
        assert len(dims) == 4

    def test_pipeline_row_count_preservation(self, sample_forecast_df, sample_actual_df):
        original_count = len(sample_forecast_df)
        result = SIOPLagPivot().transform(sample_forecast_df)
        result = SIOPMergeActuals().transform(result, sample_actual_df)
        result = SIOPKPICalc().transform(result)
        assert len(result) >= original_count - 1
