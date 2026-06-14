# Data Model Documentation

## Star Schema Overview

```
                    ┌──────────────────────┐
                    │     DimCountry       │
                    │──────────────────────│
                    │ CountryID (PK)       │
                    │ Country              │
                    │ CountryGroup         │
                    │ Cluster              │
                    │ Region               │
                    │ GlobalRegion         │
                    └──────────┬───────────┘
                               │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
          ▼                    ▼                    ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│   FactForecast   │  │   FactActuals    │  │    FactEandO     │
│──────────────────│  │──────────────────│  │──────────────────│
│ Item (FK)        │  │ Item (FK)        │  │ Period (FK)      │
│ Country (FK)     │  │ Country (FK)     │  │ Country (FK)     │
│ Period (FK)      │  │ Period (FK)      │  │ Type (FK)        │
│ AsOfPeriod (FK)  │  │ Revenue_Qty      │  │ Excess_Qty       │
│ Resultant_Rev    │  │ NonRevenue_Qty   │  │ Obsolete_Qty     │
│ Lag0_Rev         │  │ Capex_Qty        │  │ EandO_Qty        │
│ Lag1_Rev         │  └──────────────────┘  │ EandO_USD        │
│ (plus NR/CAPEX)  │                        │ Total_Inventory  │
└──────────────────┘                        └──────────────────┘
         │                                        │
         ▼                                        ▼
┌──────────────────┐                    ┌──────────────────┐
│    DimPeriod     │                    │     DimType      │
│──────────────────│                    │──────────────────│
│ PeriodID (PK)    │                    │ TypeID (PK)      │
│ Period           │                    │ Type             │
│ Year             │                    │ Description      │
│ Month            │                    └──────────────────┘
│ Quarter          │
│ PeriodSort       │
└──────────────────┘

┌──────────────────┐
│     DimItem      │
│──────────────────│
│ ItemID (PK)      │
│ Item             │
└──────────────────┘

┌──────────────────┐
│  DimAsOfPeriod   │
│──────────────────│
│ AsOfPeriodID(PK) │
│ AsOfPeriod       │
│ Year             │
│ Month            │
│ SnapshotLabel    │
│ SnapshotRank     │
└──────────────────┘
```

## Table Definitions

### FactForecast (after Lag pivot)
| Column | Type | Description |
|---|---|---|
| ForecastID | INTEGER PK | Auto-increment |
| Item | TEXT FK | Product/item identifier |
| Country | TEXT FK | Country code |
| Period | TEXT FK | Future period being forecasted |
| AsOfPeriod | TEXT | Snapshot period |
| PeriodOffset | INTEGER | Months ahead |
| Resultant_Revenue_Forecast | REAL | Latest snapshot's revenue forecast |
| Resultant_Non_Revenue_Forecast | REAL | Latest snapshot's non-revenue forecast |
| Resultant_CAPEX_Forecast | REAL | Latest snapshot's CAPEX forecast |
| Lag0_Revenue_Forecast | REAL | Previous snapshot's revenue forecast |
| Lag0_Non_Revenue_Forecast | REAL | Previous snapshot's non-revenue forecast |
| Lag0_CAPEX_Forecast | REAL | Previous snapshot's CAPEX forecast |
| Lag1_Revenue_Forecast | REAL | Older snapshot's revenue forecast |
| Lag1_Non_Revenue_Forecast | REAL | Older snapshot's non-revenue forecast |
| Lag1_CAPEX_Forecast | REAL | Older snapshot's CAPEX forecast |

### FactActuals
| Column | Type | Description |
|---|---|---|
| ActualID | INTEGER PK | Auto-increment |
| Item | TEXT FK | Product/item identifier |
| Country | TEXT FK | Country code |
| Period | TEXT FK | Actual period |
| Actuals_Revenue_Qty | INTEGER | Actual revenue quantity sold |
| Actuals_NonRevenue_Qty | INTEGER | Actual non-revenue quantity |
| Actuals_Capex_Qty | INTEGER | Actual CAPEX quantity |

### FactEandO
| Column | Type | Description |
|---|---|---|
| EandOID | INTEGER PK | Auto-increment |
| Period | TEXT FK | Month number |
| Country | TEXT FK | Country |
| BusinessUnit | TEXT | Business unit |
| Brand | TEXT | Brand name |
| Type | TEXT | Excess or Obsolete |
| Excess_Qty | REAL | Excess inventory quantity |
| Obsolete_Qty | REAL | Obsolete inventory quantity |
| EandO_Qty | REAL | Total quantity |
| EandO_USD | REAL | Value in USD |
| Total_Inventory | REAL | Total inventory stock |

### DimCountry
| Column | Type | Description |
|---|---|---|
| CountryID | INTEGER PK | Surrogate key |
| Country | TEXT | Country code |
| CountryGroup | TEXT | Country group |
| Cluster | TEXT | Cluster |
| Region | TEXT | Region |
| GlobalRegion | TEXT | Global region |

### DimPeriod
| Column | Type | Description |
|---|---|---|
| PeriodID | INTEGER PK | Surrogate key |
| Period | TEXT | Period in "YYYY P##" format |
| Year | INTEGER | Calendar year |
| Month | INTEGER | Calendar month |
| Quarter | TEXT | Quarter (Q1-Q4) |
| PeriodSort | INTEGER | Sort order (Year*12+Month) |

### DimItem
| Column | Type | Description |
|---|---|---|
| ItemID | INTEGER PK | Surrogate key |
| Item | TEXT | Item identifier |

### DimAsOfPeriod
| Column | Type | Description |
|---|---|---|
| AsOfPeriodID | INTEGER PK | Surrogate key |
| AsOfPeriod | TEXT | Snapshot period in "YYYY P##" format |
| Year | INTEGER | Calendar year |
| Month | INTEGER | Calendar month |
| SnapshotLabel | TEXT | Human-readable label |
| SnapshotRank | INTEGER | Chronological rank |

## Relationship Summary

| From | To | Type | Cardinality |
|---|---|---|---|
| FactForecast.Item | DimItem.Item | Many-to-One | 246K : 20K+ |
| FactForecast.Country | DimCountry.Country | Many-to-One | 246K : 4+ |
| FactForecast.Period | DimPeriod.Period | Many-to-One | 246K : 24+ |
| FactForecast.AsOfPeriod | DimAsOfPeriod.AsOfPeriod | Many-to-One | 246K : 9 |
| FactActuals.Item | DimItem.Item | Many-to-One | 500K : 20K+ |
| FactActuals.Country | DimCountry.Country | Many-to-One | 500K : 4+ |
| FactActuals.Period | DimPeriod.Period | Many-to-One | 500K : 24+ |
| FactEandO.Period | DimPeriod.Period | Many-to-One | Varies |
| FactEandO.Country | DimCountry.Country | Many-to-One | Varies |
| FactEandO.Type | DimType.Type | Many-to-One | Varies : 2 |
