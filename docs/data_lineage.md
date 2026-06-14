# Data Lineage Documentation

## SIOP Pipeline

```
Source: XLSB (Forecast sheet)
  Columns: Item, Country, AsOfPeriod, Period, PeriodOffset,
           Segmentation_*, Lifecycle, Set_vs_FG, Forecast values
  Rows: 246,478
  │
  ▼
extract.py (XLSBReader.extract_forecast)
  │
  ├── Validated? RawDataValidator.validate_forecast()
  │     - Check required columns
  │     - Check null rates
  │     - Check PeriodOffset range (1-12)
  │     - Check non-negative forecast values
  │
  ▼
data/staging/forecast_raw.parquet (246,478 rows, 15 cols)
  │
  ▼
transform/siop/lag_pivot.py (SIOPLagPivot)
  │  Sorts AsOfPeriods, selects latest 3:
  │  - Latest   → "Resultant" label
  │  - Previous → "Lag0" label
  │  - Older    → "Lag1" label
  │  Pivots from 3 forecast columns to 9 lag columns
  │
  ▼
transformed (pivoted) DataFrame (~246K rows, ~20 cols)
  │
  ▼
transform/siop/merge_actuals.py (SIOPMergeActuals)
  │  Merges with Actuals on Period, Item, Country (left join)
  │
  ▼
data/staging/merged_siop.parquet (~246K+ rows)
  │
  ▼
transform/siop/kpi_calc.py (SIOPKPICalc)
  │  Calculates per-lag:
  │  - Forecast Accuracy % = 1 - ABS(Lag - Actual) / Actual
  │  - Forecast Bias % = (Lag - Actual) / Actual
  │  Adds: Accuracy_Resultant, Bias_Resultant, Accuracy_Lag0, etc.
  │
  ▼
data/staging/transformed_siop.parquet (final)
  │
  ▼
load/sqlite_writer.py (SQLiteWriter.write_all)
  ├── FactForecast (transformed data)
  ├── FactActuals (original actuals)
  ├── DimCountry (from forecast raw)
  ├── DimPeriod (from forecast raw)
  ├── DimItem (from forecast raw)
  └── DimAsOfPeriod (from forecast raw)

  ▼
data/warehouse/siop_warehouse.db
  │
  ▼
Power BI Desktop → SIOP Report.pbip
  ├── DAX Measures: Forecast Accuracy %, Forecast Bias %
  ├── Dynamic measures with Lag Selection slicer
  └── Executive charts: Revenue, Non-Revenue, CAPEX by Country
```

## E&O Pipeline

```
Source: Excel workbooks (Entity sheets per country)
  │
  ▼
extract → Multiple DataFrames (one per entity)
  │
  ▼
transform/eo/consolidator.py (EOConsolidator)
  │  Appends all entity sheets with EntityCode column
  │
  ▼
Consolidated DataFrame (all entities together)
  │
  ▼
transform/eo/classifier.py (EOClassifier)
  │  Splits into Excess type and Obsolete type rows
  │  Creates unified "EandO_Qty" column
  │
  ▼
Classified DataFrame (2x rows: Excess + Obsolete)
  │
  ▼
transform/eo/aggregator.py (EOAggregator)
  │  Groups by Period, Region, Country, BU, Brand, Type
  │  Calculates E&O Percentage against Total Inventory
  │
  ▼
Aggregated DataFrame
  │
  ▼
load/sqlite_writer.py → FactEandO table
```

## Data Quality Gates

```
Extract  ──► Schema validation (columns exist, correct types)
                │
                ▼
Transform ──► Null checks, range checks, duplicate detection
                │
                ▼
Load      ──► Row count validation, referential integrity
                │
                ▼
Post-Load ──► Great Expectations suite (full profile)
                │
                ▼
           Quality Report (HTML)
```

## Version History

| Version | Date | Changes |
|---|---|---|
| 1.0 | June 2026 | Initial pipeline. SIOP + E&O transforms, SQLite load, DAX measures |
