from typing import Dict, List


class DAXGenerator:
    def generate_eo_measures(self) -> Dict[str, str]:
        return {
            "Total Excess Qty": """
Total Excess Qty = SUM(FactEandO[Excess_Qty])
""",
            "Total E&O USD": """
Total E&O USD = SUM(FactEandO[EandO_USD])
""",
            "Previous Month E&O": """
Previous Month E&O =
CALCULATE(
    [Total E&O USD],
    PREVIOUSMONTH(DimPeriod[Date])
)
""",
            "E&O Growth": """
E&O Growth = [Total E&O USD] - [Previous Month E&O]
""",
            "E&O Growth %": """
E&O Growth % =
DIVIDE([E&O Growth], [Previous Month E&O], 0)
""",
            "E&O % of Inventory": """
E&O % of Inventory =
DIVIDE(
    SUM(FactEandO[Excess_Qty]),
    SUM(FactEandO[Total_Inventory]),
    0
)
""",
        }

    def generate_siop_measures(self) -> Dict[str, str]:
        return {
            "Resultant Revenue Forecast": """
Resultant Revenue Forecast =
CALCULATE(
    SUM(FactForecast[Resultant_Revenue_Forecast]),
    FactForecast[LagType] = "Resultant"
)
""",
            "Lag0 Revenue Forecast": """
Lag0 Revenue Forecast =
CALCULATE(
    SUM(FactForecast[Lag0_Revenue_Forecast]),
    FactForecast[LagType] = "Lag0"
)
""",
            "Lag1 Revenue Forecast": """
Lag1 Revenue Forecast =
CALCULATE(
    SUM(FactForecast[Lag1_Revenue_Forecast]),
    FactForecast[LagType] = "Lag1"
)
""",
            "Forecast Accuracy %": """
Forecast Accuracy % =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
VAR LagsQty =
    SWITCH(SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_Revenue_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_Revenue_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_Revenue_Forecast]),
        SUM(FactForecast[Resultant_Revenue_Forecast])
    )
VAR ActualsQty =
    SUM(FactActuals[Actuals___Revenue_Qty])
RETURN
    1 - ABS(LagsQty - ActualsQty) / ActualsQty
""",
            "Forecast Bias %": """
Forecast Bias % =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
VAR LagsQty =
    SWITCH(SelectedLag,
        "Resultant", SUM(FactForecast[Resultant_Revenue_Forecast]),
        "Lag 0", SUM(FactForecast[Lag0_Revenue_Forecast]),
        "Lag 1", SUM(FactForecast[Lag1_Revenue_Forecast]),
        SUM(FactForecast[Resultant_Revenue_Forecast])
    )
VAR ActualsQty =
    SUM(FactActuals[Actuals___Revenue_Qty])
RETURN
    DIVIDE(LagsQty - ActualsQty, ActualsQty, 0)
""",
            "Dynamic Lag Measure (Revenue)": """
Dynamic Lag Revenue =
VAR SelectedLag =
    SELECTEDVALUE('Lag Selection'[Lag])
RETURN
    SWITCH(SelectedLag,
        "Resultant", [Resultant Revenue Forecast],
        "Lag 0", [Lag0 Revenue Forecast],
        "Lag 1", [Lag1 Revenue Forecast],
        [Resultant Revenue Forecast]
    )
""",
        }

    def generate_all(self) -> Dict[str, Dict[str, str]]:
        return {
            "E&O": self.generate_eo_measures(),
            "SIOP": self.generate_siop_measures(),
        }
