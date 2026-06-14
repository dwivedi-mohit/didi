"""Prefect flow for SIOP-only pipeline."""

try:
    from prefect import flow, task

    @task
    def siop_extract_task(config: dict) -> dict:
        from src.extract.xlsb_reader import XLSBReader
        reader = XLSBReader(config["extract"]["xlsb_path"])
        return {
            "forecast": reader.extract_forecast(),
            "actual": reader.extract_actual(),
        }

    @task
    def siop_transform_task(forecast_df, actuals_df) -> object:
        from src.transform.siop.lag_pivot import SIOPLagPivot
        from src.transform.siop.merge_actuals import SIOPMergeActuals
        from src.transform.siop.kpi_calc import SIOPKPICalc

        pivoted = SIOPLagPivot().transform(forecast_df)
        merged = SIOPMergeActuals().transform(pivoted, actuals_df)
        result = SIOPKPICalc().transform(merged)
        return result

    @task
    def siop_load_task(df, config: dict) -> None:
        from src.load.sqlite_writer import SQLiteWriter
        writer = SQLiteWriter(config["database"]["path"])
        writer.write_fact("FactForecast", df)

    @task
    def siop_quality_task(df) -> bool:
        from src.quality.checks import DataQualityChecker
        checker = DataQualityChecker()
        result = checker.check_table("SIOP_Output", df)
        return result.passed

    @flow(name="SIOP Pipeline")
    def siop_flow(config: dict) -> bool:
        raw = siop_extract_task(config)
        transformed = siop_transform_task(raw["forecast"], raw["actual"])
        siop_load_task(transformed, config)
        return siop_quality_task(transformed)

except ImportError:
    pass
