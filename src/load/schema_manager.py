from pathlib import Path
from typing import List

from loguru import logger
from sqlalchemy import create_engine, text


class SchemaManager:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.engine = create_engine(f"sqlite:///{db_path}", echo=False)

    def create_schema(self, sql_path: Optional[Path] = None) -> None:
        if sql_path and sql_path.exists():
            with open(sql_path) as f:
                ddl = f.read()
            with self.engine.begin() as conn:
                for statement in ddl.split(";"):
                    stmt = statement.strip()
                    if stmt:
                        conn.execute(text(stmt))
            logger.info(f"Schema created from {sql_path}")
        else:
            self._create_default_schema()

    def _create_default_schema(self) -> None:
        ddl = """
        CREATE TABLE IF NOT EXISTS DimCountry (
            CountryID INTEGER PRIMARY KEY,
            Country TEXT,
            CountryGroup TEXT,
            Cluster TEXT,
            Region TEXT,
            Global TEXT
        );
        CREATE TABLE IF NOT EXISTS DimPeriod (
            PeriodID INTEGER PRIMARY KEY,
            Period TEXT,
            Year INTEGER,
            Month INTEGER,
            Quarter TEXT,
            PeriodSort INTEGER
        );
        CREATE TABLE IF NOT EXISTS DimItem (
            ItemID INTEGER PRIMARY KEY,
            Item TEXT
        );
        CREATE TABLE IF NOT EXISTS DimAsOfPeriod (
            AsOfPeriodID INTEGER PRIMARY KEY,
            AsOfPeriod TEXT,
            Year INTEGER,
            Month INTEGER,
            SnapshotLabel TEXT
        );
        CREATE TABLE IF NOT EXISTS FactForecast (
            Item TEXT,
            Country TEXT,
            Period TEXT,
            AsOfPeriod TEXT,
            PeriodOffset INTEGER,
            Non_Revenue_Forecast REAL,
            CAPEX_Forecast REAL,
            Revenue_Forecast REAL
        );
        CREATE TABLE IF NOT EXISTS FactActuals (
            Item TEXT,
            Country TEXT,
            Period TEXT,
            Actuals_Revenue_Qty INTEGER,
            Actuals_NonRevenue_Qty INTEGER,
            Actuals_Capex_Qty INTEGER
        );
        """
        with self.engine.begin() as conn:
            for statement in ddl.split(";"):
                stmt = statement.strip()
                if stmt:
                    conn.execute(text(stmt))
        logger.info("Default schema created")

    def create_indexes(self) -> None:
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_fact_period ON FactForecast(Period);",
            "CREATE INDEX IF NOT EXISTS idx_fact_item ON FactForecast(Item);",
            "CREATE INDEX IF NOT EXISTS idx_fact_country ON FactForecast(Country);",
            "CREATE INDEX IF NOT EXISTS idx_actuals_lookup ON FactActuals(Period, Item, Country);",
            "CREATE INDEX IF NOT EXISTS idx_dim_period_sort ON DimPeriod(PeriodSort);",
        ]
        with self.engine.begin() as conn:
            for idx in indexes:
                conn.execute(text(idx))
        logger.info("Database indexes created")

    def table_exists(self, table_name: str) -> bool:
        with self.engine.connect() as conn:
            result = conn.execute(
                text("SELECT name FROM sqlite_master WHERE type='table' AND name=:name"),
                {"name": table_name},
            )
            return result.fetchone() is not None

    def get_table_count(self, table_name: str) -> int:
        with self.engine.connect() as conn:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
            return result.scalar() or 0
