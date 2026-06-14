import pandas as pd

from src.dims.builder import DimensionBuilder


class PeriodDimensionBuilder:
    @staticmethod
    def build_calendar(df: pd.DataFrame) -> pd.DataFrame:
        builder = DimensionBuilder()
        return builder.build_period(df)
