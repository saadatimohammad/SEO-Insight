import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.data.schemas import col
from config.settings import DATASETS
from src.data.preparation.loader import load_clean_data
from src.data.preparation.data_cleaning import process_dataset


# Test the processing and validation of GSC datasets.
class TestProcessing(unittest.TestCase):

    # Create a sample valid site dataset.
    def setUp(self):
        self.site = pd.DataFrame({
            "Date": ["2026-09-01", "2026-09-02"],
            "Country": ["Germany", None],
            "Device Category": ["desktop", "mobile"],
            "Impressions": [100, 200],
            "Clicks": [10, 30],
            "Site CTR": [0.10, 0.15],
            "Average Position": [5.2, 8.4],
        })

    # Check successful processing of valid data.
    def test_valid_data(self):
        result = process_dataset(self.site, "site")
        self.assertEqual(len(result), 2)
        self.assertIn(col("ctr"), result.columns)
        self.assertIn(col("position"), result.columns)
        self.assertEqual(result.loc[1, col("country")], "Unknown")
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(result[col("date")]))

    # Check detection of missing required columns.
    def test_missing_column(self):
        data = self.site.drop(columns=["Clicks"])
        with self.assertRaises(ValueError):
            process_dataset(data, "site")

    # Check detection of invalid dates.
    def test_invalid_date(self):
        data = self.site.copy()
        data.loc[0, "Date"] = "invalid-date"
        with self.assertRaises(ValueError):
            process_dataset(data, "site")

    # Check detection of invalid numeric metrics.
    def test_invalid_metrics(self):
        data = self.site.copy()
        data.loc[0, "Clicks"] = 150
        with self.assertRaises(ValueError):
            process_dataset(data, "site")

    # Check detection of duplicate records.
    def test_duplicate_records(self):
        data = pd.concat([self.site, self.site.iloc[[0]]], ignore_index=True)
        with self.assertRaises(ValueError):
            process_dataset(data, "site")

    # Check loading and processing all three datasets using isolated CSV fixtures.
    def test_real_datasets(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            paths = {name: folder / f"{name}_clean.csv" for name in ("site", "pages", "queries")}
            common = {col("date"): ["2026-09-01"], col("impressions"): [100], col("clicks"): [10], col("ctr"): [0.1], col("position"): [5.0]}
            frames = {
                "site": pd.DataFrame({**common, col("country"): ["DE"], col("device_category"): ["mobile"]}),
                "pages": pd.DataFrame({**common, col("landing_page"): ["/example"]}),
                "queries": pd.DataFrame({**common, col("query"): ["example"], col("country"): ["DE"], col("device_category"): ["mobile"]}),
            }
            for name, frame in frames.items():
                frame.to_csv(paths[name], index=False)
            registry = {name: {**DATASETS[name], "cleaned_path": paths[name]} for name in paths}
            with patch.dict(DATASETS, registry):
                site, pages, queries = load_clean_data()
                for name, frame in zip(("site", "pages", "queries"), (site, pages, queries)):
                    with self.subTest(dataset=name):
                        result = process_dataset(frame, name)
                        self.assertEqual(len(result), 1)
                        self.assertFalse(result.empty)


if __name__ == "__main__":
    unittest.main()
