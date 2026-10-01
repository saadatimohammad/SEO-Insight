import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.data.preparation.chunk_loader import (
    read_excel_chunks,
    read_file_chunks
)


# Test chunked reading of Excel and CSV files.
class TestExcelChunks(unittest.TestCase):

    # Create an isolated folder for test files.
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        self.sample_data = pd.DataFrame({
            "Date": [
                "2026-01-01",
                "2026-01-02",
                "2026-01-03",
                "2026-01-04",
                "2026-01-05"
            ],
            "Impressions": [100, 200, 300, 400, 500]
        })

        self.excel_file = self.folder / "sample.xlsx"
        self.csv_file = self.folder / "sample.csv"

        self.sample_data.to_excel(
            self.excel_file,
            index=False
        )

        self.sample_data.to_csv(
            self.csv_file,
            index=False
        )

    # Remove temporary test files.
    def tearDown(self):
        self.temp_dir.cleanup()

    # Check that Excel data is divided into the expected batches.
    def test_excel_chunk_sizes(self):
        chunks = list(
            read_excel_chunks(
                self.excel_file,
                chunk_size=2
            )
        )

        self.assertEqual(
            [len(chunk) for chunk in chunks],
            [2, 2, 1]
        )

    # Check that all Excel records are preserved.
    def test_excel_preserves_rows(self):
        chunks = list(
            read_excel_chunks(
                self.excel_file,
                chunk_size=2
            )
        )

        combined = pd.concat(
            chunks,
            ignore_index=True
        )

        pd.testing.assert_frame_equal(
            combined,
            self.sample_data
        )

    # Check that the universal reader selects Excel correctly.
    def test_auto_detect_excel(self):
        chunks = list(
            read_file_chunks(
                self.excel_file,
                chunk_size=3
            )
        )

        self.assertEqual(
            [len(chunk) for chunk in chunks],
            [3, 2]
        )

    # Check that the universal reader selects CSV correctly.
    def test_auto_detect_csv(self):
        chunks = list(
            read_file_chunks(
                self.csv_file,
                chunk_size=3
            )
        )

        self.assertEqual(
            [len(chunk) for chunk in chunks],
            [3, 2]
        )

    # Check that invalid chunk sizes are rejected.
    def test_invalid_chunk_size(self):
        with self.assertRaises(ValueError):
            list(
                read_excel_chunks(
                    self.excel_file,
                    chunk_size=0
                )
            )

    # Check that missing Excel files are rejected.
    def test_missing_excel_file(self):
        with self.assertRaises(FileNotFoundError):
            list(
                read_excel_chunks(
                    self.folder / "missing.xlsx"
                )
            )

    # Check that unsupported file formats are rejected.
    def test_unsupported_format(self):
        text_file = self.folder / "sample.txt"
        text_file.write_text("test", encoding="utf-8")

        with self.assertRaises(ValueError):
            list(read_file_chunks(text_file))


if __name__ == "__main__":
    unittest.main()