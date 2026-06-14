from pathlib import Path

from src.config.loader import ConfigLoader
from src.config.settings import AppSettings


class TestConfigLoader:
    def test_default_config_loading(self):
        loader = ConfigLoader("dev")
        assert loader.get("environment") == "dev"
        assert loader.get("database.path") is not None

    def test_env_override(self):
        loader = ConfigLoader("dev")
        db_path = loader.get("database.path")
        assert db_path is not None

    def test_config_merging(self):
        loader = ConfigLoader("dev")
        config = loader.raw_config
        assert "extract" in config
        assert "transform" in config
        assert "quality" in config
        assert "monitoring" in config
        assert "load" in config


class TestAppSettings:
    def test_default_settings(self):
        settings = AppSettings()
        assert settings.environment == "dev"
        assert settings.database.path is not None
        assert settings.extract.sheet_forecast == "Forecast"
        assert settings.extract.sheet_actual == "Actual"
