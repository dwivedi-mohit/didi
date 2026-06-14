import pandas as pd

from src.quality.checks import DataQualityChecker
from src.quality.reporter import QualityReporter


class TestDataQualityChecker:
    def test_check_passes_clean_data(self, sample_forecast_df):
        checker = DataQualityChecker()
        result = checker.check_table("Forecast", sample_forecast_df)
        assert result.passed is True

    def test_check_fails_empty(self):
        checker = DataQualityChecker()
        result = checker.check_table("Empty", pd.DataFrame())
        assert result.passed is False

    def test_check_detects_nulls(self):
        df = pd.DataFrame({"A": [1, None, 3], "B": ["x", "y", "z"]})
        checker = DataQualityChecker(max_null_rate=0.01)
        result = checker.check_table("Test", df)
        assert "A" in result.null_counts

    def test_check_all(self, sample_forecast_df, sample_actual_df):
        checker = DataQualityChecker()
        tables = {"Forecast": sample_forecast_df, "Actual": sample_actual_df}
        results = checker.check_all(tables)
        assert "Forecast" in results
        assert "Actual" in results
        assert all(r.passed for r in results.values())


class TestQualityReporter:
    def test_generate_html(self, sample_forecast_df):
        checker = DataQualityChecker()
        result = checker.check_table("Forecast", sample_forecast_df)
        reporter = QualityReporter(output_dir="data/warehouse/reports")
        path = reporter.generate_html({"Forecast": result})
        assert path is not None
        assert path.endswith(".html")
