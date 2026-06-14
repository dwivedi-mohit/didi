# Architecture Documentation

## System Context (C4 Level 1)

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   XLSB       │     │   Power BI   │     │   ETL        │
│   Source     │────▶│   Desktop    │◀────│   Pipeline   │
│   Files      │     │   Reports    │     │   (Python)   │
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                                                  ▼
                                          ┌──────────────┐
                                          │   SQLite     │
                                          │   Warehouse  │
                                          └──────────────┘
```

## Container Diagram (C4 Level 2)

```
┌─────────────────────────────────────────────────────────────────┐
│                      ETL Pipeline (Python)                       │
│  ┌─────────┐   ┌──────────┐   ┌─────────┐   ┌──────────────┐  │
│  │Extract  │──▶│Transform │──▶│  Load   │──▶│   Quality    │  │
│  │(pyxlsb) │   │(Pandas)  │   │(SQLAlch)│   │  (pytest/GE) │  │
│  └─────────┘   └──────────┘   └─────────┘   └──────────────┘  │
└─────────────────────────────────────────────────────────────────┘
         │               │               │               │
         ▼               ▼               ▼               ▼
┌────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ XLSB Files │  │   Parquet   │  │   SQLite DB  │  │ Quality Rpt  │
│ (raw)      │  │ (staging)   │  │ (warehouse)  │  │ (HTML)       │
└────────────┘  └──────────────┘  └──────────────┘  └──────────────┘
```

## Component Diagram (C4 Level 3)

### Extract Component
```
XLSBReader
├── extract_forecast() → pd.DataFrame (246K rows, 15 cols)
├── extract_actual()   → pd.DataFrame (500K rows, 6 cols)
├── extract_all()      → Dict[str, pd.DataFrame]
├── extract_forecast_chunked() → Iterator[pd.DataFrame]
└── _read_sheet()      → pyxlsb (primary) or win32com (fallback)
```

### Transform Component
```
SIOPLagPivot
├── transform() → Resultant/Lag0/Lag1 columns
└── _get_sorted_as_of_periods() → sorted list

SIOPMergeActuals
└── transform() → merge on Period, Item, Country

SIOPKPICalc
└── transform() → Forecast Accuracy %, Bias %

EOConsolidator → EOClassifier → EOAggregator
```

### Load Component
```
SQLiteWriter
├── write_fact() → INSERT with chunks
├── write_dimension() → INSERT
└── write_all() → bulk load

CSVExporter
└── export() → CSV per table

SchemaManager
├── create_schema() → DDL
└── create_indexes() → performance
```

## Data Flow

```
Source             Staging              Warehouse            BI
─────────────────────────────────────────────────────────────────
XLSB               .parquet             SQLite DB            Power BI
Forecast ──────▶ forecast_raw ──────▶ FactForecast ──────▶ Reports
Actual  ──────▶ actual_raw  ──────▶ FactActuals  ──────▶ + DAX
                                     DimCountry
                                     DimPeriod
                                     DimItem
                                     DimAsOfPeriod
```

## Deployment View

```
┌─────────────────────────────────────────────────────────┐
│                      Docker Container                    │
│  ┌─────────────────────────────────────────────────────┐ │
│  │  python:3.11-slim                                   │ │
│  │  ├── src/       (Python modules)                    │ │
│  │  ├── config/    (YAML environment configs)          │ │
│  │  ├── pipeline/  (orchestration)                     │ │
│  │  └── data/      (warehouse volume)                  │ │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
         │
         ├── Local Dev:  `make run`
         ├── Docker:     `docker compose up pipeline`
         ├── Scheduled:  Task Scheduler / cron (daily 06:00)
         └── CI/CD:      GitHub Actions (on push + nightly)
```

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Extract | pyxlsb, win32com | Read XLSB files |
| Transform | pandas, numpy | Data transformation |
| Load | SQLAlchemy, SQLite | Star schema warehouse |
| Quality | DataQualityChecker, Great Expectations | Data validation |
| Monitoring | loguru, PipelineMetrics | Logging + metrics |
| Orchestration | Prefect (optional), Makefile | Pipeline orchestration |
| BI | Power BI (DAX) | Reporting and visualization |
| CI/CD | GitHub Actions | Automated testing + deploy |
| Container | Docker | Reproducible environment |
| Versioning | DVC (optional) | Data version control |
