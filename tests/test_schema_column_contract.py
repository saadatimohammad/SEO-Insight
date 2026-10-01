import pandas as pd
import pytest

from src.data.schemas import col
from src.data.preparation.data_cleaning import process_dataset, separate_invalid_numeric_records
from src.data.validation.structure_validation import ChunkDuplicateValidator
from src.analysis.seo_performance.metrics import aggregate_metrics


# Check that legacy source labels normalize to the new canonical schema.
@pytest.mark.parametrize("dataset_type,ctr_name", [("site", "Site CTR"), ("pages", "URL CTR"), ("queries", "Site CTR")])
def test_column_normalization(dataset_type, ctr_name):
    data = {"Date": ["2026-09-01"], "Impressions": [100], "Clicks": [10], ctr_name: [0.1], "Average Position": [5.0]}
    if dataset_type == "site":
        data.update({"Country": ["DE"], "Device Category": ["mobile"]})
    elif dataset_type == "pages":
        data["Landing Page"] = ["/example"]
    else:
        data.update({"Query": ["example"], "Country": ["DE"], "Device Category": ["mobile"]})
    result = process_dataset(pd.DataFrame(data), dataset_type)
    assert col("ctr") in result.columns
    assert col("position") in result.columns
    assert "ctr" not in result.columns
    assert "average_position" not in result.columns


# Check that rejected numeric rows retain their original values.
def test_invalid_numeric_rejection():
    data = pd.DataFrame({col("impressions"): [100, 100], col("clicks"): [10, 110], col("ctr"): [0.1, 0.2], col("position"): [5.0, 6.0]})
    accepted, rejected = separate_invalid_numeric_records(data)
    assert len(accepted) == 1
    assert len(rejected) == 1
    assert rejected.iloc[0][col("clicks")] == 110


# Check that chunk-level duplicate detection still works.
def test_chunk_duplicates():
    data = pd.DataFrame({col("date"): pd.to_datetime(["2026-09-01"]), col("country"): ["DE"], col("device_category"): ["mobile"], col("impressions"): [100], col("clicks"): [10], col("ctr"): [0.1], col("position"): [5.0]})
    with ChunkDuplicateValidator("site") as validator:
        valid, rejected = validator.separate_duplicates(data)
        assert len(valid) == 1 and rejected.empty
        valid, rejected = validator.separate_duplicates(data)
        assert valid.empty and len(rejected) == 1


# Check that SEO aggregation reads the canonical metric names.
def test_analysis_metric_names():
    data = pd.DataFrame({col("impressions"): [100, 300], col("clicks"): [10, 60], col("ctr"): [0.1, 0.2], col("position"): [2.0, 6.0]})
    result = aggregate_metrics(data, []).iloc[0]
    assert result[col("ctr")] == pytest.approx(0.175)
    assert result[col("position")] == pytest.approx(5.0)
