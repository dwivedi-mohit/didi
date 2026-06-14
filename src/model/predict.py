import pandas as pd
import numpy as np
from loguru import logger
from pathlib import Path
from typing import Optional
import sqlite3


class ForecastPredictor:
    def __init__(self, model_dir: str = None):
        model_dir = model_dir or Path(__file__).resolve().parent.parent.parent / "models"
        self.model_dir = Path(model_dir)

    def predict_future(
        self,
        model,
        feature_df: pd.DataFrame,
        encoder_map: dict = None,
    ) -> pd.DataFrame:
        logger.info(f"Generating predictions for {len(feature_df)} rows")
        predictions = model.predict(feature_df)
        result = feature_df.copy()
        result["Predicted_Value"] = predictions
        result["Prediction_Date"] = pd.Timestamp.now().strftime("%Y-%m-%d")
        logger.info("Predictions generated")
        return result

    def write_predictions_to_db(self, df: pd.DataFrame, db_path: str, table_name: str = "FactPrediction"):
        df_out = df[["Item", "Country", "Period", "Predicted_Value", "Prediction_Date"]].copy()
        df_out["Model"] = "gradient_boosting"

        target_col = None
        for c in ["Actuals___Revenue_Qty", "Actuals___NonRevenue_Qty", "Actuals___Capex_Qty"]:
            if c in df.columns:
                target_col = c
                break
        if target_col:
            df_out["Actual_Value"] = df[target_col].fillna(0)
            df_out["Error"] = df_out["Actual_Value"] - df_out["Predicted_Value"]
            df_out["Accuracy_Pct"] = np.where(
                df_out["Actual_Value"] > 0,
                (1 - np.abs(df_out["Error"]) / df_out["Actual_Value"]) * 100,
                0,
            )

        conn = sqlite3.connect(db_path)
        df_out.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()
        logger.info(f"Written {len(df_out)} predictions to {db_path}::{table_name}")
