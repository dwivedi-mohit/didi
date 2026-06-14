import pandas as pd

from src.dims.builder import DimensionBuilder


class CountryDimensionBuilder:
    @staticmethod
    def build_with_hierarchies(df: pd.DataFrame) -> pd.DataFrame:
        builder = DimensionBuilder()
        return builder.build_country(df)
