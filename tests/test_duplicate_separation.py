
import unittest

import pandas as pd

from src.data.schemas import col
from src.data.validation.structure_validation import ChunkDuplicateValidator


# Test duplicate separation across records and chunks.
class TestDuplicateSeparation(unittest.TestCase):

    # Create sample site records with unique dates.
    def make_data(self, dates):
        return pd.DataFrame({
            col("date"): pd.to_datetime(dates),
            col("country"): ["Germany"] * len(dates),
            col("device_category"): ["desktop"] * len(dates),
            col("impressions"): [100] * len(dates),
            col("clicks"): [10] * len(dates),
            col("ctr"): [0.1] * len(dates),
            col("position"): [5.0] * len(dates)
        })

    # Verify that unique records are accepted.
    def test_unique_records(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-02",
            "2026-01-03"
        ])

        with ChunkDuplicateValidator("site") as validator:
            valid, rejected = validator.separate_duplicates(df)

        self.assertEqual(len(valid), 3)
        self.assertTrue(rejected.empty)

    # Verify that the first occurrence of a duplicate key is preserved.
    def test_duplicates_within_chunk(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-01",
            "2026-01-02"
        ])

        df.loc[0, col("clicks")] = 10
        df.loc[1, col("clicks")] = 20

        with ChunkDuplicateValidator("site") as validator:
            valid, rejected = validator.separate_duplicates(df)

        self.assertEqual(len(valid), 2)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(valid.iloc[0][col("clicks")], 10)
        self.assertEqual(rejected.iloc[0][col("clicks")], 20)
        self.assertEqual(
            rejected.iloc[0]["rejection_reason"],
            "Duplicate key"
        )

    # Verify that duplicate keys are detected across chunks.
    def test_duplicates_across_chunks(self):
        first = self.make_data([
            "2026-01-01",
            "2026-01-02"
        ])

        second = self.make_data([
            "2026-01-02",
            "2026-01-03"
        ])

        with ChunkDuplicateValidator("site") as validator:
            first_valid, first_rejected = (
                validator.separate_duplicates(first)
            )

            second_valid, second_rejected = (
                validator.separate_duplicates(second)
            )

        self.assertEqual(len(first_valid), 2)
        self.assertTrue(first_rejected.empty)
        self.assertEqual(len(second_valid), 1)
        self.assertEqual(len(second_rejected), 1)

        self.assertEqual(
            second_rejected.iloc[0][col("date")],
            pd.Timestamp("2026-01-02")
        )

    # Verify that non-key metric differences do not prevent duplicate detection.
    def test_duplicate_with_different_metrics(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-01"
        ])

        df.loc[1, col("impressions")] = 500
        df.loc[1, col("clicks")] = 50

        with ChunkDuplicateValidator("site") as validator:
            valid, rejected = validator.separate_duplicates(df)

        self.assertEqual(len(valid), 1)
        self.assertEqual(len(rejected), 1)
        self.assertEqual(valid.iloc[0][col("impressions")], 100)
        self.assertEqual(rejected.iloc[0][col("impressions")], 500)

    # Verify that all records are accounted for.
    def test_row_count_reconciliation(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-01",
            "2026-01-02",
            "2026-01-02",
            "2026-01-03"
        ])

        with ChunkDuplicateValidator("site") as validator:
            valid, rejected = validator.separate_duplicates(df)

        self.assertEqual(len(valid), 3)
        self.assertEqual(len(rejected), 2)
        self.assertEqual(len(valid) + len(rejected), len(df))

    # Verify that empty chunks are handled correctly.
    def test_empty_chunk(self):
        df = self.make_data([])

        with ChunkDuplicateValidator("site") as validator:
            valid, rejected = validator.separate_duplicates(df)

        self.assertTrue(valid.empty)
        self.assertTrue(rejected.empty)

    # Verify that composite keys distinguish different countries and devices.
    def test_composite_keys(self):
        df = self.make_data([
            "2026-01-01",
            "2026-01-01",
            "2026-01-01"
        ])

        df.loc[1, col("country")] = "France"
        df.loc[2, col("device_category")] = "mobile"

        with ChunkDuplicateValidator("site") as validator:
            valid, rejected = validator.separate_duplicates(df)

        self.assertEqual(len(valid), 3)
        self.assertTrue(rejected.empty)


if __name__ == "__main__":
    unittest.main()
