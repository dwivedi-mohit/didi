-- Migration 002: Additional performance indexes
-- Date: June 2026

CREATE INDEX IF NOT EXISTS idx_forecast_aso
    ON FactForecast(AsOfPeriod);

CREATE INDEX IF NOT EXISTS idx_actuals_period
    ON FactActuals(Period);

CREATE INDEX IF NOT EXISTS idx_eo_type_period
    ON FactEandO(Type, Period);

ANALYZE;
