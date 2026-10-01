import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.data.preparation.chunk_loader import read_csv_chunks


# Test reading CSV files in smaller batches.
class TestChunkLoader(unittest.TestCase):

    # Create temporary test files.
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        self.csv_file = self.folder / "sample.csv"

        pd.DataFrame({
            "query": ["a", "b", "c", "d", "e"],
            "clicks": [10, 20, 30, 40, 50]
        }).to_csv(
            self.csv_file,
            index=False
        )

    # Remove temporary files after each test.
    def tearDown(self):
        self.temp_dir.cleanup()

    # Check that CSV rows are divided into the expected batches.
    def test_chunk_sizes(self):
        chunks = list(
            read_csv_chunks(self.csv_file, chunk_size=2)
        )

        self.assertEqual(
            [len(chunk) for chunk in chunks],
            [2, 2, 1]
        )

    # Check that reading chunks preserves all rows and their order.
    def test_all_rows_preserved(self):
        chunks = read_csv_chunks(
            self.csv_file,
            chunk_size=2
        )

        combined = pd.concat(
            chunks,
            ignore_index=True
        )

        self.assertEqual(
            combined["query"].tolist(),
            ["a", "b", "c", "d", "e"]
        )

        self.assertEqual(
            combined["clicks"].sum(),
            150
        )

    # Check that missing files are rejected.
    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            list(
                read_csv_chunks(
                    self.folder / "missing.csv"
                )
            )

    # Check that unsupported file formats are rejected.
    def test_unsupported_format(self):
        excel_file = self.folder / "sample.xlsx"
        excel_file.touch()

        with self.assertRaises(ValueError):
            list(
                read_csv_chunks(excel_file)
            )

    # Check that invalid chunk sizes are rejected.
    def test_invalid_chunk_size(self):
        for size in [0, -1, 1.5, True]:
            with self.subTest(chunk_size=size):
                with self.assertRaises(ValueError):
                    list(
                        read_csv_chunks(
                            self.csv_file,
                            chunk_size=size
                        )
                    )


if __name__ == "__main__":
    unittest.main()