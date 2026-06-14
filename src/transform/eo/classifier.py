import pandas as pd
from loguru import logger

from src.transform.base import BaseTransformer


class EOClassifier(BaseTransformer):
    def __init__(self, excess_col: str = "Excess_Qty", obsolete_col: str = "Obsolete_Qty") -> None:
        self.excess_col = excess_col
        self.obsolete_col = obsolete_col

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Separating Excess and Obsolete categories")
        records = []

        if self.excess_col in df.columns:
            excess = df[df[self.excess_col] > 0].copy()
            excess["Type"] = "Excess"
            excess["EandO_Qty"] = excess[self.excess_col]
            records.append(excess)

        if self.obsolete_col in df.columns:
            obsolete = df[df[self.obsolete_col] > 0].copy()
            obsolete["Type"] = "Obsolete"
            obsolete["EandO_Qty"] = obsolete[self.obsolete_col]
            records.append(obsolete)

        if not records:
            logger.warning("No Excess or Obsolete columns found")
            return df

        result = pd.concat(records, ignore_index=True)
        logger.info(f"Classified {len(result)} rows: Excess={len(result[result['Type']=='Excess'])} Obsolete={len(result[result['Type']=='Obsolete'])}")
        return result
