# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
# ---

# %% [markdown]
# # Data Quality Assessment
#
# Run quality checks on extracted and transformed data.

# %%
import pandas as pd
import numpy as np

forecast = pd.read_parquet("../data/staging/forecast_raw.parquet")
actuals = pd.read_parquet("../data/staging/actual_raw.parquet")

try:
    transformed = pd.read_parquet("../data/staging/transformed_siop.parquet")
    has_transformed = True
except FileNotFoundError:
    has_transformed = False

# %%
from src.quality.checks import DataQualityChecker

checker = DataQualityChecker(max_null_rate=0.05)

tables = {"Forecast": forecast, "Actual": actuals}
if has_transformed:
    tables["Transformed"] = transformed

results = checker.check_all(tables)

# %%
for name, result in results.items():
    status = "PASS" if result.passed else "FAIL"
    print(f"{name:20s} | {result.row_count:>8,} rows | {status}")
    for e in result.errors[:5]:
        print(f"  └─ {e}")

# %%
# Detailed null analysis
print("=== Forecast Nulls ===")
print(forecast.isnull().sum()[forecast.isnull().sum() > 0])

print("\n=== Actual Nulls ===")
print(actuals.isnull().sum()[actuals.isnull().sum() > 0])

# %%
# Duplicate analysis
print(f"Forecast duplicates: {forecast.duplicated().sum()}")
print(f"Actual duplicates: {actuals.duplicated().sum()}")

if has_transformed:
    print(f"Transformed duplicates: {transformed.duplicated().sum()}")

# %%
# Distribution of PeriodOffset
forecast["PeriodOffset"].value_counts().sort_index().plot(kind="bar", figsize=(12, 4))
plt.title("PeriodOffset Distribution")
plt.xlabel("PeriodOffset (months ahead)")
plt.ylabel("Count")
plt.show()
