"""Fallback: create demo data if real pipeline fails."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pandas as pd
from loguru import logger

from src.dims.builder import DimensionBuilder
from src.load.schema_manager import SchemaManager
from src.load.sqlite_writer import SQLiteWriter


def create_demo_data():
    db_path = "data/warehouse/siop_warehouse.db"

    logger.info("Creating demo dataset...")

    np.random.seed(42)
    countries = ["US", "UK", "DE", "FR", "JP", "AU", "BR", "IN"]
    items = [f"ITEM_{i:05d}" for i in range(1, 501)]
    periods = [f"2024 P{m:02d}" for m in range(1, 13)]
    as_of_periods = ["2023 P10", "2023 P11", "2023 P12"]

    # ── DimCountry ──
    country_data = {
        "Country": countries,
        "CountryGroup": ["NAM", "EUR", "EUR", "EUR", "APAC", "APAC", "LATAM", "APAC"],
        "Cluster": ["NA", "EU", "EU", "EU", "AS", "OC", "SA", "AS"],
        "Region": ["AMER", "EMEA", "EMEA", "EMEA", "APAC", "APAC", "LATAM", "APAC"],
        "GlobalRegion": ["AMER", "EMEA", "EMEA", "EMEA", "APAC", "APAC", "LATAM", "APAC"],
    }
    dim_country = pd.DataFrame(country_data)
    dim_country["CountryID"] = range(1, len(dim_country) + 1)

    # ── DimPeriod ──
    period_data = []
    for i, p in enumerate(periods):
        year, month = 2024, i + 1
        period_data.append({
            "PeriodID": i + 1,
            "Period": p,
            "Year": year,
            "Month": month,
            "Quarter": f"Q{(month - 1) // 3 + 1}",
            "PeriodSort": year * 12 + month,
        })
    dim_period = pd.DataFrame(period_data)

    # ── DimItem ──
    dim_item = pd.DataFrame({"ItemID": range(1, len(items) + 1), "Item": items})

    # ── DimAsOfPeriod ──
    dim_aso = pd.DataFrame({
        "AsOfPeriodID": [1, 2, 3],
        "AsOfPeriod": as_of_periods,
        "Year": [2023, 2023, 2023],
        "Month": [10, 11, 12],
        "SnapshotLabel": ["Snapshot 1", "Snapshot 2", "Snapshot 3"],
        "SnapshotRank": [1, 2, 3],
    })

    # ── FactForecast (with lag columns) ──
    forecast_rows = []
    for item in items[:200]:
        for country in countries[:4]:
            for period in periods:
                base_rev = np.random.uniform(10, 500)
                base_non_rev = np.random.uniform(0, 20)
                base_capex = np.random.uniform(0, 50)
                forecast_rows.append({
                    "Item": item, "Country": country, "Period": period,
                    "Resultant_Revenue_Forecast": round(base_rev * np.random.uniform(0.9, 1.1), 2),
                    "Resultant_Non_Revenue_Forecast": round(base_non_rev * np.random.uniform(0.9, 1.1), 2),
                    "Resultant_CAPEX_Forecast": round(base_capex * np.random.uniform(0.9, 1.1), 2),
                    "Lag0_Revenue_Forecast": round(base_rev * np.random.uniform(0.85, 1.05), 2),
                    "Lag0_Non_Revenue_Forecast": round(base_non_rev * np.random.uniform(0.85, 1.05), 2),
                    "Lag0_CAPEX_Forecast": round(base_capex * np.random.uniform(0.85, 1.05), 2),
                    "Lag1_Revenue_Forecast": round(base_rev * np.random.uniform(0.8, 1.0), 2),
                    "Lag1_Non_Revenue_Forecast": round(base_non_rev * np.random.uniform(0.8, 1.0), 2),
                    "Lag1_CAPEX_Forecast": round(base_capex * np.random.uniform(0.8, 1.0), 2),
                })
    fact_forecast = pd.DataFrame(forecast_rows)

    # ── FactActuals ──
    actual_rows = []
    for item in items[:200]:
        for country in countries[:4]:
            for period in periods:
                actual_rows.append({
                    "Item": item, "Country": country, "Period": period,
                    "Actuals_Revenue_Qty": int(np.random.poisson(np.random.uniform(10, 500))),
                    "Actuals_NonRevenue_Qty": int(np.random.poisson(np.random.uniform(0, 15))),
                    "Actuals_Capex_Qty": int(np.random.poisson(np.random.uniform(0, 40))),
                })
    fact_actuals = pd.DataFrame(actual_rows)

    # ── FactEandO ──
    eo_types = ["Excess", "Obsolete"]
    eo_rows = []
    for country in countries[:4]:
        for period in periods:
            for tp in eo_types:
                eo_rows.append({
                    "Period": period, "Country": country, "Type": tp,
                    "Excess_Qty": np.random.randint(10, 500),
                    "Obsolete_Qty": np.random.randint(1, 100),
                    "EandO_Qty": np.random.randint(10, 600),
                    "EandO_USD": round(np.random.uniform(1000, 50000), 2),
                    "Total_Inventory": np.random.randint(1000, 10000),
                })
    fact_eo = pd.DataFrame(eo_rows)

    # ── Write to SQLite ──
    schema = SchemaManager(db_path)
    schema.create_schema()
    schema.create_indexes()

    writer = SQLiteWriter(db_path)
    writer.write_dimension("DimCountry", dim_country)
    writer.write_dimension("DimPeriod", dim_period)
    writer.write_dimension("DimItem", dim_item)
    writer.write_dimension("DimAsOfPeriod", dim_aso)
    writer.write_fact("FactForecast", fact_forecast)
    writer.write_fact("FactActuals", fact_actuals)
    writer.write_fact("FactEandO", fact_eo)

    logger.info(f"Demo data created: {len(fact_forecast)} forecast, {len(fact_actuals)} actuals, {len(fact_eo)} eo rows")


if __name__ == "__main__":
    create_demo_data()
