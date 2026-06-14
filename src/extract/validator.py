from typing import Dict, List, Optional

import pandas as pd
from loguru import logger


class RawDataValidator:
    def __init__(self, schema_config: Optional[dict] = None) -> None:
        self.schema_config = schema_config or {}

    def validate_forecast(self, df: pd.DataFrame) -> List[str]:
        errors = []
        required = ["Item", "Country", "AsOfPeriod", "Period", "PeriodOffset"]
        errors.extend(self._check_required_columns(df, required))
        errors.extend(self._check_not_null(df, required))
        errors.extend(self._check_unique(df, ["Item", "Country", "AsOfPeriod", "Period"]))
        errors.extend(self._check_numeric_range(df, "PeriodOffset", 1, 12))
        errors.extend(self._check_numeric_non_negative(df, ["Non Revenue Forecast", "CAPEX Foreacast", "Revenue Forecast"]))
        return errors

    def validate_actual(self, df: pd.DataFrame) -> List[str]:
        errors = []
        required = ["Item", "Country", "Period"]
        errors.extend(self._check_required_columns(df, required))
        errors.extend(self._check_not_null(df, required))
        errors.extend(self._check_unique(df, ["Item", "Country", "Period"]))
        errors.extend(self._check_numeric_non_negative(df, ["Actuals___Revenue_Qty", "Actuals___NonRevenue_Qty", "Actuals___Capex_Qty"]))
        return errors

    def _check_required_columns(self, df: pd.DataFrame, columns: List[str]) -> List[str]:
        missing = [c for c in columns if c not in df.columns]
        return [f"Missing required column: {c}" for c in missing]

    def _check_not_null(self, df: pd.DataFrame, columns: List[str]) -> List[str]:
        errors = []
        for col in columns:
            if col in df.columns:
                null_count = df[col].isnull().sum()
                if null_count > 0:
                    errors.append(f"Column {col} has {null_count} null values")
        return errors

    def _check_unique(self, df: pd.DataFrame, columns: List[str]) -> List[str]:
        existing = [c for c in columns if c in df.columns]
        if len(existing) < len(columns):
            return [f"Cannot check uniqueness: missing columns {set(columns) - set(existing)}"]
        dupes = df.duplicated(subset=existing).sum()
        return [f"Found {dupes} duplicate rows on {existing}"] if dupes > 0 else []

    def _check_numeric_range(self, df: pd.DataFrame, col: str, lo: int, hi: int) -> List[str]:
        if col not in df.columns:
            return [f"Column {col} not found for range check"]
        out_of_range = df[~df[col].between(lo, hi)][col].count()
        return [f"{col}: {out_of_range} values outside [{lo}, {hi}]"] if out_of_range > 0 else []

    def _check_numeric_non_negative(self, df: pd.DataFrame, columns: List[str]) -> List[str]:
        errors = []
        for col in columns:
            if col in df.columns:
                neg = (df[col] < 0).sum()
                if neg > 0:
                    errors.append(f"{col}: {neg} negative values")
        return errors
