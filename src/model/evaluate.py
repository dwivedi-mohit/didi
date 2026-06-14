import numpy as np
import pandas as pd
from loguru import logger
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from typing import Dict, Any, Tuple


class ModelEvaluator:
    @staticmethod
    def evaluate(y_true: np.ndarray, y_pred: np.ndarray, model_name: str = "") -> Dict[str, float]:
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mape = np.mean(np.abs((y_true - y_pred) / np.maximum(y_true, 1e-10))) * 100
        r2 = r2_score(y_true, y_pred)
        accuracy = np.mean(1 - np.abs(y_true - y_pred) / np.maximum(y_true, 1e-10))

        metrics = {
            "model": model_name,
            "mae": round(mae, 2),
            "rmse": round(rmse, 2),
            "mape_pct": round(mape, 2),
            "r2": round(r2, 4),
            "forecast_accuracy_pct": round(max(0, accuracy) * 100, 2),
        }

        logger.info(f"Evaluation [{model_name}]: MAE={mae:.2f}, RMSE={rmse:.2f}, "
                     f"MAPE={mape:.1f}%, R²={r2:.4f}, Acc={accuracy*100:.1f}%")
        return metrics

    @staticmethod
    def compare_models(results: Dict[str, Dict]) -> pd.DataFrame:
        rows = []
        for name, res in results.items():
            metrics = ModelEvaluator.evaluate(
                res.get("y_test", np.array([])),
                res.get("y_pred", np.array([])),
                name,
            )
            rows.append(metrics)
        df = pd.DataFrame(rows)
        df = df.sort_values("forecast_accuracy_pct", ascending=False).reset_index(drop=True)
        return df

    @staticmethod
    def analyze_residuals(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
        residuals = y_true - y_pred
        return {
            "mean_residual": float(np.mean(residuals)),
            "std_residual": float(np.std(residuals)),
            "min_residual": float(np.min(residuals)),
            "max_residual": float(np.max(residuals)),
            "pct_underpredict": float(np.mean(residuals > 0) * 100),
            "pct_overpredict": float(np.mean(residuals < 0) * 100),
        }
