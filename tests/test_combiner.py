import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from config.settings import DATASETS
from src.data.preparation.combiner import (
    find_dataset_files,
    combine_dataset_files
)


# Test discovering and combining multiple dataset files.
class TestCombiner(unittest.TestCase):

    # Create an isolated temporary folder for each test.
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        self.folder_patch = patch.dict(
            DATASETS,
            {
                "queries": {
                    "raw_dir": self.folder,
                    "cleaned_path": self.folder / "queries_clean.csv"
                }
            }
        )

        self.folder_patch.start()

    # Remove temporary files and restore configuration.
    def tearDown(self):
        self.folder_patch.stop()
        self.temp_dir.cleanup()

    # Test discovering supported files without depending on filenames.
    def test_find_files(self):
        (self.folder / "part_1.csv").write_text(
            "query,clicks\nexample,10\n",
            encoding="utf-8"
        )

        (self.folder / "notes.txt").write_text(
            "Not a dataset",
            encoding="utf-8"
        )

        files = find_dataset_files("queries")

        self.assertEqual(len(files), 1)
        self.assertEqual(files[0].name, "part_1.csv")

    # Test combining rows from multiple files.
    def test_combine_multiple_files(self):
        pd.DataFrame({
            "Query": ["keyword_a"],
            "Clicks": [10]
        }).to_csv(
            self.folder / "first.csv",
            index=False
        )

        pd.DataFrame({
            "Clicks": [20],
            "Query": ["keyword_b"]
        }).to_csv(
            self.folder / "second.csv",
            index=False
        )

        result = combine_dataset_files("queries")

        self.assertEqual(len(result), 2)
        self.assertEqual(result["clicks"].sum(), 30)

        self.assertEqual(
            result["query"].tolist(),
            ["keyword_a", "keyword_b"]
        )

    # Test rejecting files with incompatible columns.
    def test_inconsistent_columns(self):
        pd.DataFrame({
            "Query": ["keyword_a"],
            "Clicks": [10]
        }).to_csv(
            self.folder / "first.csv",
            index=False
        )

        pd.DataFrame({
            "Query": ["keyword_b"],
            "Impressions": [100]
        }).to_csv(
            self.folder / "second.csv",
            index=False
        )

        with self.assertRaisesRegex(
            ValueError,
            "Inconsistent columns"
        ):
            combine_dataset_files("queries")

    # Test reporting an error when the folder has no supported files.
    def test_empty_folder(self):
        with self.assertRaisesRegex(
            ValueError,
            "No Excel or CSV files"
        ):
            find_dataset_files("queries")

    # Test rejecting an unknown dataset type.
    def test_unknown_dataset(self):
        with self.assertRaisesRegex(
            ValueError,
            "Unknown dataset type"
        ):
            find_dataset_files("unknown")


if __name__ == "__main__":
    unittest.main()