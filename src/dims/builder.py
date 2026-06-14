from typing import Dict, Optional

import pandas as pd
from loguru import logger

from src.config.constants import DIM_COUNTRY_HIERARCHY
from src.utils.dates import PeriodParser


class DimensionBuilder:
    def __init__(self) -> None:
        self.dimensions: Dict[str, pd.DataFrame] = {}

    def build_all(self, forecast_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        logger.info("Building all dimension tables")
        self.dimensions["DimCountry"] = self.build_country(forecast_df)
        self.dimensions["DimPeriod"] = self.build_period(forecast_df)
        self.dimensions["DimItem"] = self.build_item(forecast_df)
        self.dimensions["DimAsOfPeriod"] = self.build_as_of_period(forecast_df)
        logger.info(f"Built {len(self.dimensions)} dimension tables")
        return self.dimensions

    def build_country(self, df: pd.DataFrame) -> pd.DataFrame:
        hierarchy = [c for c in DIM_COUNTRY_HIERARCHY if c in df.columns]
        if not hierarchy:
            hierarchy = ["Country"]

        country_df = df[hierarchy].drop_duplicates().reset_index(drop=True)
        country_df.columns = [c.replace("Segmentation_", "") for c in country_df.columns]
        country_df["CountryID"] = range(1, len(country_df) + 1)
        logger.info(f"DimCountry: {len(country_df)} rows")
        return country_df

    def build_period(self, df: pd.DataFrame) -> pd.DataFrame:
        periods = sorted(df["Period"].unique(), key=lambda p: PeriodParser.sort_key(p))
        period_df = pd.DataFrame({"Period": periods})
        period_df[["Year", "Month"]] = period_df["Period"].apply(
            lambda p: pd.Series(PeriodParser.parse(p) or (0, 0))
        )
        period_df["Quarter"] = period_df["Month"].apply(lambda m: f"Q{(m - 1) // 3 + 1}")
        period_df["PeriodID"] = range(1, len(period_df) + 1)
        period_df["PeriodSort"] = period_df["Year"] * 12 + period_df["Month"]
        logger.info(f"DimPeriod: {len(period_df)} rows")
        return period_df

    def build_item(self, df: pd.DataFrame) -> pd.DataFrame:
        items = df["Item"].unique()
        item_df = pd.DataFrame({"Item": items})
        item_df["ItemID"] = range(1, len(item_df) + 1)
        logger.info(f"DimItem: {len(item_df)} rows")
        return item_df

    def build_as_of_period(self, df: pd.DataFrame) -> pd.DataFrame:
        periods = sorted(df["AsOfPeriod"].unique(), key=lambda p: PeriodParser.sort_key(p))
        aso_df = pd.DataFrame({"AsOfPeriod": periods})
        aso_df[["Year", "Month"]] = aso_df["AsOfPeriod"].apply(
            lambda p: pd.Series(PeriodParser.parse(p) or (0, 0))
        )
        aso_df["SnapshotLabel"] = [f"Snapshot {i+1}" for i in range(len(aso_df))]
        aso_df["AsOfPeriodID"] = range(1, len(aso_df) + 1)
        logger.info(f"DimAsOfPeriod: {len(aso_df)} rows")
        return aso_df
