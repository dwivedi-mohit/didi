# SIOP & E&O Reporting — Localhost Deployment
# Run this script to populate the database and start the web server

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  SIOP & E&O Reporting — Local Deployment" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

$ProjectRoot = "E:\DIDI PROJECT 3"
$DbPath = "$ProjectRoot\data\warehouse\siop_warehouse.db"

# Step 1: Check if database already exists and has data
$needsSeed = $true
if (Test-Path $DbPath) {
    $size = (Get-Item $DbPath).Length
    if ($size -gt 10000) {
        Write-Host "✓ Database exists ($([math]::Round($size/1KB, 1)) KB)" -ForegroundColor Green
        $needsSeed = $false
    }
}

# Step 2: Seed the database if needed
if ($needsSeed) {
    Write-Host ""
    Write-Host "Seeding database from source XLSB..." -ForegroundColor Yellow
    $env:PYTHONPATH = $ProjectRoot
    python -c @"
import sys, time
sys.path.insert(0, '$ProjectRoot')
from src.extract.xlsb_reader import XLSBReader
from src.transform.siop.lag_pivot import SIOPLagPivot
from src.transform.siop.merge_actuals import SIOPMergeActuals
from src.transform.siop.kpi_calc import SIOPKPICalc
from src.dims.builder import DimensionBuilder
from src.load.sqlite_writer import SQLiteWriter
from src.load.schema_manager import SchemaManager
from pathlib import Path

print('  Reading XLSB...')
reader = XLSBReader('C:/Users/Mohit/Downloads/Case Study 2  SIOP Reporting.xlsb')
forecast = reader.extract_forecast()
actuals = reader.extract_actual()

print(f'  Forecast: {len(forecast)} rows')
print(f'  Actuals: {len(actuals)} rows')

print('  Building dimensions...')
dims = DimensionBuilder().build_all(forecast)

print('  Pivoting SIOP lags...')
pivoted = SIOPLagPivot().transform(forecast)

print('  Merging with actuals...')
merged = SIOPMergeActuals().transform(pivoted, actuals)

print('  Calculating KPIs...')
final = SIOPKPICalc().transform(merged)

print('  Creating database schema...')
db_path = '$DbPath'
Path(db_path).parent.mkdir(parents=True, exist_ok=True)
schema = SchemaManager(db_path)
schema.create_schema()
schema.create_indexes()

print('  Loading data...')
writer = SQLiteWriter(db_path)
writer.write_all({'Forecast': final, 'Actuals': actuals}, dims)

print('  Done!')
"@ 2>&1

    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "Pipeline failed. Creating demo dataset instead..." -ForegroundColor Red
        python -m deploy.create_demo_data
    } else {
        Write-Host "✓ Database seeded successfully" -ForegroundColor Green
    }
}

# Step 3: Start the web server
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Starting server at http://localhost:8000" -ForegroundColor Green
Write-Host "  API Docs at  http://localhost:8000/docs" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

$env:PYTHONPATH = $ProjectRoot
python -m uvicorn deploy.app:app --host 0.0.0.0 --port 8000 --reload
