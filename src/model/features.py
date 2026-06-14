import pandas as pd
import numpy as np
from loguru import logger


class ForecastFeatureEngineer:
    TARGET_COLS = ["Actuals___Revenue_Qty", "Actuals___NonRevenue_Qty", "Actuals___Capex_Qty"]

    def build_features(
        self,
        forecast: pd.DataFrame,
        actuals: pd.DataFrame,
        max_samples: int = 50000,
    ) -> pd.DataFrame:
        logger.info("Building features for predictive model")

        df = forecast.copy()
        merge_keys = [k for k in ["Item", "Country", "Period"] if k in df.columns]

        if merge_keys and df[merge_keys].duplicated().any():
            logger.warning(f"Deduplicating forecast on {merge_keys}")
            num_cols = df.select_dtypes(include="number").columns
            group_cols = merge_keys + [c for c in df.columns if c not in merge_keys and c not in num_cols]
            df = df.groupby(merge_keys, as_index=False)[num_cols].mean()

        actuals = actuals.copy()
        actual_targets = [c for c in self.TARGET_COLS if c in actuals.columns]
        if actual_targets and len(merge_keys) == 3:
            df = df.merge(
                actuals[merge_keys + actual_targets], on=merge_keys, how="left"
            )

        df = df[df[self.TARGET_COLS[0]] > 0] if self.TARGET_COLS[0] in df.columns else df
        df = df[df["Resultant_Revenue_Forecast"] > 0] if "Resultant_Revenue_Forecast" in df.columns else df

        if len(df) > max_samples:
            df = df.sample(max_samples, random_state=42)
            logger.info(f"Sampled to {max_samples} rows")

        for prefix in ["Revenue", "Non_Revenue", "CAPEX"]:
            resultant = f"Resultant_{prefix}_Forecast"
            lag0 = f"Lag0_{prefix}_Forecast"
            lag1 = f"Lag1_{prefix}_Forecast"
            for col in [resultant, lag0, lag1]:
                if col in df.columns:
                    df[f"lag_{col}"] = df[col]
            avail = [c for c in [resultant, lag0, lag1] if c in df.columns]
            if avail:
                df[f"lag_avg_{prefix}"] = df[avail].mean(axis=1)
                df[f"lag_std_{prefix}"] = df[avail].std(axis=1).fillna(0)
                if len(avail) >= 2:
                    df[f"lag_trend_{prefix}"] = df[avail[0]] - df[avail[-1]]
                else:
                    df[f"lag_trend_{prefix}"] = 0

        if "PeriodOffset" in df.columns:
            df["period_offset"] = df["PeriodOffset"].fillna(0).astype(int)
            df["period_offset_sq"] = df["period_offset"] ** 2

        if "Period" in df.columns:
            df["period_year"] = df["Period"].str[:4].astype(int, errors="ignore")
            df["period_month"] = df["Period"].str[5:].str.replace("P", "").astype(int, errors="ignore")

        if "Country" in df.columns:
            country_means = df.groupby("Country")[[c for c in df.columns if c.startswith("lag_") and "avg" in c]].mean()
            country_means.columns = [f"country_{c}" for c in country_means.columns]
            df = df.merge(country_means.fillna(0), on="Country", how="left")

        for c in df.columns:
            if df[c].dtype == object:
                df[c] = df[c].astype("category")

        df = df.fillna(0)
        logger.info(f"Features built: {len(df)} rows, {len(df.columns)} columns")
        return df
