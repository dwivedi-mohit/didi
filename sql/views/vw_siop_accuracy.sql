CREATE VIEW IF NOT EXISTS vw_siop_accuracy AS
SELECT
    ff.Period,
    ff.Item,
    ff.Country,
    ff.PeriodOffset,
    ff.Resultant_Revenue_Forecast,
    ff.Lag0_Revenue_Forecast,
    ff.Lag1_Revenue_Forecast,
    fa.Actuals_Revenue_Qty,
    CASE
        WHEN fa.Actuals_Revenue_Qty > 0
        THEN 1 - ABS(ff.Resultant_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty
        ELSE NULL
    END AS Resultant_Accuracy,
    CASE
        WHEN fa.Actuals_Revenue_Qty > 0
        THEN 1 - ABS(ff.Lag0_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty
        ELSE NULL
    END AS Lag0_Accuracy,
    CASE
        WHEN fa.Actuals_Revenue_Qty > 0
        THEN 1 - ABS(ff.Lag1_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty
        ELSE NULL
    END AS Lag1_Accuracy
FROM FactForecast ff
LEFT JOIN FactActuals fa
    ON ff.Period = fa.Period
    AND ff.Item = fa.Item
    AND ff.Country = fa.Country;
