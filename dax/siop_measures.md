# SIOP Reporting — DAX Measures

## Lag Selection Helper Table

Create a calculated table in Power BI:
```dax
Lag Selection = 
DATATABLE(
    "Lag", STRING,
    "SortOrder", INTEGER,
    {
        {"Resultant", 1},
        {"Lag 0", 2},
        {"Lag 1", 3}
    }
)
```

---

## Dynamic Forecast Measures

### Dynamic Revenue Forecast
```dax
Dynamic Revenue Forecast =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
RETURN
    SWITCH(
        SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_Revenue_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_Revenue_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_Revenue_Forecast]),
        SUM(FactForecast[Resultant_Revenue_Forecast])
    )
```
Returns revenue forecast for the selected lag. Powers all visual charts.

### Dynamic Non-Revenue Forecast
```dax
Dynamic Non-Revenue Forecast =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
RETURN
    SWITCH(
        SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_Non_Revenue_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_Non_Revenue_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_Non_Revenue_Forecast]),
        SUM(FactForecast[Resultant_Non_Revenue_Forecast])
    )
```

### Dynamic CAPEX Forecast
```dax
Dynamic CAPEX Forecast =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
RETURN
    SWITCH(
        SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_CAPEX_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_CAPEX_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_CAPEX_Forecast]),
        SUM(FactForecast[Resultant_CAPEX_Forecast])
    )
```

---

## KPI Measures

### Forecast Accuracy %
```dax
Forecast Accuracy % =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
VAR LagsQty =
    SWITCH(
        SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_Revenue_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_Revenue_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_Revenue_Forecast]),
        SUM(FactForecast[Resultant_Revenue_Forecast])
    )
VAR ActualsQty =
    SUM(FactActuals[Actuals___Revenue_Qty])
VAR Result =
    1 - ABS(LagsQty - ActualsQty) / ActualsQty
RETURN
    IF(ActualsQty > 0, Result, BLANK())
```
Higher is better (1.0 = perfect forecast). Denominator is actuals.

### Forecast Bias %
```dax
Forecast Bias % =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
VAR LagsQty =
    SWITCH(
        SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_Revenue_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_Revenue_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_Revenue_Forecast]),
        SUM(FactForecast[Resultant_Revenue_Forecast])
    )
VAR ActualsQty =
    SUM(FactActuals[Actuals___Revenue_Qty])
VAR Result =
    DIVIDE(LagsQty - ActualsQty, ActualsQty, 0)
RETURN
    IF(ActualsQty > 0, Result, BLANK())
```
Positive = Over-forecast. Negative = Under-forecast. Zero = Perfect.

---

## Executive Summary Measures

### Total Forecast by Type (Dynamic)
```dax
Total Revenue Forecast = [Dynamic Revenue Forecast]
Total Non-Revenue Forecast = [Dynamic Non-Revenue Forecast]
Total CAPEX Forecast = [Dynamic CAPEX Forecast]
```

### Forecast vs Actual Variance
```dax
Forecast vs Actual =
[Dynamic Revenue Forecast] - SUM(FactActuals[Actuals___Revenue_Qty])
```

### Accuracy Trend
```dax
Accuracy Trend =
AVERAGEX(
    VALUES(DimPeriod[Period]),
    [Forecast Accuracy %]
)
```
Average accuracy across all periods in context.
