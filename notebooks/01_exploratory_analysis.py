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
# # SIOP & E&O Data — Exploratory Analysis
#
# Run this notebook after extracting data to explore the raw datasets.

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

pd.set_option("display.max_columns", 20)
pd.set_option("display.max_rows", 20)

# %%
# Load extracted data
forecast = pd.read_parquet("../data/staging/forecast_raw.parquet")
actuals = pd.read_parquet("../data/staging/actual_raw.parquet")

print(f"Forecast: {forecast.shape} — {forecast.memory_usage(deep=True).sum() / 1e6:.1f} MB")
print(f"Actuals: {actuals.shape} — {actuals.memory_usage(deep=True).sum() / 1e6:.1f} MB")

# %% [markdown]
# ## 1. Forecast Data Overview

# %%
forecast.head()

# %%
forecast.describe()

# %%
forecast.isnull().sum()

# %%
forecast.nunique()

# %%
forecast["AsOfPeriod"].value_counts().sort_index()

# %%
forecast["Period"].nunique(), sorted(forecast["Period"].unique())[:10]

# %%
forecast["Country"].value_counts()

# %%
forecast.groupby("Country")[["Revenue Forecast"]].sum()

# %% [markdown]
# ## 2. Actuals Data Overview

# %%
actuals.head()

# %%
actuals.describe()

# %%
actuals.isnull().sum()

# %%
actuals["Period"].value_counts().sort_index().head(10)

# %% [markdown]
# ## 3. Merge Coverage

# %%
# Check how many forecast periods have matching actuals
forecast_periods = set(forecast["Period"].unique())
actuals_periods = set(actuals["Period"].unique())
common = forecast_periods & actuals_periods

print(f"Forecast periods: {len(forecast_periods)}")
print(f"Actuals periods: {len(actuals_periods)}")
print(f"Common periods: {len(common)}")
print(f"Forecast without actuals: {len(forecast_periods - actuals_periods)}")

# %%
# Check merge rate
merged = forecast.merge(actuals, on=["Period", "Item", "Country"], how="left")
matched = merged["Actuals___Revenue_Qty"].notna().sum()
print(f"Matched rows: {matched}/{len(merged)} ({matched/len(merged)*100:.1f}%)")

# %% [markdown]
# ## 4. SIOP Lag Pivot Preview

# %%
from src.transform.siop.lag_pivot import SIOPLagPivot

pivot = SIOPLagPivot()
result = pivot.transform(forecast.head(10000))
result.head()

# %% [markdown]
# ## 5. KPI Preview

# %%
from src.transform.siop.merge_actuals import SIOPMergeActuals
from src.transform.siop.kpi_calc import SIOPKPICalc

merged = SIOPMergeActuals().transform(result, actuals)
kpi = SIOPKPICalc().transform(merged)
kpi[[c for c in kpi.columns if "Accuracy" in c or "Bias" in c or "Revenue" in c]].head(10)

# %% [markdown]
# ## 6. Dimension Tables

# %%
from src.dims.builder import DimensionBuilder

dims = DimensionBuilder().build_all(forecast)
for name, df in dims.items():
    print(f"{name}: {df.shape}")

# %%
dims["DimPeriod"].head(15)

# %%
dims["DimCountry"]
