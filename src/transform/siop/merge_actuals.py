import pandas as pd
from loguru import logger

from src.transform.base import BaseTransformer


class SIOPMergeActuals(BaseTransformer):
    def __init__(self, merge_keys: list = None) -> None:
        self.merge_keys = merge_keys or ["Period", "Item", "Country"]

    def transform(self, forecast_df: pd.DataFrame, actuals_df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Merging transformed forecast with actuals")
        available_keys = [k for k in self.merge_keys if k in forecast_df.columns and k in actuals_df.columns]

        if len(available_keys) < len(self.merge_keys):
            logger.warning(f"Merge keys missing: required={self.merge_keys}, available={available_keys}")

        for col in ["Period", "Item", "Country"]:
            forecast_df[col] = forecast_df[col].astype(str).str.strip()
            actuals_df[col] = actuals_df[col].astype(str).str.strip()

        result = forecast_df.merge(actuals_df, on=available_keys, how="left", suffixes=("", "_actual"))
        result = result.fillna(0)

        logger.info(f"Merged into {len(result)} rows ({len(actuals_df)} actuals matched)")
        return result
