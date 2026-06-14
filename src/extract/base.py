from abc import ABC, abstractmethod
from typing import Optional

import pandas as pd


class BaseExtractor(ABC):
    @abstractmethod
    def extract(self) -> pd.DataFrame:
        ...

    @abstractmethod
    def validate(self, df: pd.DataFrame) -> bool:
        ...
