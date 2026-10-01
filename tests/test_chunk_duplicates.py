import unittest

import pandas as pd

from src.data.schemas import col
from src.data.validation.structure_validation import ChunkDuplicateValidator


# Test duplicate detection within and across data chunks.
class TestChunkDuplicateValidator(unittest.TestCase):

    # Create a validator for the site dataset.
    def setUp(self):
        self.validator = ChunkDuplicateValidator("site")

    # Close the validator after each test.
    def tearDown(self):
        self.validator.close()

    # Create sample data with dataset-specific unique keys.
    def make_chunk(self, dates, countries=None):
        if countries is None:
            countries = ["Germany"] * len(dates)

        return pd.DataFrame({
            col("date"): pd.to_datetime(dates),
            col("country"): countries,
            col("device_category"): ["desktop"] * len(dates),
            col("impressions"): [100] * len(dates),
            col("clicks"): [10] * len(dates),
            col("ctr"): [0.1] * len(dates),
            col("position"): [5.0] * len(dates)
        })

    # Check that unique records in different chunks are accepted.
    def test_unique_across_chunks(self):
        first = self.make_chunk(["2026-01-01"])
        second = self.make_chunk(["2026-01-02"])

        self.validator.validate_chunk(first)
        self.validator.validate_chunk(second)

    # Check that duplicates within one chunk are rejected.
    def test_duplicate_within_chunk(self):
        chunk = self.make_chunk([
            "2026-01-01",
            "2026-01-01"
        ])

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate keys detected"
        ):
            self.validator.validate_chunk(chunk)

    # Check that duplicates across different chunks are rejected.
    def test_duplicate_across_chunks(self):
        first = self.make_chunk(["2026-01-01"])
        second = self.make_chunk(["2026-01-01"])

        self.validator.validate_chunk(first)

        with self.assertRaisesRegex(
            ValueError,
            "Duplicate keys detected"
        ):
            self.validator.validate_chunk(second)

    # Check that different countries produce different unique keys.
    def test_different_countries(self):
        first = self.make_chunk(
            ["2026-01-01"],
            ["Germany"]
        )

        second = self.make_chunk(
            ["2026-01-01"],
            ["France"]
        )

        self.validator.validate_chunk(first)
        self.validator.validate_chunk(second)

    # Check that missing required values are rejected.
    def test_missing_values(self):
        chunk = self.make_chunk(["2026-01-01"])
        chunk.loc[0, col("country")] = None

        with self.assertRaisesRegex(
            ValueError,
            "Missing values found"
        ):
            self.validator.validate_chunk(chunk)

    # Check that unsupported dataset types are rejected.
    def test_unknown_dataset(self):
        with self.assertRaisesRegex(
            ValueError,
            "Unknown dataset type"
        ):
            ChunkDuplicateValidator("unknown")


if __name__ == "__main__":
    unittest.main()