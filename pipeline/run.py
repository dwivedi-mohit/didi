"""SIOP & E&O Reporting Pipeline — Main Entry Point."""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from loguru import logger

from src.config.constants import WAREHOUSE_DIR
from src.config.loader import ConfigLoader
from src.dims.builder import DimensionBuilder
from src.extract.xlsb_reader import XLSBReader
from src.extract.validator import RawDataValidator
from src.load.csv_exporter import CSVExporter
from src.load.schema_manager import SchemaManager
from src.load.sqlite_writer import SQLiteWriter
from src.monitoring.alerts import AlertManager
from src.monitoring.logger import PipelineLogger
from src.monitoring.metrics import PipelineMetrics
from src.quality.checks import DataQualityChecker
from src.quality.reporter import QualityReporter
from src.transform.eo.aggregator import EOAggregator
from src.transform.eo.classifier import EOClassifier
from src.transform.eo.consolidator import EOConsolidator
from src.transform.siop.kpi_calc import SIOPKPICalc
from src.transform.siop.lag_pivot import SIOPLagPivot
from src.transform.siop.merge_actuals import SIOPMergeActuals


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="SIOP & E&O Reporting Pipeline")
    parser.add_argument("--all", action="store_true", help="Run full pipeline")
    parser.add_argument("--extract-only", action="store_true", help="Extract only")
    parser.add_argument("--transform-only", action="store_true", help="Transform only")
    parser.add_argument("--load-only", action="store_true", help="Load only")
    parser.add_argument("--quality-only", action="store_true", help="Quality checks only")
    parser.add_argument("--eo", action="store_true", help="Run E&O pipeline stages")
    parser.add_argument("--env", default="dev", help="Environment config")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = ConfigLoader.get_instance(args.env)

    PipelineLogger.setup(
        log_level=config.get("monitoring.log_level", "INFO"),
        log_rotation=config.get("monitoring.log_rotation", "10 MB"),
        log_retention=config.get("monitoring.log_retention", 3),
    )

    metrics = PipelineMetrics()
    metrics.start()
    alert = AlertManager(config.get("monitoring.slack_webhook"))
    db_path = config.get("database.path", str(WAREHOUSE_DIR / "siop_warehouse.db"))

    try:
        if args.quality_only:
            run_quality_checks(config, db_path)
            metrics.stop()
            return

        if args.all or args.extract_only or args.transform_only or args.load_only:
            run_pipeline_stages(args, config, db_path, metrics)

        if args.eo or args.all:
            run_eo_pipeline(config, db_path, metrics)

        if args.all or (not any([args.eo, args.extract_only, args.transform_only, args.load_only, args.quality_only])):
            run_pipeline_stages(args, config, db_path, metrics)

        metrics.stop()
        alert.notify_pipeline_complete(
            success=True,
            duration=metrics.total_duration or 0,
            row_count=metrics.summary().get("total_rows", 0),
        )
        logger.info("Pipeline completed successfully")

    except Exception as e:
        metrics.stop()
        alert.notify_pipeline_complete(
            success=False,
            duration=metrics.total_duration or 0,
            row_count=0,
        )
        logger.exception(f"Pipeline failed: {e}")
        sys.exit(1)


def run_pipeline_stages(args, config, db_path, metrics) -> None:
    xlsb_path = config.get("extract.xlsb_path", "")
    if not xlsb_path:
        logger.error("No XLSB path configured")
        sys.exit(1)

    reader = XLSBReader(xlsb_path, chunk_size=config.get("extract.chunk_size", 50000))

    # ----- EXTRACT -----
    if args.all or args.extract_only:
        logger.info("=== EXTRACT STAGE ===")
        t0 = time.time()
        forecast_df = reader.extract_forecast()
        actuals_df = reader.extract_actual()
        t1 = time.time()
        metrics.record_stage("extract", len(forecast_df) + len(actuals_df), t1 - t0)

        validator = RawDataValidator()
        errors = validator.validate_forecast(forecast_df)
        errors += validator.validate_actual(actuals_df)
        if errors:
            logger.warning(f"Validation errors: {len(errors)}")
            for e in errors[:10]:
                logger.warning(f"  - {e}")

        # Clean data: deduplicate & fill common nulls
        forecast_df = forecast_df.drop_duplicates()
        for col in forecast_df.columns:
            if forecast_df[col].isnull().sum() / len(forecast_df) > 0.5:
                forecast_df[col] = forecast_df[col].fillna("Unknown")
        actuals_df = actuals_df.drop_duplicates()

        # Cast key string columns to str for parquet compatibility
        for col in ["Item", "Country", "AsOfPeriod", "Period"]:
            if col in forecast_df.columns:
                forecast_df[col] = forecast_df[col].astype(str)
        for col in ["Item", "Country", "Period"]:
            if col in actuals_df.columns:
                actuals_df[col] = actuals_df[col].astype(str)

        staging_dir = Path("data/staging")
        staging_dir.mkdir(parents=True, exist_ok=True)
        forecast_df.to_parquet(staging_dir / "forecast_raw.parquet")
        actuals_df.to_parquet(staging_dir / "actual_raw.parquet")
        logger.info(f"Staged: forecast={len(forecast_df)} actuals={len(actuals_df)}")

    # ----- TRANSFORM -----
    if args.all or args.transform_only:
        logger.info("=== TRANSFORM STAGE ===")

        staging_dir = Path("data/staging")
        forecast_df = (
            reader.extract_forecast()
            if not staging_dir.joinpath("forecast_raw.parquet").exists()
            else pd.read_parquet(staging_dir / "forecast_raw.parquet")
        )
        actuals_df = (
            reader.extract_actual()
            if not staging_dir.joinpath("actual_raw.parquet").exists()
            else pd.read_parquet(staging_dir / "actual_raw.parquet")
        )

        t0 = time.time()
        lag_pivot = SIOPLagPivot()
        pivoted = lag_pivot.transform(forecast_df)
        metrics.record_stage("transform_lag", len(pivoted), time.time() - t0)

        t0 = time.time()
        merger = SIOPMergeActuals()
        merged = merger.transform(pivoted, actuals_df)
        metrics.record_stage("transform_merge", len(merged), time.time() - t0)

        t0 = time.time()
        kpi_calc = SIOPKPICalc()
        final = kpi_calc.transform(merged)
        metrics.record_stage("transform_kpi", len(final), time.time() - t0)

        final.to_parquet(staging_dir / "transformed_siop.parquet")
        logger.info(f"Transformed: {len(final)} rows")

    # ----- LOAD -----
    if args.all or args.load_only:
        logger.info("=== LOAD STAGE ===")

        staging_dir = Path("data/staging")

        final = pd.read_parquet(staging_dir / "transformed_siop.parquet")
        forecast_raw = pd.read_parquet(staging_dir / "forecast_raw.parquet")
        actuals_raw = pd.read_parquet(staging_dir / "actual_raw.parquet")

        t0 = time.time()
        schema_mgr = SchemaManager(db_path)
        schema_mgr.create_schema()
        schema_mgr.create_indexes()

        writer = SQLiteWriter(db_path)

        dim_builder = DimensionBuilder()
        dims = dim_builder.build_all(forecast_raw)

        writer.write_all(
            facts={"Forecast": final, "Actuals": actuals_raw},
            dimensions=dims,
        )
        metrics.record_stage("load", len(final) + len(actuals_raw), time.time() - t0)

        # Export CSVs
        exporter = CSVExporter()
        all_tables = {"Forecast": final, "Actuals": actuals_raw, **dims}
        exporter.export(all_tables)

    # ----- QUALITY -----
    if args.all:
        run_quality_checks(config, db_path, metrics)


def run_quality_checks(config, db_path, metrics=None) -> None:
    logger.info("=== QUALITY STAGE ===")

    staging_dir = Path("data/staging")
    checker = DataQualityChecker(
        fail_fast=config.get("quality.fail_fast", False),
        max_null_rate=config.get("quality.max_null_rate", 0.01),
    )

    tables = {}
    if staging_dir.joinpath("forecast_raw.parquet").exists():
        tables["Forecast"] = pd.read_parquet(staging_dir / "forecast_raw.parquet")
    if staging_dir.joinpath("actual_raw.parquet").exists():
        tables["Actual"] = pd.read_parquet(staging_dir / "actual_raw.parquet")
    if staging_dir.joinpath("transformed_siop.parquet").exists():
        tables["TransformedSIOP"] = pd.read_parquet(staging_dir / "transformed_siop.parquet")

    results = checker.check_all(tables)
    reporter = QualityReporter()
    report_path = reporter.generate_html(results)

    failed = [n for n, r in results.items() if not r.passed]
    if failed:
        logger.warning(f"Quality FAILED for tables: {failed}")
    else:
        logger.info("All quality checks passed")

    if metrics:
        metrics.record_stage("quality", sum(len(t) for t in tables.values()), 0)

    logger.info(f"Quality report: {report_path}")


def run_eo_pipeline(config, db_path, metrics) -> None:
    logger.info("=== E&O PIPELINE STAGE ===")
    eo_config = config.get("transform.eo", {})
    if not eo_config.get("enabled", False):
        logger.info("E&O pipeline disabled in config")
        return

    eo_source = config.get("extract.eo_path", "")
    if not eo_source:
        logger.warning("No E&O source path configured (extract.eo_path)")
        return

    try:
        t0 = time.time()
        from src.extract.xlsb_reader import XLSBReader
        reader = XLSBReader(eo_source)
        sheets = {"EO": reader.extract_all()}
        consolidator = EOConsolidator()
        consolidated = consolidator.transform(sheets)
        if consolidated.empty:
            logger.warning("No E&O data consolidated")
            return

        classifier = EOClassifier()
        classified = classifier.transform(consolidated)

        aggregator = EOAggregator()
        aggregated = aggregator.transform(classified)

        metrics.record_stage("eo_transform", len(aggregated), time.time() - t0)

        t0 = time.time()
        writer = SQLiteWriter(db_path)
        writer.write_fact("FactEandO", aggregated)
        metrics.record_stage("eo_load", len(aggregated), time.time() - t0)

        logger.info(f"E&O pipeline completed: {len(aggregated)} rows")

    except Exception as e:
        logger.exception(f"E&O pipeline failed: {e}")


if __name__ == "__main__":
    main()
