import numpy as np
import pandas as pd
from loguru import logger

from src.transform.base import BaseTransformer


class SIOPKPICalc(BaseTransformer):
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info("Calculating SIOP KPIs: Forecast Accuracy, Forecast Bias")

        lag_cols = [c for c in df.columns if any(lag in c for lag in ["Resultant_", "Lag0_", "Lag1_"])]
        actual_cols = [c for c in df.columns if "Actuals___" in c]

        if not lag_cols or not actual_cols:
            logger.warning(f"No lag columns ({len(lag_cols)}) or actual columns ({len(actual_cols)}) found")
            return df

        for lag_col in lag_cols:
            base_name = lag_col.split("_", 1)[1] if "_" in lag_col else lag_col
            actual_map = {
                "Revenue_Forecast": "Actuals___Revenue_Qty",
                "Non_Revenue_Forecast": "Actuals___NonRevenue_Qty",
                "CAPEX_Forecast": "Actuals___Capex_Qty",
            }

            actual_match = None
            for key, val in actual_map.items():
                if key in lag_col and val in df.columns:
                    actual_match = val
                    break

            if actual_match is None:
                continue

            actual = df[actual_match].replace(0, np.nan)
            lag_val = df[lag_col]

            acc_col = f"Accuracy_{lag_col}"
            bias_col = f"Bias_{lag_col}"

            df[acc_col] = np.where(actual.notna(), 1 - (lag_val - actual).abs() / actual, np.nan)
            df[acc_col] = df[acc_col].clip(0, 1)

            df[bias_col] = np.where(actual.notna(), (lag_val - actual) / actual, np.nan)

            logger.debug(f"Calculated {acc_col}, {bias_col}")

        # Fill KPI NaN with 0 (no actuals data = 0 accuracy)
        kpi_cols = [c for c in df.columns if "Accuracy_" in c or "Bias_" in c]
        df[kpi_cols] = df[kpi_cols].fillna(0.0)

        logger.info(f"KPI calculation complete: {len(df)} rows")
        return df
