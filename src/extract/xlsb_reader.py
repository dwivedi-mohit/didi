from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple

import pandas as pd
from loguru import logger

from src.config.constants import ACTUAL_COLUMNS, FORECAST_COLUMNS
from src.extract.base import BaseExtractor


class XLSBReader(BaseExtractor):
    def __init__(self, file_path: str, chunk_size: int = 50000) -> None:
        self.file_path = Path(file_path)
        self.chunk_size = chunk_size

        if not self.file_path.exists():
            raise FileNotFoundError(f"XLSB file not found: {file_path}")

    def extract_forecast(self) -> pd.DataFrame:
        logger.info(f"Extracting Forecast sheet from {self.file_path.name}")
        df = self._read_sheet("Forecast", FORECAST_COLUMNS)
        logger.info(f"Extracted {len(df)} forecast rows")
        return df

    def extract_actual(self) -> pd.DataFrame:
        logger.info(f"Extracting Actual sheet from {self.file_path.name}")
        df = self._read_sheet("Actual", ACTUAL_COLUMNS)
        logger.info(f"Extracted {len(df)} actual rows")
        return df

    def extract_all(self) -> Dict[str, pd.DataFrame]:
        return {
            "forecast": self.extract_forecast(),
            "actual": self.extract_actual(),
        }

    def extract_forecast_chunked(self) -> Iterator[pd.DataFrame]:
        yield from self._read_sheet_chunked("Forecast", FORECAST_COLUMNS)

    def extract(self) -> pd.DataFrame:
        return self.extract_forecast()

    def validate(self, df: pd.DataFrame) -> bool:
        if df.empty:
            logger.warning("Empty DataFrame extracted")
            return False
        return True

    def _read_sheet(self, sheet_name: str, columns: list) -> pd.DataFrame:
        try:
            import pyxlsb

            with pyxlsb.open_workbook(str(self.file_path)) as wb:
                with wb.get_sheet(sheet_name) as sheet:
                    rows = list(sheet.rows())
                    if not rows:
                        return pd.DataFrame(columns=columns)

                    header = [str(c.v) if c.v else "" for c in rows[0]]
                    data = []
                    for row in rows[1:]:
                        data.append([c.v for c in row])

                    df = pd.DataFrame(data, columns=header[: len(data[0])] if data else columns)

                    for col in columns:
                        if col not in df.columns:
                            df[col] = None

                    df = df[columns]
                    return df

        except ImportError:
            logger.warning("pyxlsb not available, falling back to Excel COM")
            return self._read_sheet_com(sheet_name, columns)

    def _read_sheet_chunked(self, sheet_name: str, columns: list) -> Iterator[pd.DataFrame]:
        try:
            import pyxlsb

            with pyxlsb.open_workbook(str(self.file_path)) as wb:
                with wb.get_sheet(sheet_name) as sheet:
                    rows_iter = iter(sheet.rows())
                    header_row = next(rows_iter, None)
                    if header_row is None:
                        return

                    header = [str(c.v) if c.v else "" for c in header_row]
                    chunk = []

                    for row in rows_iter:
                        chunk.append([c.v for c in row])
                        if len(chunk) >= self.chunk_size:
                            df = pd.DataFrame(chunk, columns=header[: len(chunk[0])])
                            for col in columns:
                                if col not in df.columns:
                                    df[col] = None
                            yield df[columns]
                            chunk = []

                    if chunk:
                        df = pd.DataFrame(chunk, columns=header[: len(chunk[0])])
                        for col in columns:
                            if col not in df.columns:
                                df[col] = None
                        yield df[columns]

        except ImportError:
            logger.warning("Chunked reading requires pyxlsb, falling back to full read")
            yield self._read_sheet(sheet_name, columns)

    def _read_sheet_com(self, sheet_name: str, columns: list) -> pd.DataFrame:
        import sys

        try:
            import win32com.client

            excel = win32com.client.Dispatch("Excel.Application")
            excel.Visible = False
            wb = excel.Workbooks.Open(str(self.file_path))
            ws = wb.Worksheets(sheet_name)
            data = ws.UsedRange.Value2
            wb.Close(False)
            excel.Quit()

            if data and len(data) > 0:
                rows_data = list(data)
                df = pd.DataFrame(rows_data[1:], columns=rows_data[0])
                for col in columns:
                    if col not in df.columns:
                        df[col] = None
                return df[columns]

            return pd.DataFrame(columns=columns)

        except ImportError:
            raise ImportError(
                "No XLSB reader available. Install pyxlsb (`pip install pyxlsb`) "
                "or pywin32 (`pip install pywin32`) on Windows."
            )
