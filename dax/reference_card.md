# DAX Quick Reference Card

## E&O Measures

| Measure | Formula | Purpose |
|---|---|---|
| Total Excess Qty | `SUM(FactEandO[Excess_Qty])` | Total excess inventory |
| Total E&O USD | `SUM(FactEandO[EandO_USD])` | Total value at risk |
| Previous Month E&O | `CALCULATE([Total E&O USD], PREVIOUSMONTH(...))` | Prior period comparison |
| E&O Growth | `[Total E&O USD] - [Previous Month E&O]` | MoM change |
| E&O % Inventory | `DIVIDE(SUM(Excess), SUM(Inventory))` | Risk ratio |

## SIOP Measures

| Measure | Formula | Purpose |
|---|---|---|
| Dynamic Revenue | `SWITCH(SelectedLag, ... )` | Lag-responsive forecast |
| Forecast Accuracy % | `1 - ABS(Lag - Actual) / Actual` | Accuracy score (0-1) |
| Forecast Bias % | `(Lag - Actual) / Actual` | Over/under forecast |
| Forecast vs Actual | `[Dynamic Revenue] - SUM(Actual)` | Absolute variance |
