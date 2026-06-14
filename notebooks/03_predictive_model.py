# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Predictive Model — SIOP Forecast Accuracy
#
# ## Objective
# Build a forecasting model to predict future Revenue Forecast values based on historical forecast snapshots (Resultant, Lag0, Lag1) and Actuals data. Compare multiple model approaches and select the best performer.

# %% [markdown]
# ### 1. Imports

# %%
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from loguru import logger

from src.model.features import ForecastFeatureEngineer
from src.model.train import ModelTrainer
from src.model.evaluate import ModelEvaluator
from src.model.predict import ForecastPredictor

plt.rcParams["figure.figsize"] = (14, 6)
sns.set_style("darkgrid")
logger.remove()

# %% [markdown]
# ### 2. Load Data

# %%
DB_PATH = Path("data/warehouse/siop_warehouse.db")

import sqlite3
conn = sqlite3.connect(str(DB_PATH))

forecast = pd.read_sql("SELECT * FROM FactForecast", conn)
actuals = pd.read_sql("SELECT * FROM FactActuals", conn)
dims = {
    "country": pd.read_sql("SELECT * FROM DimCountry", conn),
    "period": pd.read_sql("SELECT * FROM DimPeriod", conn),
    "item": pd.read_sql("SELECT * FROM DimItem", conn),
}
conn.close()

logger.info(f"Forecast: {len(forecast)} rows, {len(forecast.columns)} cols")
logger.info(f"Actuals: {len(actuals)} rows, {len(actuals.columns)} cols")
forecast.head(3)

# %% [markdown]
# ### 3. Exploratory Data Analysis

# %%
# Revenue forecast distribution
fig, axes = plt.subplots(1, 3, figsize=(16, 4))
for ax, col, title in zip(axes,
    ["Resultant_Revenue_Forecast", "Lag0_Revenue_Forecast", "Lag1_Revenue_Forecast"],
    ["Resultant Revenue", "Lag0 Revenue", "Lag1 Revenue"]):
    vals = forecast[forecast[col] > 0][col]
    ax.hist(vals, bins=50, color="#3b82f6", alpha=0.7)
    ax.set_title(title)
    ax.set_xlabel("Forecast Qty")
    ax.set_ylabel("Frequency")
plt.tight_layout()
plt.show()

# %%
# Forecast by country
country_cols = [c for c in forecast.columns if "Revenue" in c and ("Resultant" in c or "Lag0" in c or "Lag1" in c)]
country_avg = forecast.groupby("Country")[country_cols].mean().round(1)
country_avg

# %%
# Forecast by PeriodOffset
offset_avg = forecast.groupby("PeriodOffset")[country_cols].mean().round(1)
offset_avg.head(10)

# %%
fig, ax = plt.subplots(figsize=(12, 4))
offset_avg.plot(ax=ax, marker="o", markersize=3)
ax.set_title("Average Forecast by Period Offset (months ahead)")
ax.set_xlabel("Period Offset")
ax.set_ylabel("Avg Forecast Qty")
ax.legend()
plt.tight_layout()
plt.show()

# %%
# Merge coverage
merged = forecast.merge(
    actuals[["Item", "Country", "Period", "Actuals___Revenue_Qty"]],
    on=["Item", "Country", "Period"],
    how="inner"
)
logger.info(f"Merged rows with actuals: {len(merged)} out of {len(forecast)} ({len(merged)/len(forecast)*100:.1f}%)")
merged.head(3)

# %% [markdown]
# ### 4. Feature Engineering

# %%
engineer = ForecastFeatureEngineer()
features = engineer.build_features(forecast, actuals)
logger.info(f"Feature matrix: {len(features)} rows, {len(features.columns)} columns")
feature_cols = [c for c in features.columns if c not in [
    "ForecastID", "AsOfPeriod", "Resultant_Revenue_Forecast",
    "Lag0_Revenue_Forecast", "Lag1_Revenue_Forecast",
    "Resultant_Non_Revenue_Forecast", "Lag0_Non_Revenue_Forecast", "Lag1_Non_Revenue_Forecast",
    "Resultant_CAPEX_Forecast", "Lag0_CAPEX_Forecast", "Lag1_CAPEX_Forecast",
]]
features[feature_cols].head(3)

# %% [markdown]
# ### 5. Train Models — Revenue Forecast

# %%
trainer = ModelTrainer()
target = "Actuals___Revenue_Qty"

X_train, y_train, X_test, y_test = trainer.prepare_data(features, target_col=target)
logger.info(f"X_train: {X_train.shape}, X_test: {X_test.shape}")

# %%
# Train all models
results = trainer.train_all(X_train, y_train)

# %%
# Evaluate on test set
eval_results = []
for name, res in results.items():
    model = res["model"]
    y_pred = model.predict(X_test)
    metrics = ModelEvaluator.evaluate(y_test.values, y_pred, model_name=name)
    metrics["train_mae"] = round(res["train_mae"], 2)
    metrics["train_rmse"] = round(res["train_rmse"], 2)
    eval_results.append(metrics)

eval_df = pd.DataFrame(eval_results)
eval_df

# %%
# Best model
best = eval_df.loc[eval_df["forecast_accuracy_pct"].idxmax()]
logger.info(f"Best model: {best['model']} (Accuracy: {best['forecast_accuracy_pct']}%)")

# %%
# Save best model
best_name = best["model"]
best_model = results[best_name]["model"]
trainer.save_model(best_model, best_name)

# %% [markdown]
# ### 6. Model Evaluation — Residual Analysis

# %%
best_model = results[best_name]["model"]
y_pred_best = best_model.predict(X_test)
residuals = y_test.values - y_pred_best

fig, axes = plt.subplots(1, 3, figsize=(16, 4))

axes[0].scatter(y_pred_best, residuals, alpha=0.3, color="#3b82f6", s=10)
axes[0].axhline(y=0, color="red", linestyle="--", alpha=0.5)
axes[0].set_xlabel("Predicted")
axes[0].set_ylabel("Residuals (Actual - Predicted)")
axes[0].set_title(f"Residuals — {best_name}")

axes[1].hist(residuals, bins=50, color="#3b82f6", alpha=0.7)
axes[1].axvline(x=0, color="red", linestyle="--", alpha=0.5)
axes[1].set_xlabel("Residual Value")
axes[1].set_ylabel("Frequency")
axes[1].set_title("Residual Distribution")

axes[2].scatter(y_test.values, y_pred_best, alpha=0.3, color="#22c55e", s=10)
axes[2].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], "r--", alpha=0.5)
axes[2].set_xlabel("Actual")
axes[2].set_ylabel("Predicted")
axes[2].set_title("Actual vs Predicted")
plt.tight_layout()
plt.show()

residual_analysis = ModelEvaluator.analyze_residuals(y_test.values, y_pred_best)
residual_analysis

# %% [markdown]
# ### 7. Feature Importance

# %%
if best_name in ["random_forest", "gradient_boosting"]:
    importances = pd.DataFrame({
        "feature": X_train.columns,
        "importance": best_model.feature_importances_
    }).sort_values("importance", ascending=False)

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(importances.head(20)["feature"][::-1],
            importances.head(20)["importance"][::-1],
            color="#3b82f6")
    ax.set_xlabel("Importance")
    ax.set_title(f"Top 20 Feature Importances — {best_name}")
    plt.tight_layout()
    plt.show()
    importances.head(15)

# %% [markdown]
# ### 8. Generate Predictions

# %%
predictor = ForecastPredictor()
predictions_df = predictor.predict_future(best_model, X_test)
predictor.write_predictions_to_db(predictions_df, str(DB_PATH))
logger.info("Predictions written to database")

# %%
# Preview predictions
conn = sqlite3.connect(str(DB_PATH))
preds = pd.read_sql("SELECT * FROM FactPrediction LIMIT 10", conn)
conn.close()
preds

# %% [markdown]
# ### 9. Model Selection Summary
#
# | Model | Test MAE | Test RMSE | MAPE (%) | R² | Forecast Accuracy (%) |
# |---|---|---|---|---|---|
# | ... | ... | ... | ... | ... | ... |

# %%
eval_df

# %% [markdown]
# ## Conclusion
#
# The best performing model is **{best_name}** with a forecast accuracy of **{best['forecast_accuracy_pct']}%**.
# This model is saved to `models/` and predictions are available in the `FactPrediction` table for Power BI consumption.
