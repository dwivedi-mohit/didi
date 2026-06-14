from typing import Dict, Optional

import pandas as pd
from loguru import logger
from sqlalchemy import create_engine

from src.load.schema_manager import SchemaManager


class SQLiteWriter:
    def __init__(self, db_path: str, if_exists: str = "replace") -> None:
        self.db_path = db_path
        self.if_exists = if_exists
        self.engine = create_engine(f"sqlite:///{db_path}", echo=False)
        self.schema_manager = SchemaManager(db_path)

    def write_fact(self, table_name: str, df: pd.DataFrame) -> int:
        if df.empty:
            logger.warning(f"Cannot write empty table {table_name}")
            return 0

        df.to_sql(table_name, self.engine, if_exists=self.if_exists, index=False, chunksize=10000)
        count = len(df)
        logger.info(f"Wrote {count} rows to {table_name}")
        return count

    def write_dimension(self, table_name: str, df: pd.DataFrame) -> int:
        return self.write_fact(table_name, df)

    def write_all(self, facts: Dict[str, pd.DataFrame],
                  dimensions: Dict[str, pd.DataFrame]) -> Dict[str, int]:
        results = {}
        for name, df in dimensions.items():
            results[name] = self.write_dimension(name, df)
        for name, df in facts.items():
            results[f"Fact{name}"] = self.write_fact(f"Fact{name}", df)
        return results

    def execute_sql(self, sql: str) -> None:
        with self.engine.begin() as conn:
            conn.execute(sql)
        logger.debug("SQL executed successfully")
