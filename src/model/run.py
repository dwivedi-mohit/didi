"""Run the full predictive model pipeline: feature engineering → training → evaluation → predictions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import pandas as pd
import numpy as np
import sqlite3
from loguru import logger

from src.model.features import ForecastFeatureEngineer
from src.model.evaluate import ModelEvaluator


def main(db_path: str = "data/warehouse/siop_warehouse.db"):
    db_path = Path(__file__).resolve().parent.parent.parent / db_path

    if not db_path.exists():
        logger.error(f"Database not found: {db_path}")
        logger.error("Run the ETL pipeline first: python -m pipeline.run --all")
        return

    logger.info("=" * 52)
    logger.info("  SIOP Predictive Model Pipeline")
    logger.info("=" * 52)

    conn = sqlite3.connect(str(db_path))

    logger.info("Loading data...")
    forecast = pd.read_sql("SELECT * FROM FactForecast", conn)
    actuals = pd.read_sql("SELECT * FROM FactActuals", conn)
    conn.close()
    logger.info(f"  Forecast: {len(forecast)} rows")
    logger.info(f"  Actuals:  {len(actuals)} rows")

    logger.info("Building features...")
    engineer = ForecastFeatureEngineer()
    features = engineer.build_features(forecast, actuals, max_samples=50000)
    logger.info(f"  Feature matrix: {len(features)} rows x {len(features.columns)} cols")

    target = "Actuals___Revenue_Qty"
    exclude = [c for c in features.columns
               if c.startswith("Resultant_") or c.startswith("Lag0_") or c.startswith("Lag1_")
               or c.startswith("Accuracy_") or c.startswith("Bias_")
               or "ForecastID" in c or target in c]
    feature_cols = [c for c in features.columns if c not in exclude]
    for c in features.columns:
        if features[c].dtype.name == "category" or features[c].dtype == object:
            features[c] = features[c].astype("category").cat.codes if features[c].nunique() > 2 else pd.factorize(features[c])[0]

    X = features[feature_cols].fillna(0).astype(float)
    y = features[target].fillna(0).astype(float)

    train_size = int(len(X) * 0.8)
    X_train, X_test = X[:train_size], X[train_size:]
    y_train, y_test = y[:train_size], y[train_size:]
    logger.info(f"  Train: {len(X_train)}, Test: {len(X_test)}")

    logger.info("Training models...")
    from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
    from sklearn.linear_model import LinearRegression, Ridge
    from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

    models = {
        "linear": LinearRegression(),
        "ridge": Ridge(alpha=1.0),
        "random_forest": RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        "gradient_boosting": GradientBoostingRegressor(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42),
    }

    results = []
    best_model = None
    best_acc = -1
    best_name = ""

    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)
        acc = np.mean(1 - np.abs((y_test.values - y_pred) / np.maximum(y_test.values, 1e-10)))
        acc_pct = round(max(0, acc) * 100, 2)
        results.append({"model": name, "mae": round(mae, 2), "rmse": round(rmse, 2),
                        "r2": round(r2, 4), "accuracy_pct": acc_pct})
        logger.info(f"  {name}: MAE={mae:.2f}, R²={r2:.4f}, Acc={acc_pct}%")
        if acc_pct > best_acc:
            best_acc = acc_pct
            best_model = model
            best_name = name

    eval_df = pd.DataFrame(results)
    print("\n")
    print(eval_df.to_string(index=False))
    print("\n")
    logger.info(f"Best model: {best_name} ({best_acc}% accuracy)")

    models_dir = Path(__file__).resolve().parent.parent.parent / "models"
    models_dir.mkdir(exist_ok=True)
    import joblib
    joblib.dump(best_model, str(models_dir / f"{best_name}.joblib"))
    logger.info(f"Model saved to models/{best_name}.joblib")

    logger.info("Writing predictions to database...")
    y_pred_best = best_model.predict(X_test)
    result_df = X_test.copy()
    result_df["Item"] = features["Item"].iloc[train_size:].values
    result_df["Country"] = features["Country"].iloc[train_size:].values
    result_df["Period"] = features["Period"].iloc[train_size:].values
    result_df["Predicted_Value"] = y_pred_best
    result_df["Actual_Value"] = y_test.values
    result_df["Error"] = result_df["Actual_Value"] - result_df["Predicted_Value"]
    result_df["Accuracy_Pct"] = np.where(
        result_df["Actual_Value"] > 0,
        (1 - np.abs(result_df["Error"]) / result_df["Actual_Value"]) * 100, 0
    )
    result_df["Model"] = best_name
    result_df["Prediction_Date"] = pd.Timestamp.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect(str(db_path))
    out_cols = ["Item", "Country", "Period", "Model", "Predicted_Value", "Actual_Value", "Error", "Accuracy_Pct", "Prediction_Date"]
    result_df[out_cols].to_sql("FactPrediction", conn, if_exists="replace", index=False)
    logger.info(f"Written {len(result_df)} predictions to FactPrediction table")

    view_path = Path(__file__).resolve().parent.parent.parent / "sql" / "views" / "vw_predictions.sql"
    if view_path.exists():
        conn.executescript(view_path.read_text())
        logger.info("Prediction view created")
    conn.close()

    logger.info("=" * 52)
    logger.info("  Model pipeline complete!")
    logger.info(f"  Best model: {best_name}")
    logger.info(f"  Test accuracy: {best_acc}%")
    logger.info("=" * 52)


if __name__ == "__main__":
    main()
