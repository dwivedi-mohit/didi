from typing import Dict, List, Tuple

import pandas as pd
from loguru import logger

from src.config.constants import FORECAST_FLOAT_COLS
from src.transform.base import BaseTransformer
from src.utils.dates import PeriodParser


class SIOPLagPivot(BaseTransformer):
    def __init__(self, lag_names: List[str] = None) -> None:
        self.lag_names = lag_names or ["Resultant", "Lag0", "Lag1"]

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Pivoting forecast snapshots into Resultant/Lag0/Lag1 columns")
        sorted_aso = self._get_sorted_as_of_periods(df)
        if len(sorted_aso) < 3:
            logger.warning(f"Need at least 3 AsOfPeriods, found {len(sorted_aso)}")
            return df

        latest = sorted_aso[-1]
        prev = sorted_aso[-2]
        older = sorted_aso[-3]

        logger.info(f"Latest={latest}, Lag0={prev}, Lag1={older}")

        pivot_map = {
            self.lag_names[0]: latest,
            self.lag_names[1]: prev,
            self.lag_names[2]: older,
        }

        result = None
        for lag_name, aso_value in pivot_map.items():
            lag_df = df[df["AsOfPeriod"] == aso_value].copy()
            id_cols = ["Item", "Country", "Period"]

            for fc in FORECAST_FLOAT_COLS:
                col_map = {
                    "Non Revenue Forecast": "Non_Revenue_Forecast",
                    "CAPEX Foreacast": "CAPEX_Forecast",
                    "Revenue Forecast": "Revenue_Forecast",
                }
                short_name = col_map.get(fc, fc)
                lag_df = lag_df.rename(columns={fc: f"{lag_name}_{short_name}"})

            keep_cols = id_cols + [c for c in lag_df.columns if c not in id_cols and (c not in df.columns or lag_name in c)]
            lag_df = lag_df[keep_cols]

            if result is None:
                result = lag_df
            else:
                merge_on = [c for c in id_cols if c in result.columns and c in lag_df.columns]
                result = result.merge(lag_df, on=merge_on, how="outer")

        if result is not None:
            result = result.fillna(0)
            logger.info(f"Pivoted forecast: {len(result)} rows, {len(result.columns)} columns")

        return result if result is not None else df

    def _get_sorted_as_of_periods(self, df: pd.DataFrame) -> List[str]:
        periods = df["AsOfPeriod"].unique()
        return sorted(periods, key=lambda p: PeriodParser.sort_key(p))
