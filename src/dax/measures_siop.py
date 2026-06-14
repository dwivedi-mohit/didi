MEASURES_SIOP = {
    "Forecast Accuracy %": """
1 - ABS([Lags Qty] - [Actuals Qty]) / [Actuals Qty]
""",
    "Forecast Bias %": """
([Lags Qty] - [Sales Actuals Qty]) / [Sales Actuals Qty]
""",
}
