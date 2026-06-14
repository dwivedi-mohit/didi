from pathlib import Path
from typing import List, Optional

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseModel):
    path: str = "data/warehouse/siop_warehouse.db"
    echo: bool = False
    pool_size: int = 5


class ExtractSettings(BaseModel):
    xlsb_path: str = ""
    sheet_forecast: str = "Forecast"
    sheet_actual: str = "Actual"
    chunk_size: int = 50000


class TransformEOSettings(BaseModel):
    enabled: bool = True
    consolidate: bool = True
    split_type: bool = True
    metrics: List[str] = Field(default_factory=lambda: ["Excess_Qty", "EandO_USD"])


class TransformSIOPLag(BaseModel):
    name: str
    offset: int = 0


class TransformSIOSettings(BaseModel):
    enabled: bool = True
    lags: List[str] = Field(default_factory=lambda: ["Resultant", "Lag0", "Lag1"])
    kpis: List[str] = Field(default_factory=lambda: ["Forecast_Accuracy", "Forecast_Bias"])


class QualitySettings(BaseModel):
    fail_fast: bool = False
    max_null_rate: float = 0.01
    max_duplicate_rate: float = 0.0
    row_count_warn_threshold: float = 0.9


class MonitoringSettings(BaseModel):
    log_level: str = "INFO"
    log_rotation: str = "10 MB"
    log_retention: int = 3
    slack_webhook: Optional[str] = None


class LoadSettings(BaseModel):
    export_csv: bool = True
    export_parquet: bool = False
    if_exists: str = "replace"


class AppSettings(BaseSettings):
    environment: str = "dev"

    database: DatabaseSettings = DatabaseSettings()
    extract: ExtractSettings = ExtractSettings()
    transform_eo: TransformEOSettings = TransformEOSettings()
    transform_siop: TransformSIOSettings = TransformSIOSettings()
    quality: QualitySettings = QualitySettings()
    monitoring: MonitoringSettings = MonitoringSettings()
    load: LoadSettings = LoadSettings()

    class Config:
        env_prefix = "SIOP_"
        env_nested_delimiter = "__"
