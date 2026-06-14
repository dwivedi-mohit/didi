# Operations Runbook

## Daily Operations

### Scheduled ETL Run
- **Time**: 06:00 UTC weekdays
- **Trigger**: Windows Task Scheduler or cron
- **Duration**: ~5-15 minutes
- **Output**: Updated SQLite database + CSV exports
- **Log**: `logs/pipeline_YYYY-MM-DD.log`

### Health Check
```bash
# Check last run status
grep "completed successfully" logs/pipeline_*.log | tail -5

# Check row counts
python -c "from src.load.schema_manager import SchemaManager; s=SchemaManager('data/warehouse/siop_warehouse.db'); print({t: s.get_table_count(t) for t in ['FactForecast','FactActuals','DimCountry','DimPeriod','DimItem']})"

# View quality report
ls -la data/warehouse/reports/*.html
```

## Common Issues

### Issue: XLSB file not found
```
Error: XLSB file not found: path/to/file.xlsb
```
**Fix**: Update `config/default.yaml` → `extract.xlsb_path` to correct path
```bash
python -m pipeline.run --extract-only  # test extraction
python -m pipeline.run --all           # full pipeline
```

### Issue: pyxlsb import error
```
ModuleNotFoundError: No module named 'pyxlsb'
```
**Fix**: 
```bash
pip install pyxlsb
```
Or use win32com fallback (Windows only):
```bash
pip install pywin32
```

### Issue: Empty transformed data
```
Quality FAILED: TransformedSIOP
```
**Cause**: Merge keys don't match between forecast and actuals (string casing, spaces)
**Fix**: Check merge keys:
```bash
python -c "
import pandas as pd
f = pd.read_parquet('data/staging/forecast_raw.parquet')
a = pd.read_parquet('data/staging/actual_raw.parquet')
print('Forecast periods:', f['Period'].unique()[:5])
print('Actual periods:', a['Period'].unique()[:5])
print('Common:', set(f['Period']) & set(a['Period']))
"
```

### Issue: Low Forecast Accuracy
```
Forecast Accuracy % = 0.2 (very low)
```
**Investigate**:
1. Check if AsOfPeriod mapping is correct (latest snapshot should be "Resultant")
2. Verify Actuals data covers the same Periods
3. Check for data type mismatches in merge columns

## Monitoring

### Log Files
| File | Purpose | Retention |
|---|---|---|
| `logs/pipeline_*.log` | JSON-structured debug logs | 3 rotations (30 MB) |
| `logs/errors_*.log` | ERROR-level only | 7 rotations (350 MB) |

### Metrics (per run)
| Metric | Healthy Range | Alert If |
|---|---|---|
| Pipeline duration | 5-15 min | > 30 min |
| Forecast rows extracted | 240K-250K | < 200K or > 300K |
| Actuals rows extracted | 490K-510K | < 400K or > 600K |
| Quality checks passed | All (100%) | Any failure |
| Null rate (any column) | < 1% | > 1% |
| Duplicate rows | 0 | > 0 |

### Alert Channels
- **Slack**: Pipeline completion/failure notifications via webhook
- **Log files**: All events captured in structured format
- **Exit codes**: 0 = success, 1 = failure (used by scheduled tasks)

## Recovery

### Pipeline Failure
1. Check `logs/errors_*.log` for the failure
2. Fix the issue (file path, data format, etc.)
3. Re-run: `python -m pipeline.run --all`
4. Verify quality report

### Data Corruption
1. Delete staging: `rm -rf data/staging/*`
2. Delete warehouse: `rm -f data/warehouse/siop_warehouse.db`
3. Re-run full pipeline
4. Verify row counts

### Power BI Connection Issues
1. Check SQLite file exists: `Test-Path data/warehouse/siop_warehouse.db`
2. Check Power BI data source credentials
3. Refresh dataset in Power BI Desktop
4. Re-publish to Power BI Service
