# Product Requirements Document (PRD)

## Power BI Reporting Dashboards for E&O and SIOP

**Project:** Internship Program — Case Study Implementation
**Version:** 1.0
**Date:** June 2026

---

## 1. Executive Summary

This document defines the product requirements for building two Power BI reporting solutions based on the internship case studies:

1. **E&O (Excess & Obsolete) Reporting Dashboard** — Inventory risk analysis and tracking
2. **SIOP (Sales, Inventory & Operations Planning) Reporting Dashboard** — Forecast accuracy and bias analysis

Both dashboards require robust data handling, professional visual layouts, interactive slicing, and scalable DAX measures. The solution must be built entirely in Power BI (Gen AI generated solutions will be rejected).

---

## 2. Problem Statement

### 2.1 E&O Reporting
Organizations maintain inventory across multiple entities/countries. Each month, each entity submits excess and obsolete inventory data in separate Excel sheets. Currently there is no consolidated view to:
- Track E&O values across periods, regions, business units, and brands
- Distinguish between Excess (surplus stock) and Obsolete (high-risk reserves) inventory
- Measure period-over-period changes in inventory risk exposure

### 2.2 SIOP Reporting
Forecasts are generated monthly as snapshots ("As Of Periods"). Analysts need to compare how forecasts evolved across consecutive snapshots (current vs. previous vs. older) for the same future period, and measure actual forecast accuracy vs. realized sales.

---

## 3. Case Study 1 — E&O Reporting Requirements

### 3.1 Data Handling (ETL)

| Requirement | Description |
|---|---|
| R1.1 | Consolidate monthly entity Excel files into a single fact table |
| R1.2 | Separate data into Excess and Obsolete categories |
| R1.3 | Calculate E&O values by: Period, Region, Country, Business Unit, Brand, Type (Excess/Obsolete) |
| R1.4 | Establish relationships with dimension tables (Region, Country, BU, Brand, etc.) |

### 3.2 Dashboard Requirements

| ID | User Story |
|---|---|
| US1.1 | As an executive, I want to see charts and trend lines with drill-down by hierarchy (Region → Cluster → Country) and (Business Unit → Segment → Brand) |
| US1.2 | As an analyst, I want slicers for: Year-Period, Region, Country, Business Unit, Brand, SKU, Type (Excess/Obsolete). All calculations must respond to slicer selections |
| US1.3 | As an analyst, I want a comparison table showing: Current Month E&O, Previous Month, Growth ($ and %), E&O % (Excess Qty / Total Inventory Stock) |
| US1.4 | As a user, I want additional proposed analytical views beyond the minimum requirements |

### 3.3 Metrics / KPIs

| Metric | Formula |
|---|---|
| Excess Qty | Excess Inventory Stock |
| E&O $ USD | Excess Stock Value in Dollars |
| Period | Month Number |
| E&O Growth (MoM) | Current Month E&O — Previous Month E&O |
| E&O % | Excess Quantity / Total Inventory Stock |

---

## 4. Case Study 2 — SIOP Reporting Requirements

### 4.1 Data Transformation

| Requirement | Description |
|---|---|
| R2.1 | Transform forecast snapshots so that for each future Period, values from the latest AsOfPeriod are labeled "Resultant", the previous snapshot "Lag 0", and the one before "Lag 1" |
| R2.2 | Output separate columns: Resultant (Revenue/Non-Revenue/CAPEX), Lag0 (Revenue/Non-Revenue/CAPEX), Lag1 (Revenue/Non-Revenue/CAPEX) |
| R2.3 | Merge transformed forecast data with Actuals using Period, Item & Country |

### 4.2 Dashboard Requirements

| ID | User Story |
|---|---|
| US2.1 | As an executive, I want charts showing Revenue, Non-Revenue, and CAPEX Forecast by Country |
| US2.2 | As an analyst, I want a Lag Selection filter (Resultant, Lag 0, Lag 1) that dynamically shows the sum of the corresponding Revenue, Non-Revenue, and CAPEX columns |
| US2.3 | As an analyst, I want proposed additional analysis for deeper insights |

### 4.3 Metrics / KPIs

| Metric | Formula |
|---|---|
| Forecast Accuracy % | 1 - ABS(Lags Qty - Actuals Qty) / Actuals Qty |
| Forecast Bias % | (Lags Qty - Sales Actuals Qty) / Sales Actuals Qty |

---

## 5. Data Model Specification

### 5.1 Source Data — Forecast Table

| Field | Type | Description |
|---|---|---|
| Item | Text | Product/Item identifier |
| Country | Text | Country code (A, B, C, D) |
| AsOfPeriod | Text | Snapshot period when forecast was generated (e.g., "2023 P10") |
| Period | Text | Future period being forecasted (e.g., "2024 P08") |
| PeriodOffset | Integer | Months ahead (1-12) |
| Segmentation_Country | Text | Country segmentation code |
| Segmentation_CountryGroup | Text | Country group segmentation code |
| Segmentation_Cluster | Text | Cluster segmentation code |
| Segmentation_Region | Text | Region segmentation code |
| Segmentation_Global | Text | Global segmentation code |
| Lifecycle | Text | Product lifecycle stage |
| Set_vs_FG | Text | Set vs. Finished Goods flag |
| Non Revenue Forecast | Decimal | Non-revenue forecast quantity |
| CAPEX Foreacast | Decimal | CAPEX forecast quantity (note: source has typo) |
| Revenue Forecast | Decimal | Revenue forecast quantity |

- **Row Count:** 246,478
- **Granularity:** Item × Country × AsOfPeriod × Period

### 5.2 Source Data — Actual Table

| Field | Type | Description |
|---|---|---|
| Item | Text | Product/Item identifier |
| Country | Text | Country code |
| Period | Text | Actuals period (e.g., "2023 P12") |
| Actuals___Revenue_Qty | Integer | Actual revenue quantity sold |
| Actuals___NonRevenue_Qty | Integer | Actual non-revenue quantity |
| Actuals___Capex_Qty | Integer | Actual CAPEX quantity |

- **Row Count:** 500,001
- **Granularity:** Item × Country × Period

### 5.3 Proposed Star Schema

**Fact Tables:**
- `FactForecast` (246K rows) — all forecast data
- `FactActuals` (500K rows) — all actuals data
- `FactEandO` (from entity sheets) — excess & obsolete data

**Dimension Tables:**
- `DimItem`
- `DimCountry` (with Region, Cluster, CountryGroup, Global hierarchies)
- `DimPeriod`
- `DimBusinessUnit` (with Segment, Brand hierarchy)
- `DimType` (Excess / Obsolete)
- `DimAsOfPeriod` (for SIOP snapshot comparison)

---

## 6. Technical Requirements

### 6.1 Platform
- **Tool:** Microsoft Power BI Desktop + Power BI Service
- **Data Source:** Excel Binary (.xlsb) and Excel (.xlsx) workbooks
- **Data Transformation:** Power Query (M language)
- **Measures:** DAX

### 6.2 Data Transformation Requirements
- E&O: Append multiple entity sheets, unpivot categories, merge with dimension tables
- SIOP: Self-join Forecast table on AsOfPeriod to create Resultant / Lag0 / Lag1 columns; merge with Actuals on Period, Item, Country

### 6.3 DAX Measures Required (SIOP)
```dax
Forecast Accuracy % = 1 - ABS([Lags Qty] - [Actuals Qty]) / [Actuals Qty]
Forecast Bias % = DIVIDE([Lags Qty] - [Sales Actuals Qty], [Sales Actuals Qty])
```

### 6.4 DAX Measures Required (E&O)
```dax
E&O Growth = [Current Month E&O] - [Previous Month E&O]
E&O % = DIVIDE([Excess Qty], [Total Inventory Stock])
```

### 6.5 Performance Considerations
- Data volume: ~750K combined rows
- Use proper star schema to minimize row context transitions
- Avoid bidirectional cross-filtering unless necessary
- Consider aggregations for large fact tables

---

## 7. Acceptance Criteria

| ID | Criterion | Case Study |
|---|---|---|
| AC1 | All entity data is consolidated into a single fact table | E&O |
| AC2 | Excess and Obsolete are clearly separated and labeled | E&O |
| AC3 | E&O values can be filtered by Period, Region, Country, BU, Brand, Type | E&O |
| AC4 | Drill-down works across both defined hierarchies | E&O |
| AC5 | All slicers correctly modify underlying calculations | E&O |
| AC6 | MoM comparison table is accurate | E&O |
| AC7 | Forecast data is transformed into Resultant/Lag0/Lag1 columns | SIOP |
| AC8 | Forecast and Actual data are merged on Period, Item, Country | SIOP |
| AC9 | Forecast Accuracy % and Forecast Bias % calculate correctly | SIOP |
| AC10 | Lag Selection filter dynamically switches between Lag columns | SIOP |
| AC11 | Executive charts display Revenue, Non-Revenue, CAPEX by Country | SIOP |

---

## 8. Appendix

### 8.1 Duplicate File Cleanup Note
The following files are duplicates and can be safely deleted:
- `Case Studies - Internship Program - Jun2026 (1) (1).pptx` (duplicate of `.pptx`)
- `Case Studies - Internship Program - Jun2026 (1) (2).pptx` (duplicate of `.pptx`)
- `Case Study 2 SIOP Reporting (1).xlsb` (duplicate of `.xlsb`)
- `Unconfirmed 58983.crdownload` (corrupted partial download)

### 8.2 Source File Inventory
| File | Size | Purpose |
|---|---|---|
| Case Studies - Internship Program - Jun2026 (1).pptx | 618 KB | Case study instructions |
| Case Study 2 SIOP Reporting.xlsb | 16 MB | Raw data (Forecast + Actual sheets) |
