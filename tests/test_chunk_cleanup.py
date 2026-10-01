import unittest

import pandas as pd

from src.data.schemas import col
from src.data.validation.structure_validation import ChunkDuplicateValidator


# Test cleanup of temporary SQLite resources.
class TestChunkCleanup(unittest.TestCase):

    # Create a sample dataset for validation tests.
    def make_chunk(self):
        return pd.DataFrame({
            col("date"): pd.to_datetime(["2026-01-01"]),
            col("country"): ["Germany"],
            col("device_category"): ["desktop"],
            col("impressions"): [100],
            col("clicks"): [10],
            col("ctr"): [0.1],
            col("position"): [5.0]
        })

    # Check that the temporary database is removed after closing.
    def test_database_removed_after_close(self):
        validator = ChunkDuplicateValidator("site")

        database_path = validator.database_path

        self.assertTrue(database_path.exists())

        validator.validate_chunk(self.make_chunk())
        validator.close()

        self.assertFalse(database_path.exists())

    # Check that the context manager removes temporary files.
    def test_context_manager_cleanup(self):
        with ChunkDuplicateValidator("site") as validator:
            database_path = validator.database_path

            self.assertTrue(database_path.exists())

            validator.validate_chunk(self.make_chunk())

        self.assertFalse(database_path.exists())

    # Check that cleanup also happens when validation fails.
    def test_cleanup_after_validation_error(self):
        database_path = None

        with self.assertRaises(ValueError):
            with ChunkDuplicateValidator("site") as validator:
                database_path = validator.database_path

                chunk = self.make_chunk()

                validator.validate_chunk(chunk)
                validator.validate_chunk(chunk)

        self.assertIsNotNone(database_path)
        self.assertFalse(database_path.exists())


if __name__ == "__main__":
    unittest.main()