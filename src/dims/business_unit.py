import pandas as pd
from loguru import logger


class BusinessUnitDimensionBuilder:
    @staticmethod
    def build(df: pd.DataFrame, bu_col: str = "BusinessUnit",
              segment_col: str = "Segment", brand_col: str = "Brand") -> pd.DataFrame:
        available = [c for c in [bu_col, segment_col, brand_col] if c in df.columns]
        if not available:
            logger.warning("No business unit columns available")
            return pd.DataFrame(columns=["BusinessUnitID", bu_col])

        bu_df = df[available].drop_duplicates().reset_index(drop=True)
        bu_df["BusinessUnitID"] = range(1, len(bu_df) + 1)
        logger.info(f"DimBusinessUnit: {len(bu_df)} rows")
        return bu_df
