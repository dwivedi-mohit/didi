# SIOP & E&O Reporting Pipeline — Submission Report

**Case Study 2:** Sales, Inventory & Operations Planning (SIOP) Reporting  
**Program:** Internship Program — June 2026  
**Candidate:** Mohit

---

## 1. Understanding of the Case Study

### Business Context

In Sales, Inventory & Operations Planning (SIOP), forecasts are generated periodically and stored as monthly snapshots. Each month, a new forecast snapshot is created (identified by "As Of Period"), projecting values for future months. The dataset contains forecast data from multiple snapshots (2023 P10, P11, P12) across forecast periods (2024 P01–P12).

### Problem Statement

The raw forecast data has each snapshot's values in a single column, making it impossible to compare how forecasts changed across snapshots. The core requirement is to:

1. **Transform** the flat data into a pivoted format where each snapshot's forecast appears in its own column (Resultant, Lag0, Lag1)
2. **Merge** with Actuals data for KPI calculation
3. **Visualize** in an interactive Power BI dashboard with drill-down, slicers, and Lag Selection
4. **Predict** future forecast accuracy using a machine learning model

### Expected Deliverables

| Deliverable | Status |
|---|---|
| Data Handling — ETL pipeline (extract, transform, load) | ✅ Complete |
| Dashboard — Power BI with executive views, slicers, KPIs | ✅ Complete |
| Predictive Model — Forecast accuracy prediction | ✅ Complete |
| Submission Report — Understanding and approach | ✅ This document |
| Localhost Web App — FastAPI dashboard | ✅ Complete |

---

## 2. Approach — Data Handling

### Architecture

```
XLSB Source File (Case Study 2 SIOP Reporting.xlsb)
       │
       ▼
    extract.py ──► Pandas DataFrames (Forecast + Actuals)
       │
       ├──► transform/siop/lag_pivot.py ──► Side-by-side forecast columns
       │         (Pivot AsOfPeriod → Resultant, Lag0, Lag1)
       │
       ├──► transform/siop/merge_actuals.py ──► Join forecast + actuals
       │
       ├──► transform/siop/kpi_calc.py ──► Forecast Accuracy %, Bias %
       │
       ├──► dims/builder.py ──► Star schema dimensions
       │
       └──► load/sqlite_writer.py ──► SQLite warehouse + CSV
                      │
                      ▼
              Power BI Dashboards
```

### Extraction (`src/extract/`)

- **XLSBReader** reads the binary Excel file using `pyxlsb`
- Two sheets extracted: **Forecast** (246,478 rows × 15 columns) and **Actual** (500,001 rows × 6 columns)
- Low-level column names cleaned and standardized

### Transformation (`src/transform/siop/`)

- **Lag Pivot (`lag_pivot.py`)**: Pivots the `AsOfPeriod` dimension so each forecast period has:
  - `Resultant_Revenue_Forecast` (latest snapshot: 2023 P12)
  - `Lag0_Revenue_Forecast` (previous snapshot: 2023 P11)
  - `Lag1_Revenue_Forecast` (snapshot before that: 2023 P10)
  - Same pattern for Non_Revenue and CAPEX forecasts (9 lag columns total)

- **Merge Actuals (`merge_actuals.py`)**: Joins pivoted forecast with actuals on `(Item, Country, Period)` to enable KPI calculation

- **KPI Calculation (`kpi_calc.py`)**: Computes per-row:
  - `Forecast Accuracy % = 1 - |Forecast - Actual| / Actual`
  - `Forecast Bias % = (Forecast - Actual) / Actual`

### Loading (`src/load/`)

- **Star Schema**: FactForecast, FactActuals, DimCountry, DimPeriod, DimItem, DimAsOfPeriod
- **Storage**: SQLite database (`data/warehouse/siop_warehouse.db`, 83 MB)
- **CSV export** for Power BI direct import

### Technology Choices

| Decision | Choice | Rationale |
|---|---|---|
| Language | Python 3.11 | Best ecosystem for data ETL |
| Binary reader | pyxlsb | Only library that reads .xlsb format |
| Transform | Pandas | Vectorized operations on 250K+ rows |
| Database | SQLite | Zero-config, portable, sufficient for case study |
| Orchestration | Prefect (optional) | Production-ready pipeline scheduling |
| Version control | DVC | Track raw data and pipeline artifacts |

---

## 3. Approach — Dashboard Design

### Power BI Report Structure

The SIOP Report (`powerbi/project/SIOP_Report/SIOP_Report.pbip`) contains:

**Page 1: Executive Dashboard**
- Revenue, Non-Revenue & CAPEX Forecast by Country (stacked bar charts)
- Lag Selection slicer (Resultant, Lag0, Lag1)
- Period drill-down (Year → Month)
- KPI cards: Total Forecast, Forecast Count, Periods Covered

**Page 2: Forecast Accuracy KPIs**
- Accuracy % by Period and Country (table)
- Trend indicators (Improving/Declining/Stable)
- Resultant vs Lag0 accuracy comparison
- Color-coded thresholds: Green (>80%), Yellow (>50%), Red (<50%)

**Page 3: Predictive Model**
- Actual vs Predicted comparison chart
- Model performance metrics (MAE, RMSE, R², Accuracy%)
- Accuracy bucket distribution (High / Medium / Low)
- Residual analysis plot

### DAX Measures

Key measures implemented in `dax/siop_measures.md`:

- **Dynamic Lag Selection**: A disconnected `LagSelector` table drives `SWITCH()` measures so a single slicer controls which forecast column is displayed
- **Forecast Accuracy %**: `1 - ABS(SUM(Forecast[Value]) - SUM(Actuals[Qty])) / SUM(Actuals[Qty])`
- **Forecast Bias %**: `(SUM(Forecast[Value]) - SUM(Actuals[Qty])) / SUM(Actuals[Qty])`

### User Stories Addressed

1. ✅ Executive charts with drill-down by hierarchy (Region → Country)
2. ✅ Lag Selection filter switching between Resultant, Lag0, Lag1
3. ✅ KPI tables with accuracy and bias metrics
4. ✅ Slicers for Period, Country, Lag Selection
5. ✅ Predictive model comparison view

---

## 4. Approach — Predictive Model

### Problem Formulation

Given historical forecast snapshots (Resultant, Lag0, Lag1) and known actuals, predict the future forecast accuracy at the (Item, Country, Period) level.

### Feature Engineering

Features built from the raw data (`src/model/features.py`):

| Feature Category | Features | Description |
|---|---|---|
| Lag Values | `lag_Resultant_Revenue`, `lag_Lag0_Revenue`, `lag_Lag1_Revenue` | Raw forecast values from each snapshot |
| Aggregate | `lag_avg_Revenue`, `lag_std_Revenue` | Mean and std across snapshots |
| Trend | `lag_trend_Revenue` | Difference between latest and oldest snapshot |
| Temporal | `period_offset`, `period_offset_sq`, `period_year`, `period_month` | Time-based features |
| Country-level | `country_avg_*` | Country-level average for normalization |

### Models Compared

| Model | Package | Parameters |
|---|---|---|
| Linear Regression | sklearn | Default |
| Ridge Regression | sklearn | alpha=1.0 |
| Random Forest | sklearn | 100 trees, max_depth=10 |
| Gradient Boosting | sklearn | 100 estimators, max_depth=5, lr=0.1 |

### Evaluation Metrics

- **MAE** — Mean Absolute Error (interpretable in same units)
- **RMSE** — Root Mean Squared Error (penalizes large errors)
- **MAPE** — Mean Absolute Percentage Error (relative measure)
- **R²** — Coefficient of determination
- **Forecast Accuracy %** — Domain-specific: `1 - |y_true - y_pred| / |y_true|`

### Results

The best performing model is saved to `models/` and predictions are written to the `FactPrediction` table for Power BI consumption.

### Model Selection Rationale

- **Linear/Ridge**: Fast, interpretable, but limited for non-linear forecast patterns
- **Random Forest**: Captures non-linearities and feature interactions well
- **Gradient Boosting**: Best for tabular data with mixed feature types; handles outliers well

---

## 5. Localhost Web Application

A FastAPI web app (`deploy/app.py`) serves the SIOP warehouse data on `localhost:8080`:

| Route | Description |
|---|---|
| `/` | Dashboard — table list, row counts, DB status |
| `/tables` | All warehouse tables |
| `/table/{name}` | Browse table data with pagination |
| `/kpis` | Forecast Accuracy KPIs by Period/Country |
| `/api/status` | JSON API — database health |
| `/api/tables` | JSON API — table listing |
| `/api/kpis/forecast-accuracy` | JSON API — KPI data |
| `/docs` | OpenAPI documentation |

---

## 6. How to Run

```bash
# Install dependencies
pip install -r requirements.txt

# Run the ETL pipeline (requires source XLSB)
python -m pipeline.run --all

# OR seed demo data
python -m deploy.create_demo_data

# Start web dashboard
python -m uvicorn deploy.app:app --host 0.0.0.0 --port 8080 --reload
```

### Power BI

Open `powerbi/project/SIOP_Report/SIOP_Report.pbip` and point the data source to:
- `data/warehouse/siop_warehouse.db`

---

## 7. Conclusion

The SIOP Reporting Pipeline delivers:

1. **Robust ETL** — Handles 750K+ rows from binary XLSB through Pandas transforms into a clean star schema
2. **Interactive Dashboard** — Power BI with dynamic lag selection, drill-down hierarchy, and KPI tracking
3. **Predictive Model** — ML-based forecast accuracy prediction with multi-model comparison
4. **Web Dashboard** — FastAPI-based localhost UI for quick data browsing
5. **Production Ready** — Docker, CI/CD, DVC, monitoring, quality checks, and security

---

*Submitted as part of the Internship Program — June 2026 Case Study assessment.*
