import unittest
import tempfile
from pathlib import Path

import pandas as pd

from src.data.preparation.loader import load_raw_file


# Test loading raw Excel and CSV datasets.
class TestLoader(unittest.TestCase):

    # Create a temporary directory and sample dataset for each test.
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp_dir.name)

        self.sample_data = pd.DataFrame({
            "Date": ["2026-09-01", "2026-09-02"],
            "Impressions": [100, 200],
            "Clicks": [10, 20]
        })

    # Remove temporary files after each test.
    def tearDown(self):
        self.temp_dir.cleanup()

    # Check successful loading of a CSV file.
    def test_load_csv(self):
        file_path = self.folder / "sample.csv"
        self.sample_data.to_csv(file_path, index=False)

        result = load_raw_file(file_path)

        pd.testing.assert_frame_equal(result, self.sample_data)

    # Check successful loading of an Excel file.
    def test_load_excel(self):
        file_path = self.folder / "sample.xlsx"
        self.sample_data.to_excel(file_path, index=False)

        result = load_raw_file(file_path)

        pd.testing.assert_frame_equal(result, self.sample_data)

    # Check detection of a missing file.
    def test_missing_file(self):
        file_path = self.folder / "missing.csv"

        with self.assertRaises(FileNotFoundError):
            load_raw_file(file_path)

    # Check rejection of unsupported file formats.
    def test_unsupported_format(self):
        file_path = self.folder / "sample.txt"
        file_path.write_text("Example data", encoding="utf-8")

        with self.assertRaises(ValueError):
            load_raw_file(file_path)

    # Check rejection of an empty dataset.
    def test_empty_dataset(self):
        file_path = self.folder / "empty.csv"

        pd.DataFrame(columns=["Date", "Clicks"]).to_csv(
            file_path,
            index=False
        )

        with self.assertRaises(ValueError):
            load_raw_file(file_path)


if __name__ == "__main__":
    unittest.main()