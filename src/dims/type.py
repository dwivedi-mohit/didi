import pandas as pd


class TypeDimensionBuilder:
    @staticmethod
    def build() -> pd.DataFrame:
        return pd.DataFrame({
            "TypeID": [1, 2],
            "Type": ["Excess", "Obsolete"],
            "Description": [
                "Excess inventory stock beyond planned levels",
                "Specific reserves placed on high-risk inventory",
            ],
        })
