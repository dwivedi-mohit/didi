import pandas as pd
import pytest

from src.load.csv_exporter import CSVExporter
from src.load.schema_manager import SchemaManager
from src.load.sqlite_writer import SQLiteWriter


class TestSchemaManager:
    def test_create_schema_default(self, temp_db_path):
        mgr = SchemaManager(temp_db_path)
        mgr.create_schema()
        assert mgr.table_exists("DimCountry")
        assert mgr.table_exists("DimPeriod")
        assert mgr.table_exists("DimItem")
        assert mgr.table_exists("FactForecast")
        assert mgr.table_exists("FactActuals")

    def test_create_indexes(self, temp_db_path):
        mgr = SchemaManager(temp_db_path)
        mgr.create_schema()
        mgr.create_indexes()

    def test_table_count_zero(self, temp_db_path):
        mgr = SchemaManager(temp_db_path)
        mgr.create_schema()
        assert mgr.get_table_count("DimCountry") == 0


class TestSQLiteWriter:
    def test_write_fact(self, temp_db_path, sample_forecast_df):
        writer = SQLiteWriter(temp_db_path)
        count = writer.write_fact("Forecast", sample_forecast_df)
        assert count == len(sample_forecast_df)

    def test_write_dimension(self, temp_db_path):
        writer = SQLiteWriter(temp_db_path)
        df = pd.DataFrame({"ID": [1, 2], "Name": ["A", "B"]})
        count = writer.write_dimension("DimTest", df)
        assert count == 2

    def test_write_empty(self, temp_db_path):
        writer = SQLiteWriter(temp_db_path)
        df = pd.DataFrame()
        count = writer.write_fact("Empty", df)
        assert count == 0

    def test_write_all(self, temp_db_path, sample_forecast_df, sample_actual_df):
        writer = SQLiteWriter(temp_db_path)
        dims = {"DimCountry": pd.DataFrame({"CountryID": [1], "Country": ["US"]})}
        facts = {"Forecast": sample_forecast_df, "Actuals": sample_actual_df}
        results = writer.write_all(facts, dims)
        assert "DimCountry" in results
        assert "FactForecast" in results
        assert "FactActuals" in results


class TestCSVExporter:
    def test_export(self, tmp_path, sample_forecast_df):
        export_dir = str(tmp_path / "exports")
        exporter = CSVExporter(export_dir)
        paths = exporter.export({"Forecast": sample_forecast_df})
        assert "Forecast" in paths
        assert paths["Forecast"].exists()

    def test_export_empty_dataframe(self, tmp_path):
        export_dir = str(tmp_path / "exports")
        exporter = CSVExporter(export_dir)
        df = pd.DataFrame()
        path = exporter.export_single("Empty", df)
        assert path.exists()
