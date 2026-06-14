# ETL Pipeline Documentation

## Overview

The ETL pipeline transforms raw XLSB forecast and actuals data into a star-schema SQLite database ready for Power BI consumption.

## Pipeline Stages

### 1. Extract
- **Input**: `Case Study 2 SIOP Reporting.xlsb`
- **Sheets**: Forecast (246K rows, 15 cols), Actual (500K rows, 6 cols)
- **Method**: `pyxlsb` library (falls back to `win32com` + Excel COM on Windows)
- **Output**: Raw Parquet files in `data/staging/`
- **Validation**: Column existence, null rates, data type checks

**Run**: `python -m src.extract.xlsb_reader`

### 2. Transform — SIOP
- **Lag Pivot**: Sorts AsOfPeriods chronologically → maps latest 3 to Resultant/Lag0/Lag1
- **Merge Actuals**: Left join pivoted forecast → actuals on (Period, Item, Country)
- **KPI Calc**: Computes Forecast Accuracy % and Forecast Bias % per lag

**Run**: `python -m src.transform.siop.lag_pivot`

### 3. Transform — E&O
- **Consolidate**: Append entity sheets with EntityCode marker
- **Classify**: Split into Excess/Obsolete rows with unified EandO_Qty
- **Aggregate**: Group by Period, Region, Country, Type → sum metrics

### 4. Build Dimensions
- DimCountry (with hierarchy: Global → Region → Cluster → CountryGroup → Country)
- DimPeriod (with Year, Month, Quarter, PeriodSort)
- DimItem
- DimAsOfPeriod (with SnapshotLabel, SnapshotRank)

### 5. Load
- **Database**: SQLite via SQLAlchemy
- **Tables**: FactForecast, FactActuals, FactEandO, Dim* (5 tables)
- **Indexes**: Primary key, foreign key, and query performance indexes
- **Export**: CSV copies in `data/warehouse/exports/`

### 6. Quality
- Row count checks (no zero-row tables)
- Null rate thresholds (<1%)
- Duplicate detection
- HTML quality report generated to `data/warehouse/reports/`

## Running the Pipeline

### Local
```bash
# Full pipeline
python -m pipeline.run --all

# Individual stages
python -m pipeline.run --extract-only
python -m pipeline.run --transform-only
python -m pipeline.run --load-only
python -m pipeline.run --quality-only
```

### Docker
```bash
docker compose up pipeline
docker compose up quality
```

### Production Schedule
- **Windows**: `schedulers\schedule_windows.ps1` → Daily at 06:00
- **Linux**: `schedulers/cron_entry.sh` → `0 6 * * 1-5`

## Configuration

Environment configs in `config/` directory:
| File | Purpose |
|---|---|
| `default.yaml` | Base config |
| `dev.yaml` | Dev overrides (verbose logging) |
| `staging.yaml` | Staging settings |
| `prod.yaml` | Production settings |

Key config values:
```yaml
extract:
  xlsb_path: path/to/source.xlsb
  chunk_size: 50000
quality:
  fail_fast: false
  max_null_rate: 0.01
monitoring:
  log_level: INFO
  slack_webhook: ${SLACK_WEBHOOK}
```

## Error Handling

- Failed extractions → fallback to win32com
- Null values → fill with 0 for float columns
- Missing merge keys → log warning, continue with available keys
- Quality checks exceed threshold → log error, don't block pipeline
- Pipeline exceptions → Slack notification + exit code 1
