-- SIOP & E&O Reporting Star Schema
-- Database: SQLite

-- Dimension: Country
CREATE TABLE IF NOT EXISTS DimCountry (
    CountryID INTEGER PRIMARY KEY,
    Country TEXT NOT NULL,
    CountryGroup TEXT,
    Cluster TEXT,
    Region TEXT,
    GlobalRegion TEXT,
    UNIQUE(Country)
);

-- Dimension: Period
CREATE TABLE IF NOT EXISTS DimPeriod (
    PeriodID INTEGER PRIMARY KEY,
    Period TEXT NOT NULL UNIQUE,
    Year INTEGER NOT NULL,
    Month INTEGER NOT NULL,
    Quarter TEXT,
    PeriodSort INTEGER
);

-- Dimension: Item
CREATE TABLE IF NOT EXISTS DimItem (
    ItemID INTEGER PRIMARY KEY,
    Item TEXT NOT NULL UNIQUE
);

-- Dimension: As Of Period (Snapshot)
CREATE TABLE IF NOT EXISTS DimAsOfPeriod (
    AsOfPeriodID INTEGER PRIMARY KEY,
    AsOfPeriod TEXT NOT NULL UNIQUE,
    Year INTEGER,
    Month INTEGER,
    SnapshotLabel TEXT,
    SnapshotRank INTEGER
);

-- Fact: Forecast (after Lag pivot)
CREATE TABLE IF NOT EXISTS FactForecast (
    ForecastID INTEGER PRIMARY KEY AUTOINCREMENT,
    Item TEXT NOT NULL,
    Country TEXT NOT NULL,
    Period TEXT NOT NULL,
    AsOfPeriod TEXT,
    PeriodOffset INTEGER,
    Resultant_Revenue_Forecast REAL DEFAULT 0,
    Resultant_Non_Revenue_Forecast REAL DEFAULT 0,
    Resultant_CAPEX_Forecast REAL DEFAULT 0,
    Lag0_Revenue_Forecast REAL DEFAULT 0,
    Lag0_Non_Revenue_Forecast REAL DEFAULT 0,
    Lag0_CAPEX_Forecast REAL DEFAULT 0,
    Lag1_Revenue_Forecast REAL DEFAULT 0,
    Lag1_Non_Revenue_Forecast REAL DEFAULT 0,
    Lag1_CAPEX_Forecast REAL DEFAULT 0,
    FOREIGN KEY (Item) REFERENCES DimItem(Item),
    FOREIGN KEY (Country) REFERENCES DimCountry(Country),
    FOREIGN KEY (Period) REFERENCES DimPeriod(Period)
);

-- Fact: Actuals
CREATE TABLE IF NOT EXISTS FactActuals (
    ActualID INTEGER PRIMARY KEY AUTOINCREMENT,
    Item TEXT NOT NULL,
    Country TEXT NOT NULL,
    Period TEXT NOT NULL,
    Actuals_Revenue_Qty INTEGER DEFAULT 0,
    Actuals_NonRevenue_Qty INTEGER DEFAULT 0,
    Actuals_Capex_Qty INTEGER DEFAULT 0,
    FOREIGN KEY (Item) REFERENCES DimItem(Item),
    FOREIGN KEY (Country) REFERENCES DimCountry(Country),
    FOREIGN KEY (Period) REFERENCES DimPeriod(Period)
);

-- Fact: E&O
CREATE TABLE IF NOT EXISTS FactEandO (
    EandOID INTEGER PRIMARY KEY AUTOINCREMENT,
    Period TEXT NOT NULL,
    Country TEXT,
    BusinessUnit TEXT,
    Brand TEXT,
    Type TEXT CHECK(Type IN ('Excess', 'Obsolete')),
    Excess_Qty REAL DEFAULT 0,
    Obsolete_Qty REAL DEFAULT 0,
    EandO_Qty REAL DEFAULT 0,
    EandO_USD REAL DEFAULT 0,
    Total_Inventory REAL DEFAULT 0,
    FOREIGN KEY (Period) REFERENCES DimPeriod(Period),
    FOREIGN KEY (Country) REFERENCES DimCountry(Country)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_forecast_period ON FactForecast(Period);
CREATE INDEX IF NOT EXISTS idx_forecast_item ON FactForecast(Item);
CREATE INDEX IF NOT EXISTS idx_forecast_country ON FactForecast(Country);
CREATE INDEX IF NOT EXISTS idx_actuals_lookup ON FactActuals(Period, Item, Country);
CREATE INDEX IF NOT EXISTS idx_eo_period ON FactEandO(Period);
CREATE INDEX IF NOT EXISTS idx_eo_country ON FactEandO(Country);
CREATE INDEX IF NOT EXISTS idx_dim_period_sort ON DimPeriod(PeriodSort);
