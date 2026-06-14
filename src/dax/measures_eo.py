MEASURES_EO = {
    "Total Excess Qty": "SUM(FactEandO[Excess_Qty])",
    "Total E&O USD": "SUM(FactEandO[EandO_USD])",
    "E&O Growth": "[Total E&O USD] - [Previous Month E&O]",
    "E&O % of Inventory": "DIVIDE(SUM(FactEandO[Excess_Qty]), SUM(FactEandO[Total_Inventory]), 0)",
}
