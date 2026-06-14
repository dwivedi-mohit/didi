"""Prefect flow for E&O-only pipeline."""

try:
    from prefect import flow, task

    @task
    def eo_transform_task(raw_data: dict) -> object:
        import pandas as pd

        from src.transform.eo.consolidator import EOConsolidator
        from src.transform.eo.classifier import EOClassifier
        from src.transform.eo.aggregator import EOAggregator

        consolidated = EOConsolidator().transform(raw_data)
        classified = EOClassifier().transform(consolidated)
        aggregated = EOAggregator().transform(classified)
        return aggregated

    @task
    def eo_load_task(df, config: dict) -> None:
        from src.load.sqlite_writer import SQLiteWriter
        writer = SQLiteWriter(config["database"]["path"])
        writer.write_fact("FactEandO", df)

    @flow(name="E&O Pipeline")
    def eo_flow(raw_data: dict, config: dict) -> bool:
        result = eo_transform_task(raw_data)
        eo_load_task(result, config)
        return True

except ImportError:
    pass
