import hashlib
from pathlib import Path
from typing import Optional

import pandas as pd


class DataHasher:
    @staticmethod
    def hash_dataframe(df: pd.DataFrame) -> str:
        data_bytes = pd.util.hash_pandas_object(df).values.tobytes()
        return hashlib.sha256(data_bytes).hexdigest()

    @staticmethod
    def hash_file(file_path: Path) -> str:
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    @staticmethod
    def hash_string(content: str) -> str:
        return hashlib.sha256(content.encode()).hexdigest()
