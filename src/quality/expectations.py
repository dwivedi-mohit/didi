from typing import Dict, List

import pandas as pd


class ExpectationsProfiler:
    def profile_forecast(self, df: pd.DataFrame) -> Dict:
        return {
            "table": "Forecast",
            "row_count": len(df),
            "columns": list(df.columns),
            "column_types": {c: str(dt) for c, dt in df.dtypes.items()},
            "null_rates": {c: float(df[c].isnull().mean()) for c in df.columns},
            "unique_counts": {c: int(df[c].nunique()) for c in df.columns},
            "period_range": self._get_period_range(df, "Period"),
            "aso_range": self._get_period_range(df, "AsOfPeriod"),
            "countries": sorted(df["Country"].unique().tolist()) if "Country" in df.columns else [],
        }

    def profile_actual(self, df: pd.DataFrame) -> Dict:
        return {
            "table": "Actual",
            "row_count": len(df),
            "columns": list(df.columns),
            "column_types": {c: str(dt) for c, dt in df.dtypes.items()},
            "null_rates": {c: float(df[c].isnull().mean()) for c in df.columns},
            "period_range": self._get_period_range(df, "Period"),
            "countries": sorted(df["Country"].unique().tolist()) if "Country" in df.columns else [],
        }

    def _get_period_range(self, df: pd.DataFrame, col: str) -> Dict:
        if col not in df.columns:
            return {"min": None, "max": None}
        periods = df[col].dropna().unique()
        sorted_p = sorted(periods)
        return {"min": sorted_p[0] if sorted_p else None, "max": sorted_p[-1] if sorted_p else None}
