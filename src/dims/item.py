import pandas as pd

from src.dims.builder import DimensionBuilder


class ItemDimensionBuilder:
    @staticmethod
    def build(df: pd.DataFrame) -> pd.DataFrame:
        builder = DimensionBuilder()
        return builder.build_item(df)
