# E&O Reporting — DAX Measures

## Base Measures

### Total Excess Qty
```dax
Total Excess Qty = SUM(FactEandO[Excess_Qty])
```
Sum of all excess inventory quantities across selected filters.

### Total E&O USD
```dax
Total E&O USD = SUM(FactEandO[EandO_USD])
```
Total excess & obsolete stock value in USD.

---

## Time Intelligence

### Previous Month E&O
```dax
Previous Month E&O =
CALCULATE(
    [Total E&O USD],
    PREVIOUSMONTH(DimPeriod[Date])
)
```
E&O value from the previous calendar month.

### E&O Growth (MoM)
```dax
E&O Growth = [Total E&O USD] - [Previous Month E&O]
```
Absolute change in E&O value from previous month.

### E&O Growth %
```dax
E&O Growth % =
DIVIDE([E&O Growth], [Previous Month E&O], 0)
```
Percentage change in E&O value month-over-month.

---

## Composition Measures

### E&O % of Total Inventory
```dax
E&O % of Inventory =
DIVIDE(
    SUM(FactEandO[Excess_Qty]),
    SUM(FactEandO[Total_Inventory]),
    0
)
```
Excess quantity as a percentage of total inventory stock.

### Excess vs Obsolete Split
```dax
Excess % = 
DIVIDE(
    CALCULATE([Total E&O USD], FactEandO[Type] = "Excess"),
    [Total E&O USD],
    0
)

Obsolete % = 
DIVIDE(
    CALCULATE([Total E&O USD], FactEandO[Type] = "Obsolete"),
    [Total E&O USD],
    0
)
```

---

## Dynamic Drill-Down

### E&O by Hierarchy
```dax
E&O by Hierarchy = 
SWITCH(
    TRUE(),
    ISINSCOPE(DimCountry[Country]), [Total E&O USD],
    ISINSCOPE(DimCountry[Cluster]), SUMX(VALUES(DimCountry[Cluster]), [Total E&O USD]),
    ISINSCOPE(DimCountry[Region]), SUMX(VALUES(DimCountry[Region]), [Total E&O USD]),
    [Total E&O USD]
)
```
Respects drill-down path: Region → Cluster → Country.
