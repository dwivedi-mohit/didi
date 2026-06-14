CREATE VIEW IF NOT EXISTS vw_predictions AS
SELECT
    fp.Item,
    fp.Country,
    fp.Period,
    fp.Model,
    fp.Predicted_Value,
    fp.Actual_Value,
    fp.Error,
    fp.Accuracy_Pct,
    fp.Prediction_Date,
    dp.PeriodSort,
    dc.CountryGroup,
    dc.Cluster,
    dc.Region,
    CASE
        WHEN fp.Accuracy_Pct >= 80 THEN 'High Accuracy'
        WHEN fp.Accuracy_Pct >= 50 THEN 'Medium Accuracy'
        ELSE 'Low Accuracy'
    END AS Accuracy_Bucket
FROM FactPrediction fp
LEFT JOIN DimPeriod dp ON fp.Period = dp.Period
LEFT JOIN DimCountry dc ON fp.Country = dc.Country;
