from typing import List, Optional

import pandas as pd
from loguru import logger

from src.transform.base import BaseTransformer


class EOConsolidator(BaseTransformer):
    def __init__(self, entity_codes: Optional[List[str]] = None) -> None:
        self.entity_codes = entity_codes

    def transform(self, sheets: dict) -> pd.DataFrame:
        logger.info("Consolidating entity sheets into single fact table")
        frames = []
        for sheet_name, df in sheets.items():
            code = self._extract_entity_code(sheet_name)
            if code and (self.entity_codes is None or code in self.entity_codes):
                df["EntityCode"] = code
                frames.append(df)
                logger.debug(f"Appended sheet {sheet_name} (entity {code})")

        if not frames:
            logger.warning("No entity sheets to consolidate")
            return pd.DataFrame()

        result = pd.concat(frames, ignore_index=True)
        logger.info(f"Consolidated {len(result)} rows from {len(frames)} entities")
        return result

    def _extract_entity_code(self, sheet_name: str) -> Optional[str]:
        return sheet_name.strip() if sheet_name else None
