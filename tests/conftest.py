from pathlib import Path

import pandas as pd
import pytest


@pytest.fixture
def sample_forecast_df() -> pd.DataFrame:
    return pd.DataFrame({
        "Item": ["A001", "A002", "A003", "A001", "A002"],
        "Country": ["US", "US", "UK", "US", "US"],
        "AsOfPeriod": ["2023 P10", "2023 P10", "2023 P10", "2023 P11", "2023 P12"],
        "Period": ["2024 P01", "2024 P01", "2024 P01", "2024 P01", "2024 P02"],
        "PeriodOffset": [3, 3, 3, 2, 4],
        "Segmentation_Country": ["US", "US", "UK", "US", "US"],
        "Segmentation_CountryGroup": ["NAM", "NAM", "EUR", "NAM", "NAM"],
        "Segmentation_Cluster": ["NA", "NA", "EU", "NA", "NA"],
        "Segmentation_Region": ["AMER", "AMER", "EMEA", "AMER", "AMER"],
        "Segmentation_Global": ["AMER", "AMER", "EMEA", "AMER", "AMER"],
        "Lifecycle": ["Mature", "Mature", "New", "Mature", "Mature"],
        "Set_vs_FG": ["FG", "FG", "FG", "FG", "FG"],
        "Non Revenue Forecast": [0.0, 5.0, 0.0, 0.0, 0.0],
        "CAPEX Foreacast": [0.0, 0.0, 10.0, 0.0, 0.0],
        "Revenue Forecast": [100.0, 200.0, 150.0, 110.0, 210.0],
    })


@pytest.fixture
def sample_actual_df() -> pd.DataFrame:
    return pd.DataFrame({
        "Item": ["A001", "A002", "A003"],
        "Country": ["US", "US", "UK"],
        "Period": ["2024 P01", "2024 P01", "2024 P01"],
        "Actuals___Revenue_Qty": [95, 210, 140],
        "Actuals___NonRevenue_Qty": [0, 3, 0],
        "Actuals___Capex_Qty": [0, 0, 8],
    })


@pytest.fixture
def sample_eo_sheets() -> dict:
    return {
        "US": pd.DataFrame({
            "Item": ["P001", "P002"],
            "Excess_Qty": [100, 50],
            "Obsolete_Qty": [10, 5],
            "EandO_USD": [5000, 2500],
            "Period": ["2024 P01", "2024 P01"],
        }),
        "UK": pd.DataFrame({
            "Item": ["P003"],
            "Excess_Qty": [200],
            "Obsolete_Qty": [20],
            "EandO_USD": [10000],
            "Period": ["2024 P01"],
        }),
    }


@pytest.fixture
def temp_db_path(tmp_path: Path) -> str:
    return str(tmp_path / "test_siop.db")


@pytest.fixture
def config_dict() -> dict:
    return {
        "environment": "test",
        "database": {"path": ":memory:", "echo": False},
        "extract": {"xlsb_path": "dummy.xlsb", "sheet_forecast": "Forecast", "sheet_actual": "Actual"},
        "quality": {"fail_fast": True, "max_null_rate": 0.01},
        "monitoring": {"log_level": "ERROR"},
        "load": {"export_csv": False},
    }
