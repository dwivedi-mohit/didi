-- Performance Indexes
-- Run after data load

CREATE INDEX IF NOT EXISTS idx_forecast_composite
    ON FactForecast(Period, Item, Country);

CREATE INDEX IF NOT EXISTS idx_actuals_composite
    ON FactActuals(Period, Item, Country);

CREATE INDEX IF NOT EXISTS idx_eo_composite
    ON FactEandO(Period, Country, Type);

CREATE INDEX IF NOT EXISTS idx_eo_bu
    ON FactEandO(BusinessUnit, Brand);

CREATE INDEX IF NOT EXISTS idx_forecast_resultant
    ON FactForecast(Resultant_Revenue_Forecast);

ANALYZE;
