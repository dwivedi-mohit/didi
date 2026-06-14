import pandas as pd

from src.transform.eo.aggregator import EOAggregator
from src.transform.eo.classifier import EOClassifier
from src.transform.eo.consolidator import EOConsolidator


class TestEOConsolidator:
    def test_consolidate_two_sheets(self, sample_eo_sheets):
        consolidator = EOConsolidator()
        result = consolidator.transform(sample_eo_sheets)
        assert len(result) == 3
        assert "EntityCode" in result.columns
        assert result["EntityCode"].iloc[0] == "US"
        assert result["EntityCode"].iloc[2] == "UK"

    def test_consolidate_empty(self):
        consolidator = EOConsolidator()
        result = consolidator.transform({})
        assert len(result) == 0

    def test_consolidate_with_code_filter(self, sample_eo_sheets):
        consolidator = EOConsolidator(entity_codes=["US"])
        result = consolidator.transform(sample_eo_sheets)
        assert len(result) == 2
        assert (result["EntityCode"] == "US").all()


class TestEOClassifier:
    def test_split_excess_obsolete(self, sample_eo_sheets):
        df = sample_eo_sheets["US"]
        classifier = EOClassifier()
        result = classifier.transform(df)
        assert len(result) == 4
        assert (result["Type"] == "Excess").sum() == 2
        assert (result["Type"] == "Obsolete").sum() == 2
        assert "EandO_Qty" in result.columns

    def test_no_excess_column(self):
        df = pd.DataFrame({"Item": ["A"], "Revenue": [100]})
        classifier = EOClassifier()
        result = classifier.transform(df)
        assert len(result) == 1


class TestEOAggregator:
    def test_aggregate_by_type(self, sample_eo_sheets):
        df = sample_eo_sheets["US"]
        classifier = EOClassifier()
        classified = classifier.transform(df)
        aggregator = EOAggregator(group_by=["Period", "Type"])
        result = aggregator.transform(classified)
        assert len(result) == 2
        assert set(result["Type"].unique()) == {"Excess", "Obsolete"}

    def test_empty_dataframe(self):
        df = pd.DataFrame()
        aggregator = EOAggregator()
        result = aggregator.transform(df)
        assert len(result) == 0
