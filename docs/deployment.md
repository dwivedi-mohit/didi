# Deployment Guide

## Prerequisites

- Python 3.10+
- Docker (optional, for containerized deployment)
- Power BI Desktop (for report authoring)
- Tabular Editor (optional, for measure deployment)

## Local Development

```bash
# Clone and setup
git clone <repo-url> && cd <repo>
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements-dev.txt

# Run full pipeline
make dev
```

## Docker Deployment

```bash
# Build
docker compose build

# Run pipeline
docker compose run pipeline

# Run quality checks
docker compose run quality
```

## Production Deployment (Windows Server)

1. Install Python 3.11
2. Clone repo to `E:\DIDI PROJECT 3\`
3. Setup virtual environment and install deps
4. Configure `config/prod.yaml` with correct paths
5. Register scheduled task:
   ```powershell
   powershell -ExecutionPolicy Bypass -File schedulers\schedule_windows.ps1
   ```

## CI/CD (GitHub Actions)

### CI Pipeline (every push)
```
1. Lint (black, isort, flake8, mypy)
2. Test (pytest with coverage, Python 3.10 + 3.11)
3. Build Docker image
```

### CD Pipeline (merge to main)
```
1. Build Docker image
2. Deploy to staging
3. Run smoke tests
4. Approve gate
5. Deploy to production
```

### Scheduled ETL (weekdays 06:00)
```
1. Run full pipeline (--all)
2. Run quality checks
3. Upload quality report artifact
```

## Power BI Deployment

### Manual
1. Run ETL pipeline → generates `siop_warehouse.db`
2. Open Power BI Desktop → Connect to SQLite DB
3. Import tables, apply DAX measures
4. Publish to Power BI Service workspace

### Automated (via Tabular Editor)
```powershell
.\powerbi\tabular-editor\deploy.ps1 -Server "<server>" -Dataset "<dataset>"
```

## Environment-Specific Configs

| Environment | Config File | DB Path | Log Level |
|---|---|---|---|
| Dev | `config/dev.yaml` | `data/warehouse/siop_warehouse.db` | DEBUG |
| Staging | `config/staging.yaml` | `/app/data/warehouse/siop_warehouse.db` | INFO |
| Production | `config/prod.yaml` | `/app/data/warehouse/siop_warehouse.db` | WARNING |

## Verification Checklist

After deployment, verify:
- [ ] Pipeline runs without errors
- [ ] SQLite database is populated with all tables
- [ ] Row counts match expectations (~246K forecast, ~500K actuals)
- [ ] Quality report shows all checks passing
- [ ] Power BI can connect to database
- [ ] DAX measures calculate correctly
- [ ] Scheduled task triggers on time
