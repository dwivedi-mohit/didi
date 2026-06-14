# Power BI Reports

## Prerequisites
1. Install Power BI Desktop (latest version)
2. Install SQLite ODBC driver or use Power BI's built-in SQLite connector
3. Run the ETL pipeline to generate `data/warehouse/siop_warehouse.db`

## Connecting to Data
1. Open Power BI Desktop
2. Get Data → ODBC → Select SQLite3 datasource
3. Point to `data/warehouse/siop_warehouse.db`
4. Load the dimension and fact tables

## Report Structure

### E&O Dashboard
- Page 1: Executive Overview (KPI cards, trend line, map)
- Page 2: Drill-Down Analysis (hierarchy: Region → Cluster → Country)
- Page 3: Product View (BU → Segment → Brand)
- Page 4: Excess vs Obsolete comparison

### SIOP Dashboard
- Page 1: Executive Summary (Revenue, Non-Revenue, CAPEX charts by Country)
- Page 2: Forecast Accuracy Analysis (with Lag Selection filter)
- Page 3: Forecast Bias Analysis
- Page 4: Drill-through to Item-level detail

## Key Features
- **Lag Selection Slicer**: Toggle between Resultant, Lag 0, Lag 1
- **Dynamic switching**: All measures update based on selected lag
- **Hierarchy drill-down**: Region → Cluster → Country
- **Cross-filtering**: All visuals respond to slicer selections
