# Case Studies: Internship Program — June 2026

## Source Documents

| File | Source | Status |
|---|---|---|
| Case Studies - Internship Program - Jun2026 (1).pptx | PPTX | Extracted |
| Case Study 2 SIOP Reporting.xlsb | XLSB (Excel Binary) | Extracted |
| Case Study 2 SIOP Reporting (1).xlsb | XLSB (Duplicate) | Same as above |
| Case Studies - Internship Program - Jun2026 (1) (1).pptx | PPTX (Duplicate) | Same as above |
| Case Studies - Internship Program - Jun2026 (1) (2).pptx | PPTX (Duplicate) | Same as above |
| Unconfirmed 58983.crdownload | Chrome partial download | Corrupted/incomplete |

---

# PART 1: CASE STUDY INSTRUCTIONS (from PPTX)

## Instructions on Case Studies

There are 2 case studies as part of this assessment process. Anyone applying for this internship program needs to complete and submit only one case study. Each case study has same weightage.

### Assessment Criteria
- **Data handling** — Optimized and Robust solution
- **Dashboard Preparation** — well laid out dashboard with professional views, slicers interactions, performance
- **Predictive Model** — Approach taken to develop model, Model review and selection
- **Report submission** — It is recommended to submit a report on your understanding of case study and approach you took to develop solution

### Approach to be followed
- The case studies are complete in itself so you would not need any further help on understanding but feel free to use internet to learn more about topics
- Power BI generated using Gen AI tool will be rejected
- **Submission of report**: Use method provided to college to share files with us. Please share report in Power BI Format.

---

## Case Study 1 — E&O (Excess & Obsolete) Reporting

### Data Handling

We receive Excel workbook containing several sheets of Excess and Obsolete Data, which is updated monthly by each entity (country). Each month, we receive a distinct file and must consolidate this data into a single fact table.

**Definition & Details:**
1. "Excess" are the result of excess inventory stock
2. "Obsolete" are the result of specific reserves placed on high-risk inventory
3. Each Entity code sheet represents Data for a country and the mapping is available in Country mapping table
4. Only append Data sheets with Entity Codes

**Questions/Tasks:**
1. Combine the monthly data from each entity into a single table and integrate it with the data from other periods
2. Separate the fact data table into categories of Excess and Obsolete
3. Need to calculate E&O values for Each Period, By Region, By Country, By Business Unit, By Brand, By Type (Excess/Obsolete)
4. Establish connection with other Dimension tables to display data by categories mentioned above

### Dashboard Preparation

There's a requirement to build E&O Dashboard. You got the required data from each country.

**Data/Metrics:**
- Excess Qty = Excess Inventory Stock
- E&O $ USD = Excess Stock Value in Dollars
- Period = Month Number

**Tasks/Questions:**
Using Sample exercise data attached, create Power BI dashboard for following user stories:
1. Create executive view Charts and Trend Line to drill down data by Hierarchy:
   - (Region → Cluster → Country)
   - (Business Unit → Segment → Brand)
2. Add Slicers to filter data by: Year-Period, Region, Country, Business Unit, Brand, SKU, Type (Excess/Obsolete). This filter selection is expected to change calculations as per selection.
3. Create a Table to compare: E&O Current month, Previous Month, Growth, E&O Percentage (Excess Quantity against Total Inventory Stock)
4. Add your own proposed views if any

---

## Case Study 2 — SIOP (Sales, Inventory & Operations Planning) Reporting

### Data Handling

In Sales, Inventory & Operations Planning (SIOP), forecasts are generated periodically and stored as monthly snapshots. The provided dataset contains forecast data for different "As Of Periods" (the month when the forecast was created) and future forecast periods. The objective is to transform the data so that forecast values from multiple snapshots can be compared side by side.

For a selected latest snapshot (e.g., 2023 P12):
- Latest snapshot values → **Resultant**
- Previous snapshot (2023 P11) → **Lag 0**
- Snapshot before that (2023 P10) → **Lag 1**

For each future forecast period, the output should display these forecast values in separate columns (e.g., Resultant Non_Revenue_Forecast, Lag0 Non_Revenue_Forecast, Lag1 Non_Revenue_Forecast), enabling users to analyze how forecasts have changed over time.

Candidates are expected to use Power BI to perform the required data transformation, create a scalable solution, and present the results in a clear and meaningful format.

**Post the transformation:** On forecast data merge the actual data with forecast using Period, Item & Country.

### Dashboard Preparation

**Tasks/Questions:**
From the transformed data from the earlier scenario, below are few Business Requirements:

**Business logic for KPI:**
1. Forecast Accuracy % = 1 - ABS(Lags Qty - Actuals Qty) / (Actuals Qty)
2. Forecast Bias % = (Lags Qty - Sales Actuals Qty) / (Sales Actuals Qty)

**Requirements:**
1. Create executive view Charts for Revenue, Non-Revenue & CAPEX Forecast by Country
2. Add Lag Selection filter which should include: Resultant, Lag 0 & Lag 1 as options to choose. On selection of the filter, Results should be Sum of the respective column. e.g., on selection of "Lag 0" show sum of Lag 0 Revenue, Lag 0 Non-Revenue & Lag 0 Capex Forecast
3. Please feel free to add your proposed analysis for the data

---

# PART 2: RAW DATA SCHEMA (from XLSB)

## Sheet: Forecast

- **Rows:** 246,478
- **Columns:** 15

| # | Column | Sample Values |
|---|---|---|
| 1 | Item | 72290130, 71173593, 66800399, 74024928 |
| 2 | Country | A, B, C, D |
| 3 | AsOfPeriod | 2023 P10, 2023 P11, 2023 P12 |
| 4 | Period | 2024 P01 — 2024 P12 |
| 5 | PeriodOffset | 1 — 12 (integer) |
| 6 | Segmentation_Country | CY, DX, DZ |
| 7 | Segmentation_CountryGroup | CY, DX, CZ, BZ |
| 8 | Segmentation_Cluster | CX, DZ, BX, CY |
| 9 | Segmentation_Region | CX, DX, BX, CZ |
| 10 | Segmentation_Global | CX, DZ, BX, CY |
| 11 | Lifecycle | (blank or value) |
| 12 | Set_vs_FG | FG |
| 13 | Non Revenue Forecast | Numeric (0 or decimal) |
| 14 | CAPEX Foreacast | Numeric (0 or decimal) — note typo "Foreacast" |
| 15 | Revenue Forecast | Numeric (integer or decimal) |

### Sample Rows

```
Item,Country,AsOfPeriod,Period,PeriodOffset,Seg_Country,Seg_CountryGroup,Seg_Cluster,Seg_Region,Seg_Global,Lifecycle,Set_vs_FG,Non_Rev_Forecast,CAPEX_Forecast,Revenue_Forecast
72290130,A,2023 P10,2024 P08,10,CY,CY,CX,CX,CX,,FG,0,0,42
71173593,A,2023 P12,2024 P01,1,DX,DX,DZ,DX,DZ,,FG,0,0,2
66800399,A,2023 P12,2024 P11,11,DX,DX,BX,CX,BX,,FG,0,0,4
74024928,D,2023 P11,2024 P04,5,CY,CY,CX,CX,CX,,FG,0,0,2
72402750N,D,2023 P12,2024 P01,1,DZ,DZ,CY,CZ,CY,,FG,0,0,2
72413532,D,2023 P12,2024 P03,3,BY,AX,BX,BX,BX,,FG,0,0,11.5
71655028,C,2023 P11,2024 P10,11,DZ,CZ,CX,CX,CX,,FG,0,0.01,1.1
22-4036,B,2023 P11,2024 P04,5,BZ,BZ,BX,BX,BX,,FG,0,0,1
71804010,D,2023 P10,2024 P04,6,CZ,CZ,BX,BX,BX,,FG,0,0,1
2080-1236320,A,2023 P12,2024 P11,11,DZ,DZ,DZ,DZ,DZ,,FG,0,0,35
```

## Sheet: Actual

- **Rows:** 500,001
- **Columns:** 6

| # | Column | Sample Values |
|---|---|---|
| 1 | Item | 66000352, 71453202, I0138.0926, 72205317 |
| 2 | Country | A, B, C |
| 3 | Period | 2023 P12, 2024 P05, 2024 P06, 2024 P11 |
| 4 | Actuals___Revenue_Qty | Integer (0-73) |
| 5 | Actuals___NonRevenue_Qty | Integer (0) |
| 6 | Actuals___Capex_Qty | Integer (0) |

### Sample Rows

```
Item,Country,Period,Actuals___Revenue_Qty,Actuals___NonRevenue_Qty,Actuals___Capex_Qty
66000352,B,2023 P12,17,0,0
71453202,A,2023 P12,73,0,0
I0138.0926,A,2024 P05,20,0,0
72205317,B,2023 P12,16,0,0
I0143.1032,A,2024 P05,5,0,0
71800013,C,2024 P06,2,0,0
71335758,A,2024 P11,4,0,0
72442484,B,2024 P04,2,0,0
74025764,A,2024 P07,1,0,0
ROB10002,A,2024 P07,3,0,0
```

---

## Notes
- Both XLSB files (with and without "(1)") are identical
- All three PPTX files are identical
- The `.crdownload` file is a partial Chrome download — no recoverable data
