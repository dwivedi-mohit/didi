from typing import List, Optional

import pandas as pd
from loguru import logger

from src.transform.base import BaseTransformer


class EOAggregator(BaseTransformer):
    def __init__(self, group_by: Optional[List[str]] = None) -> None:
        self.group_by = group_by or [
            "Period", "Region", "Country", "BusinessUnit", "Brand", "Type"
        ]

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Aggregating E&O metrics")
        available = [c for c in self.group_by if c in df.columns]
        metrics = [c for c in ["EandO_Qty", "EandO_USD", "Excess_Qty"] if c in df.columns]

        if not metrics:
            logger.warning("No E&O metric columns available for aggregation")
            return df

        result = df.groupby(available, observed=True, dropna=False)[metrics].sum().reset_index()
        result = self._add_calculated_metrics(result)
        logger.info(f"Aggregated to {len(result)} rows")
        return result

    def _add_calculated_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        if "EandO_Qty" in df.columns and "Total_Inventory" in df.columns:
            df["EandO_Percentage"] = (df["EandO_Qty"] / df["Total_Inventory"].replace(0, float("nan"))) * 100
        return df
