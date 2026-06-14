# SIOP & E&O Reporting Pipeline

Production-grade ETL pipeline for Sales, Inventory & Operations Planning (SIOP) and Excess & Obsolete (E&O) Power BI reporting.

## Architecture

```
XLSB Source Files
      │
      ▼
   extract.py ──► Pandas DataFrames
      │
      ├──► transform/eo/ ──► FactEandO + Dims ──► SQLite + CSV
      │
      └──► transform/siop/ ──► Forecast Pivoted + Merged ──► SQLite + CSV
                                    │
                                    ▼
                           Power BI Dashboards
```

## Quick Start

```bash
# Install dependencies
make install-dev

# Run full pipeline
make run

# Run quality checks
make quality

# Run tests
make test
```

## Project Structure

```
├── src/              Core ETL modules (extract, transform, load)
├── pipeline/         Orchestration and flow definitions
├── config/           Environment-specific YAML configs
├── dax/              DAX measure definitions for Power BI
├── sql/              Database schema and analytical views
├── powerbi/          Power BI project files and deployment scripts
├── tests/            pytest test suite
├── docs/             Architecture and operations documentation
├── data/             Raw, staging, and warehouse data
└── .github/          CI/CD workflows
```

## Commands

| Command | Description |
|---|---|
| `make install` | Install production dependencies |
| `make dev` | Install dev deps + lint + test + run |
| `make lint` | Run black, isort, flake8, mypy |
| `make test` | Run pytest with coverage |
| `make run` | Execute full ETL pipeline |
| `make docker-build` | Build Docker image |
| `make quality` | Run data quality checks |

## Tech Stack

- **Language:** Python 3.11
- **Data:** Pandas, PyXLSB, SQLAlchemy
- **Database:** SQLite (star schema)
- **BI:** Power BI (DAX measures, .pbip project)
- **DevOps:** Docker, GitHub Actions, DVC, Prefect
