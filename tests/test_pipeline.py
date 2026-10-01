import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.data.schemas import col
from config.settings import DATASETS
from src.data.preparation import pipeline


# Test pipeline processing and safe output handling.
class TestPipeline(unittest.TestCase):

    # Create temporary test data and output paths.
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)
        self.output_file = self.folder / "site_clean.csv"

        self.sample_data = pd.DataFrame({
            col("date"): ["2026-01-01"],
            col("country"): ["Germany"],
            col("device_category"): ["desktop"],
            col("impressions"): [100],
            col("clicks"): [10],
            col("ctr"): [0.1],
            col("position"): [5.0]
        })

        # Redirect the dataset output to the temporary test directory.
        self.output_patch = patch.dict(
            DATASETS,
            {
                "site": {
                    "raw_dir": self.folder,
                    "cleaned_path": self.output_file
                }
            }
        )

        # Replace the real data combiner with sample data.
        self.combine_patch = patch.object(
            pipeline,
            "combine_dataset_files",
            return_value=self.sample_data.copy()
        )

        self.addCleanup(self.temp_dir.cleanup)

        # Automatically restore patches after each test.
        self.output_patch.start()
        self.addCleanup(self.output_patch.stop)

        self.combine_patch.start()
        self.addCleanup(self.combine_patch.stop)

    # Check that processing without saving creates no output file.
    def test_process_without_saving(self):
        result = pipeline.run_dataset_pipeline(
            "site",
            save=False
        )

        self.assertEqual(len(result), 1)
        self.assertFalse(self.output_file.exists())

    # Check that saving creates the expected CSV file.
    def test_save_new_file(self):
        pipeline.run_dataset_pipeline(
            "site",
            save=True
        )

        self.assertTrue(self.output_file.exists())

        saved_data = pd.read_csv(self.output_file)

        self.assertEqual(len(saved_data), 1)
        self.assertEqual(saved_data[col("clicks")].iloc[0], 10)

    # Check that existing files cannot be overwritten by default.
    def test_prevent_overwrite(self):
        self.output_file.write_text(
            "original content",
            encoding="utf-8"
        )

        with self.assertRaises(FileExistsError):
            pipeline.run_dataset_pipeline(
                "site",
                save=True
            )

        self.assertEqual(
            self.output_file.read_text(encoding="utf-8"),
            "original content"
        )

    # Check that explicit overwrite replaces an existing file.
    def test_explicit_overwrite(self):
        self.output_file.write_text(
            "original content",
            encoding="utf-8"
        )

        pipeline.run_dataset_pipeline(
            "site",
            save=True,
            overwrite=True
        )

        saved_data = pd.read_csv(self.output_file)

        self.assertEqual(len(saved_data), 1)
        self.assertEqual(saved_data[col("impressions")].iloc[0], 100)

    # Check that unknown dataset types are rejected.
    def test_unknown_dataset(self):
        with self.assertRaisesRegex(
            ValueError,
            "Unknown dataset type"
        ):
            pipeline.run_dataset_pipeline("unknown")


if __name__ == "__main__":
    unittest.main()