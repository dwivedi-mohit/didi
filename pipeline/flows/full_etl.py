"""Prefect flow for full ETL pipeline."""

try:
    from prefect import flow, task

    @task(retries=3, retry_delay_seconds=30)
    def extract_task(config: dict) -> dict:
        from src.extract.xlsb_reader import XLSBReader
        reader = XLSBReader(config["extract"]["xlsb_path"])
        return {
            "forecast": reader.extract_forecast(),
            "actual": reader.extract_actual(),
        }

    @task
    def transform_lag_task(forecast_df) -> object:
        from src.transform.siop.lag_pivot import SIOPLagPivot
        return SIOPLagPivot().transform(forecast_df)

    @task
    def transform_merge_task(pivoted_df, actuals_df) -> object:
        from src.transform.siop.merge_actuals import SIOPMergeActuals
        return SIOPMergeActuals().transform(pivoted_df, actuals_df)

    @task
    def transform_kpi_task(merged_df) -> object:
        from src.transform.siop.kpi_calc import SIOPKPICalc
        return SIOPKPICalc().transform(merged_df)

    @task
    def load_task(forecast_df, actuals_df, dims: dict, config: dict) -> None:
        from src.load.sqlite_writer import SQLiteWriter
        writer = SQLiteWriter(config["database"]["path"])
        writer.write_all({"Forecast": forecast_df, "Actuals": actuals_df}, dims)

    @task
    def quality_task(data: dict) -> bool:
        from src.quality.checks import DataQualityChecker
        checker = DataQualityChecker()
        results = checker.check_all(data)
        return all(r.passed for r in results.values())

    @flow(name="SIOP Full ETL")
    def full_etl_flow(config: dict) -> bool:
        raw = extract_task(config)
        dims = _build_dims(raw["forecast"])
        pivoted = transform_lag_task(raw["forecast"])
        merged = transform_merge_task(pivoted, raw["actual"])
        final = transform_kpi_task(merged)
        load_task(final, raw["actual"], dims, config)
        quality_result = quality_task({
            "Forecast": raw["forecast"],
            "Actual": raw["actual"],
            "Transformed": final,
        })
        return quality_result

    def _build_dims(forecast_df) -> dict:
        from src.dims.builder import DimensionBuilder
        return DimensionBuilder().build_all(forecast_df)

except ImportError:
    pass
