CREATE VIEW IF NOT EXISTS vw_siop_bias AS
SELECT
    ff.Period,
    ff.Item,
    ff.Country,
    ff.Resultant_Revenue_Forecast,
    ff.Lag0_Revenue_Forecast,
    ff.Lag1_Revenue_Forecast,
    fa.Actuals_Revenue_Qty,
    CASE
        WHEN fa.Actuals_Revenue_Qty > 0
        THEN (ff.Resultant_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty
        ELSE NULL
    END AS Resultant_Bias,
    CASE
        WHEN fa.Actuals_Revenue_Qty > 0
        THEN (ff.Lag0_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty
        ELSE NULL
    END AS Lag0_Bias,
    CASE
        WHEN fa.Actuals_Revenue_Qty > 0
        THEN (ff.Lag1_Revenue_Forecast - fa.Actuals_Revenue_Qty) / fa.Actuals_Revenue_Qty
        ELSE NULL
    END AS Lag1_Bias
FROM FactForecast ff
LEFT JOIN FactActuals fa
    ON ff.Period = fa.Period
    AND ff.Item = fa.Item
    AND ff.Country = fa.Country;
