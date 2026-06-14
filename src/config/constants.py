from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
STAGING_DIR = PROJECT_ROOT / "data" / "staging"
WAREHOUSE_DIR = PROJECT_ROOT / "data" / "warehouse"
EXPORT_DIR = WAREHOUSE_DIR / "exports"
LOGS_DIR = PROJECT_ROOT / "logs"

FORECAST_COLUMNS = [
    "Item", "Country", "AsOfPeriod", "Period", "PeriodOffset",
    "Segmentation_Country", "Segmentation_CountryGroup",
    "Segmentation_Cluster", "Segmentation_Region", "Segmentation_Global",
    "Lifecycle", "Set_vs_FG",
    "Non Revenue Forecast", "CAPEX Foreacast", "Revenue Forecast",
]

ACTUAL_COLUMNS = [
    "Item", "Country", "Period",
    "Actuals___Revenue_Qty", "Actuals___NonRevenue_Qty", "Actuals___Capex_Qty",
]

FORECAST_FLOAT_COLS = ["Non Revenue Forecast", "CAPEX Foreacast", "Revenue Forecast"]
ACTUAL_INT_COLS = ["Actuals___Revenue_Qty", "Actuals___NonRevenue_Qty", "Actuals___Capex_Qty"]

LAG_NAMES = ["Resultant", "Lag0", "Lag1"]

DIM_COUNTRY_HIERARCHY = ["Segmentation_Global", "Segmentation_Region", "Segmentation_Cluster", "Segmentation_CountryGroup", "Segmentation_Country"]
