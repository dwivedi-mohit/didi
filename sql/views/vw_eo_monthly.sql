CREATE VIEW IF NOT EXISTS vw_eo_monthly AS
SELECT
    dp.Period,
    dp.Year,
    dp.Month,
    dc.Country,
    dc.Region,
    dc.Cluster,
    fe.Type,
    SUM(fe.Excess_Qty) AS Total_Excess_Qty,
    SUM(fe.EandO_USD) AS Total_EandO_USD,
    SUM(fe.EandO_Qty) AS Total_EandO_Qty,
    COUNT(DISTINCT fe.BusinessUnit) AS BusinessUnit_Count
FROM FactEandO fe
JOIN DimPeriod dp ON fe.Period = dp.Period
JOIN DimCountry dc ON fe.Country = dc.Country
GROUP BY dp.Period, dp.Year, dp.Month, dc.Country, dc.Region, dc.Cluster, fe.Type;
