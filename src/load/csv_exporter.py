from pathlib import Path
from typing import Dict

import pandas as pd
from loguru import logger


class CSVExporter:
    def __init__(self, export_dir: str = "data/warehouse/exports") -> None:
        self.export_dir = Path(export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export(self, tables: Dict[str, pd.DataFrame]) -> Dict[str, Path]:
        paths = {}
        for name, df in tables.items():
            clean_name = name.replace(" ", "_").replace("/", "_")
            file_path = self.export_dir / f"{clean_name}.csv"
            df.to_csv(file_path, index=False)
            paths[name] = file_path
            logger.info(f"Exported {name} ({len(df)} rows) to {file_path}")
        return paths

    def export_single(self, name: str, df: pd.DataFrame) -> Path:
        file_path = self.export_dir / f"{name}.csv"
        df.to_csv(file_path, index=False)
        return file_path
