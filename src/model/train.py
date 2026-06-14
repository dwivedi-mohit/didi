import pandas as pd
import numpy as np
from loguru import logger
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
from pathlib import Path
from typing import Tuple, Dict, Any


class ModelTrainer:
    MODELS = {
        "linear": LinearRegression(),
        "ridge": Ridge(alpha=1.0),
        "random_forest": RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        "gradient_boosting": GradientBoostingRegressor(
            n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42
        ),
    }

    def __init__(self, model_dir: str = None):
        self.model_dir = Path(model_dir) if model_dir else Path(__file__).resolve().parent.parent.parent / "models"
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.encoders: Dict[str, LabelEncoder] = {}

    def encode_categorical(self, df: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        df = df.copy()
        cat_cols = df.select_dtypes(include=["category", "object"]).columns
        for col in cat_cols:
            if col in ["Item", "Country", "Period"]:
                if fit:
                    self.encoders[col] = LabelEncoder()
                    df[col] = self.encoders[col].fit_transform(df[col].astype(str))
                else:
                    df[col] = self.encoders[col].transform(df[col].astype(str))
            else:
                df[col] = df[col].astype("category").cat.codes
        return df

    def prepare_data(
        self, df: pd.DataFrame, target_col: str, test_size: float = 0.2
    ) -> Tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
        df = df[df[target_col] > 0].copy()
        df = self.encode_categorical(df, fit=True)

        exclude = [c for c in df.columns if c.startswith("Resultant_")
                   or c.startswith("Lag0_") or c.startswith("Lag1_")
                   or c in ["ForecastID", "AsOfPeriod", target_col]]

        feature_cols = [c for c in df.columns if c not in exclude]
        X = df[feature_cols].fillna(0)
        y = df[target_col].fillna(0)

        if "period_offset" in X.columns:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42, stratify=None
            )
        else:
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size, random_state=42
            )

        logger.info(f"Data prepared: {len(X_train)} train, {len(X_test)} test")
        return X_train, y_train, X_test, y_test

    def train(
        self, X_train: pd.DataFrame, y_train: pd.Series, model_name: str = "gradient_boosting"
    ):
        if model_name not in self.MODELS:
            raise ValueError(f"Unknown model: {model_name}. Choose from {list(self.MODELS.keys())}")

        model = self.MODELS[model_name]
        logger.info(f"Training {model_name}...")
        model.fit(X_train, y_train)
        logger.info(f"Training complete")
        return model

    def train_all(
        self, X_train: pd.DataFrame, y_train: pd.Series
    ) -> Dict[str, Any]:
        results = {}
        for name, model in self.MODELS.items():
            logger.info(f"Training {name}...")
            model.fit(X_train, y_train)
            y_pred = model.predict(X_train)
            mae = mean_absolute_error(y_train, y_pred)
            rmse = np.sqrt(mean_squared_error(y_train, y_pred))
            results[name] = {"model": model, "train_mae": mae, "train_rmse": rmse}
            logger.info(f"  {name}: MAE={mae:.2f}, RMSE={rmse:.2f}")
        return results

    def save_model(self, model, name: str):
        path = self.model_dir / f"{name}.joblib"
        joblib.dump(model, str(path))
        logger.info(f"Model saved to {path}")
        return path

    def load_model(self, name: str):
        path = self.model_dir / f"{name}.joblib"
        if not path.exists():
            raise FileNotFoundError(f"No saved model found: {path}")
        return joblib.load(str(path))
