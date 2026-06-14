# SIOP & E&O Reporting Pipeline

Production-grade ETL pipeline for **Sales, Inventory & Operations Planning (SIOP)** and **Excess & Obsolete (E&O)** Power BI reporting. Transforms raw XLSB forecast/actuals into a star-schema SQLite warehouse with KPI calculation, predictive modeling, and a localhost web dashboard.

## Architecture

```
XLSB Source Files (Case Study 2 SIOP Reporting.xlsb)
        │
        ▼
     extract.py ──► Pandas DataFrames (246K forecast + 500K actuals)
        │
        ├──► transform/siop/lag_pivot.py ──► Resultant / Lag0 / Lag1 columns
        │         ├──► merge_actuals.py ──► Join with actuals on (Item, Country, Period)
        │         └──► kpi_calc.py ──► Forecast Accuracy %, Bias %
        │
        ├──► transform/eo/consolidator.py ──► Entity sheet consolidation
        │         ├──► classifier.py ──► Excess / Obsolete split
        │         └──► aggregator.py ──► Period/Region/Country/Type aggregation
        │
        ├──► dims/builder.py ──► DimCountry, DimPeriod, DimItem, DimAsOfPeriod
        │
        ├──► load/sqlite_writer.py ──► SQLite warehouse (star schema)
        ├──► load/csv_exporter.py ──► CSV exports for Power BI
        │
        └──► quality/checks.py ──► Null rate, duplicate, row count validation
                       │
                       ▼
              Power BI Dashboards (.pbip)
              FastAPI Localhost Web App (:8080)
```

## Project Structure

```
├── src/               Core ETL modules
│   ├── extract/       XLSBReader, RawDataValidator
│   ├── transform/
│   │   ├── siop/      LagPivot, MergeActuals, KPICalc
│   │   └── eo/        Consolidator, Classifier, Aggregator
│   ├── load/          SQLiteWriter, SchemaManager, CSVExporter
│   ├── dims/          Dimension builder (Country, Period, Item, AsOfPeriod)
│   ├── model/         Predictive model (features, train, evaluate, predict)
│   ├── monitoring/    Logger, metrics, Slack alerts
│   ├── quality/       DataQualityChecker, QualityReporter
│   ├── security/      Row-level security roles, secrets manager
│   ├── dax/           DAX measure generation
│   └── config/        YAML config loader (env-aware)
├── pipeline/          Orchestration
│   ├── run.py         Main entry point (--all, --eo, --extract/transform/load/quality-only)
│   ├── dvc.yaml       DVC pipeline stages
│   ├── params.yaml    Pipeline parameters
│   └── flows/         Prefect flow definitions (SIOP, E&O, full)
├── config/            YAML per environment (dev/staging/prod)
├── deploy/            FastAPI web app (localhost:8080)
├── powerbi/           Power BI project files
│   ├── project/       SIOP_Report.pbip + EandO_Report.pbip
│   ├── datasets/      .pbid dataset definitions
│   ├── tabular-editor/ DAX measures + RLS roles JSON
│   └── reports/       Report metadata
├── sql/               Schema DDL, migrations, analytical views
├── dax/               DAX reference docs (SIOP + E&O measures)
├── tests/             12 pytest files (extract, dims, load, transform, quality, pipeline)
├── notebooks/         EDA + data quality + predictive model notebooks
├── schedulers/        Windows Task Scheduler + cron scripts
├── .github/           CI/CD workflows
│   ├── workflows/ci.yml              Lint → Test → Docker build
│   ├── workflows/cd.yml              Deploy staging → production
│   ├── workflows/scheduled_etl.yml   Daily ETL at 06:00 UTC
│   └── workflows/data_quality.yml    Weekly quality report
└── docs/              Architecture, PRD, deployment, security, operations
```

## Quick Start

### Prerequisites
- Python 3.10+
- Source XLSB file (download from case study or set `XLSB_PATH` env var)
- Power BI Desktop (optional, for report authoring)

### Setup

```bash
# Clone
git clone https://github.com/dwivedi-mohit/didi.git
cd didi

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # dev extras (pytest, linting)

# Or via Make
make install-dev
```

### Set Source Data Path

```powershell
# Windows PowerShell - set absolute path to your XLSB file
$env:XLSB_PATH="C:\path\to\Case Study 2  SIOP Reporting.xlsb"

# Or edit config/default.yaml to point to the file
```

### Run the Pipeline

```bash
# Full pipeline (extract → transform → load → quality)
python -m pipeline.run --all

# Or via Make
make run
```

### Stage Selection

| Command | What It Does |
|---|---|
| `python -m pipeline.run --all` | Full ETL + E&O + quality |
| `python -m pipeline.run --extract-only` | Extract raw data → Parquet staging |
| `python -m pipeline.run --transform-only` | Lag pivot + merge + KPI calc |
| `python -m pipeline.run --load-only` | Build dimensions + load SQLite + CSV export |
| `python -m pipeline.run --quality-only` | Run quality checks on staged data |
| `python -m pipeline.run --eo` | Run E&O pipeline only |

### Localhost Web Dashboard

```bash
# Start FastAPI server
python -m uvicorn deploy.app:app --host 0.0.0.0 --port 8080 --reload

# Open in browser
# http://localhost:8080
```

### Power BI

Open `powerbi/project/SIOP_Report/SIOP_Report.pbip` and point data source to `data/warehouse/siop_warehouse.db`.

## Pipeline Output

After a successful run (`--all`):

| Table | Rows | Description |
|---|---|---|
| `FactForecast` | ~211K | 9 lag columns (Resultant/Lag0/Lag1 × Revenue/Non-Revenue/CAPEX) + KPI columns |
| `FactActuals` | ~58K | Deduplicated actuals data |
| `DimCountry` | 1,228 | Country hierarchy (Global → Region → Cluster → CountryGroup → Country) |
| `DimPeriod` | 15 | Period with Year, Month, Quarter, PeriodSort |
| `DimItem` | 6,676 | Product/item master |
| `DimAsOfPeriod` | 3 | Snapshot labels (2023 P10, P11, P12) with rank |
| CSV exports | — | All 6 tables exported to `data/warehouse/exports/` |
| Quality report | — | HTML report in `data/warehouse/reports/` |

### Star Schema

```
DimCountry ◄──┐                   ┌──► DimItem
               │                   │
               FactForecast ──► FactActuals
               │                   │
DimPeriod  ◄──┘                   └──► DimPeriod
               │
               FactEandO
               │
          DimType (Excess/Obsolete)
```

## API Endpoints (Localhost)

| Route | Description |
|---|---|
| `/` | Dashboard — DB status, table list, row counts |
| `/tables` | All warehouse tables |
| `/table/{name}` | Paginated table browser |
| `/kpis` | Forecast Accuracy KPI table with trend indicators |
| `/api/status` | JSON — database health |
| `/api/tables` | JSON — table listing with row counts |
| `/api/table/{name}` | JSON — paginated table data |
| `/api/kpis/forecast-accuracy` | JSON — accuracy KPI data |
| `/api/dimensions` | JSON — dimension table data |
| `/docs` | OpenAPI documentation |

## Power BI Dashboards

### SIOP Report (3 Pages)
1. **Executive Dashboard** — Revenue/Non-Revenue/CAPEX by Country, Lag Selection slicer, KPI cards
2. **Forecast Accuracy KPIs** — Accuracy % by Period/Country, trend indicators (Improving/Declining/Stable), color-coded thresholds
3. **Predictive Model** — Actual vs Predicted, MAE/RMSE/R², accuracy bucket distribution, residual analysis

### E&O Report
- Excess & Obsolete tracking by Period, Region, Country, Business Unit, Brand
- MoM comparison with Growth $ and %
- Dynamic slicers for all hierarchies

### DAX Measures
- Dynamic Lag Selection (SWITCH-based, disconnected LagSelector table)
- Forecast Accuracy % = `1 - ABS(Lags - Actuals) / Actuals`
- Forecast Bias % = `(Lags - Actuals) / Actuals`
- E&O Growth = `Current Month - Previous Month`
- E&O % = `Excess Qty / Total Inventory`

## Predictive Model

Located in `src/model/`:

| Component | File | Description |
|---|---|---|
| Feature engineering | `features.py` | Lag values, aggregates, trends, temporal features, country-level stats |
| Training | `train.py` | Multi-model comparison (Linear, Ridge, RF, GradientBoosting) |
| Evaluation | `evaluate.py` | MAE, RMSE, MAPE, R², Forecast Accuracy % |
| Prediction | `predict.py` | Generate predictions → FactPrediction table |
| Runner | `run.py` | End-to-end model pipeline |
| Debug | `_debug_model.py` | Standalone training script (removed from repo) |

## Docker

```bash
# Build
docker compose build

# Run pipeline
docker compose run pipeline

# Run quality
docker compose run quality
```

## CI/CD (GitHub Actions)

| Workflow | Trigger | Description |
|---|---|---|
| `ci.yml` | Push/PR to main/develop | Lint → Test (3.10 + 3.11) → Docker build |
| `cd.yml` | Push to main (staging → prod) | Staging deploy → Manual approve → Prod deploy |
| `scheduled_etl.yml` | Weekdays 06:00 UTC | Full pipeline → Quality → Upload report |
| `data_quality.yml` | Weekly Monday 08:00 UTC | Quality suite → Publish HTML report to Pages |

## Configuration

Environment configs in `config/`:

| File | Environment | DB Path | Log Level |
|---|---|---|---|
| `default.yaml` | Base (all) | `data/warehouse/siop_warehouse.db` | INFO |
| `dev.yaml` | Development | Same as default | DEBUG |
| `staging.yaml` | Staging | `/app/data/warehouse/...` | INFO |
| `prod.yaml` | Production | `/app/data/warehouse/...` | WARNING |

Key config values support env var substitution (e.g. `${XLSB_PATH:-data/raw/siop_source.xlsb}`).

## Data Quality Checks

The pipeline validates data at each stage:

| Check | Threshold | Behavior |
|---|---|---|
| Null rate (per column) | < 5% | Warning + logged |
| Duplicate rows | 0 | Warning + logged |
| Empty table | — | Error + logged |
| Row count regression | < 90% of expected | Warning + logged |

Quality reports are generated as HTML in `data/warehouse/reports/`.

## Scheduling

### Windows Task Scheduler
```powershell
powershell -ExecutionPolicy Bypass -File schedulers\schedule_windows.ps1
```

### Cron (Linux)
```
0 6 * * 1-5 cd /path/to/didi && python -m pipeline.run --all
```

## Security

- **Row-Level Security**: 3 Power BI roles (RegionAnalyst, CountryAnalyst, GlobalViewer)
- **Secrets**: Managed via `.env` + GitHub Secrets (never committed)
- **Container**: Runs as non-root `app` user
- **Dependencies**: Dependabot weekly scanning

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Data | Pandas, PyXLSB, NumPy |
| Database | SQLite (SQLAlchemy) |
| ML | scikit-learn, statsmodels, Prophet |
| BI | Power BI Desktop (.pbip), DAX, Tabular Editor |
| Web | FastAPI, Uvicorn |
| DevOps | Docker, GitHub Actions, DVC, Prefect |
| Quality | pytest, pytest-cov, flake8, mypy, black, isort |

## Commands

| Command | Description |
|---|---|
| `make install` | Install production dependencies |
| `make install-dev` | Install dev deps |
| `make dev` | Install deps → lint → test → run |
| `make lint` | black, isort, flake8, mypy |
| `make test` | pytest with coverage (HTML report) |
| `make run` | Execute full ETL pipeline |
| `make format` | Auto-format code (black + isort) |
| `make docker-build` | docker compose build |
| `make quality` | Run data quality checks |
| `make clean` | Clean cache, staging, warehouse |

## Related Docs

- [Architecture](docs/architecture.md)
- [Data Model](docs/data_model.md)
- [Data Lineage](docs/data_lineage.md)
- [ETL Pipeline](docs/etl_pipeline.md)
- [PRD](docs/PRD.md)
- [Submission Report](docs/SUBMISSION_REPORT.md)
- [Deployment](docs/deployment.md)
- [Security](docs/security.md)
- [Operations Runbook](docs/operations.md)
