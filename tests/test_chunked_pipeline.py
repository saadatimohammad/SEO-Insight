
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.data.schemas import col
from config.settings import DATASETS
from src.data.preparation import pipeline
from src.data.preparation.pipeline import run_chunked_pipeline


# Test chunked processing across CSV and Excel files.
class TestChunkedPipeline(unittest.TestCase):

    # Create isolated input, output, and report folders.
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        self.raw_folder = self.folder / "raw"
        self.raw_folder.mkdir()

        self.output_file = self.folder / "site_clean.csv"

        self.rejected_file = (
            self.folder / "reports" / "rejected"
            / "site_rejected.csv"
        )

        self.dataset_patch = patch.dict(
            DATASETS,
            {
                "site": {
                    "raw_dir": self.raw_folder,
                    "cleaned_path": self.output_file
                }
            }
        )

        self.project_root_patch = patch.object(
            pipeline,
            "PROJECT_ROOT",
            self.folder
        )

        self.dataset_patch.start()
        self.project_root_patch.start()

    # Restore configuration and remove temporary files.
    def tearDown(self):
        self.project_root_patch.stop()
        self.dataset_patch.stop()
        self.temp_dir.cleanup()

    # Create valid sample records for the site dataset.
    def make_data(self, dates):
        return pd.DataFrame({
            "Date": dates,
            "Country": ["Germany"] * len(dates),
            "Device Category": ["desktop"] * len(dates),
            "Impressions": [100] * len(dates),
            "Clicks": [10] * len(dates),
            "Site CTR": [0.1] * len(dates),
            "Average Position": [5.0] * len(dates)
        })

    # Write sample records to a CSV file.
    def write_file(self, filename, dates):
        self.make_data(dates).to_csv(
            self.raw_folder / filename,
            index=False
        )

    # Write sample records to an Excel file.
    def write_excel_file(self, filename, dates):
        self.make_data(dates).to_excel(
            self.raw_folder / filename,
            index=False
        )

    # Check that multiple files and chunks are processed correctly.
    def test_multiple_files_and_chunks(self):
        self.write_file(
            "first.csv",
            ["2026-01-01", "2026-01-02", "2026-01-03"]
        )

        self.write_file(
            "second.csv",
            ["2026-01-04", "2026-01-05"]
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=False
        )

        self.assertEqual(result["files"], 2)
        self.assertEqual(result["raw_rows"], 5)
        self.assertEqual(result["validated_rows"], 5)
        self.assertEqual(result["rejected_rows"], 0)
        self.assertEqual(result["duplicate_keys"], 0)
        self.assertFalse(self.output_file.exists())
        self.assertFalse(self.rejected_file.exists())

    # Check that duplicates across files are separated without stopping.
    def test_duplicate_across_chunks(self):
        self.write_file(
            "first.csv",
            ["2026-01-01", "2026-01-02"]
        )

        self.write_file(
            "second.csv",
            ["2026-01-02"]
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=1,
            save=True
        )

        cleaned = pd.read_csv(self.output_file)
        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(result["raw_rows"], 3)
        self.assertEqual(result["validated_rows"], 2)
        self.assertEqual(result["rejected_rows"], 1)
        self.assertEqual(result["duplicate_keys"], 1)

        self.assertEqual(len(cleaned), 2)
        self.assertEqual(len(rejected), 1)

        self.assertEqual(
            rejected.iloc[0]["rejection_reason"],
            "Duplicate key"
        )

        self.assertEqual(
            rejected.iloc[0]["source_file"],
            "second.csv"
        )

        self.assertEqual(
            len(cleaned) + len(rejected),
            3
        )

    # Check that successful processing saves all validated rows.
    def test_save_output(self):
        self.write_file(
            "first.csv",
            ["2026-01-01", "2026-01-02", "2026-01-03"]
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=True
        )

        saved = pd.read_csv(self.output_file)

        self.assertEqual(len(saved), 3)
        self.assertEqual(result["validated_rows"], 3)
        self.assertTrue(result["saved"])

    # Check that an existing output cannot be overwritten by default.
    def test_prevent_overwrite(self):
        self.write_file(
            "first.csv",
            ["2026-01-01"]
        )

        self.output_file.write_text(
            "original content",
            encoding="utf-8"
        )

        with self.assertRaises(FileExistsError):
            run_chunked_pipeline(
                "site",
                save=True
            )

        self.assertEqual(
            self.output_file.read_text(encoding="utf-8"),
            "original content"
        )

    # Check that structural errors preserve existing validated output.
    def test_preserve_output_after_error(self):
        self.write_file(
            "first.csv",
            ["2026-01-01"]
        )

        invalid = self.make_data([
            "2026-01-02"
        ])

        invalid = invalid.drop(columns=["Clicks"])

        invalid.to_csv(
            self.raw_folder / "second.csv",
            index=False
        )

        self.output_file.write_text(
            "original content",
            encoding="utf-8"
        )

        with self.assertRaisesRegex(
            ValueError,
            "Missing required columns"
        ):
            run_chunked_pipeline(
                "site",
                chunk_size=1,
                save=True,
                overwrite=True
            )

        self.assertEqual(
            self.output_file.read_text(encoding="utf-8"),
            "original content"
        )

        self.assertEqual(
            list(self.folder.glob(".site_*.csv")),
            []
        )

    # Check that valid Excel files are processed successfully.
    def test_accept_excel(self):
        self.write_excel_file(
            "sample.xlsx",
            ["2026-01-01", "2026-01-02", "2026-01-03"]
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=False
        )

        self.assertEqual(result["files"], 1)
        self.assertEqual(result["raw_rows"], 3)
        self.assertEqual(result["validated_rows"], 3)

    # Check that CSV and Excel files can be processed together.
    def test_mixed_csv_excel(self):
        self.write_file(
            "first.csv",
            ["2026-01-01", "2026-01-02"]
        )

        self.write_excel_file(
            "second.xlsx",
            ["2026-01-03", "2026-01-04"]
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=1,
            save=True
        )

        saved = pd.read_csv(self.output_file)

        self.assertEqual(result["files"], 2)
        self.assertEqual(result["validated_rows"], 4)
        self.assertEqual(len(saved), 4)

    # Check that invalid chunk sizes are rejected.
    def test_invalid_chunk_size(self):
        with self.assertRaisesRegex(
            ValueError,
            "chunk_size must be a positive integer"
        ):
            run_chunked_pipeline(
                "site",
                chunk_size=0
            )

    # Check that invalid dates and numeric values are rejected together.
    def test_reject_invalid_dates_and_numeric_values(self):
        df = self.make_data([
            "2026-01-01",
            "invalid-date",
            "2026-01-03",
            "2026-01-04",
            "2026-01-05",
            "2026-01-06",
            "2026-01-07",
            "2026-01-08",
            "2026-01-09",
            "2026-01-10"
        ])

        # Allow mixed numeric and text values in the test dataset.
        df["Impressions"] = df["Impressions"].astype(object)

        df.loc[2, "Clicks"] = -5
        df.loc[3, "Impressions"] = "abc"
        df.loc[4, "Site CTR"] = 1.5

        df.to_csv(
            self.raw_folder / "mixed.csv",
            index=False
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=3,
            save=True
        )

        cleaned = pd.read_csv(self.output_file)
        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(result["raw_rows"], 10)
        self.assertEqual(result["validated_rows"], 6)
        self.assertEqual(result["rejected_rows"], 4)
        self.assertEqual(result["invalid_dates"], 1)
        self.assertEqual(result["invalid_numeric_records"], 3)
        self.assertEqual(result["duplicate_keys"], 0)

        self.assertEqual(len(cleaned), 6)
        self.assertEqual(len(rejected), 4)
        self.assertEqual(len(cleaned) + len(rejected), 10)

    # Check that rejected records include reasons and source filenames.
    def test_rejected_records_contain_source_and_reason(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-02",
            "2026-01-03"
        ])

        df.loc[1, "Date"] = "invalid-date"
        df.loc[2, "Clicks"] = -10

        df.to_csv(
            self.raw_folder / "source.csv",
            index=False
        )

        run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=False
        )

        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(len(rejected), 2)

        self.assertTrue(
            (rejected["source_file"] == "source.csv").all()
        )

        reasons = rejected["rejection_reason"].tolist()

        self.assertTrue(
            any(
                "Invalid or missing date" in reason
                for reason in reasons
            )
        )

        self.assertTrue(
            any(
                "Negative clicks" in reason
                for reason in reasons
            )
        )

        self.assertFalse(self.output_file.exists())

    # Check that chunks containing only invalid records are handled.
    def test_all_invalid_chunk(self):
        df = self.make_data([
            "invalid-date",
            "2026-01-02",
            "2026-01-03"
        ])

        df.loc[1, "Clicks"] = -5
        df.loc[2, "Impressions"] = -10

        df.to_csv(
            self.raw_folder / "invalid.csv",
            index=False
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=False
        )

        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(result["raw_rows"], 3)
        self.assertEqual(result["validated_rows"], 0)
        self.assertEqual(result["rejected_rows"], 3)
        self.assertEqual(result["duplicate_keys"], 0)
        self.assertEqual(len(rejected), 3)

    # Check that an outdated rejection file is removed after a clean run.
    def test_remove_outdated_rejected_file(self):
        self.write_file(
            "valid.csv",
            ["2026-01-01", "2026-01-02"]
        )

        self.rejected_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.rejected_file.write_text(
            "outdated content",
            encoding="utf-8"
        )

        result = run_chunked_pipeline(
            "site",
            save=False
        )

        self.assertEqual(result["rejected_rows"], 0)
        self.assertFalse(self.rejected_file.exists())

    # Check that failed validation preserves existing rejected output.
    def test_failed_validation_preserves_rejected_output(self):
        df = self.make_data([
            "invalid-date",
            "2026-01-02"
        ])

        df.to_csv(
            self.raw_folder / "first.csv",
            index=False
        )

        invalid = self.make_data([
            "2026-01-03"
        ])

        invalid = invalid.drop(columns=["Clicks"])

        invalid.to_csv(
            self.raw_folder / "second.csv",
            index=False
        )

        self.rejected_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.rejected_file.write_text(
            "previous rejected records",
            encoding="utf-8"
        )

        with self.assertRaisesRegex(
            ValueError,
            "Missing required columns"
        ):
            run_chunked_pipeline(
                "site",
                chunk_size=1,
                save=False
            )

        self.assertEqual(
            self.rejected_file.read_text(encoding="utf-8"),
            "previous rejected records"
        )

        self.assertEqual(
            list(
                self.rejected_file.parent.glob(
                    ".site_rejected_*.csv"
                )
            ),
            []
        )

    # Check that duplicate keys within one file are quarantined.
    def test_duplicates_within_file(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-01",
            "2026-01-02"
        ])

        df.loc[0, "Clicks"] = 10
        df.loc[1, "Clicks"] = 20

        df.to_csv(
            self.raw_folder / "duplicates.csv",
            index=False
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=True
        )

        cleaned = pd.read_csv(self.output_file)
        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(result["raw_rows"], 3)
        self.assertEqual(result["validated_rows"], 2)
        self.assertEqual(result["rejected_rows"], 1)
        self.assertEqual(result["duplicate_keys"], 1)

        self.assertEqual(cleaned.iloc[0][col("clicks")], 10)
        self.assertEqual(rejected.iloc[0][col("clicks")], 20)

        self.assertEqual(
            rejected.iloc[0]["rejection_reason"],
            "Duplicate key"
        )

    # Check that invalid and duplicate records share one rejection file.
    def test_combined_rejection_categories(self):
        df = self.make_data([
            "2026-01-01",
            "invalid-date",
            "2026-01-03",
            "2026-01-01",
            "2026-01-05"
        ])

        df.loc[2, "Clicks"] = -5

        df.to_csv(
            self.raw_folder / "combined.csv",
            index=False
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=2,
            save=True
        )

        cleaned = pd.read_csv(self.output_file)
        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(result["raw_rows"], 5)
        self.assertEqual(result["validated_rows"], 2)
        self.assertEqual(result["rejected_rows"], 3)

        self.assertEqual(result["invalid_dates"], 1)
        self.assertEqual(result["invalid_numeric_records"], 1)
        self.assertEqual(result["duplicate_keys"], 1)

        self.assertEqual(len(cleaned), 2)
        self.assertEqual(len(rejected), 3)

        self.assertEqual(
            len(cleaned) + len(rejected),
            5
        )

        self.assertEqual(
            set(rejected["rejection_reason"]),
            {
                "Invalid or missing date",
                "Negative clicks",
                "Duplicate key"
            }
        )

        self.assertTrue(
            (rejected["source_file"] == "combined.csv").all()
        )

        self.assertFalse(
            rejected["rejection_reason"].isna().any()
        )

    # Check that missing countries are normalized before duplicate detection.
    def test_duplicate_after_country_normalization(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-01"
        ])

        df.loc[0, "Country"] = None
        df.loc[1, "Country"] = "Unknown"

        df.to_csv(
            self.raw_folder / "countries.csv",
            index=False
        )

        result = run_chunked_pipeline(
            "site",
            chunk_size=1,
            save=True
        )

        cleaned = pd.read_csv(self.output_file)
        rejected = pd.read_csv(self.rejected_file)

        self.assertEqual(result["validated_rows"], 1)
        self.assertEqual(result["duplicate_keys"], 1)
        self.assertEqual(len(rejected), 1)

        self.assertEqual(
            cleaned.iloc[0][col("country")],
            "Unknown"
        )


if __name__ == "__main__":
    unittest.main()
