from pathlib import Path

import pandas as pd
from openpyxl import load_workbook


# Validate the requested chunk size.
def validate_chunk_size(chunk_size):
    if (
        not isinstance(chunk_size, int)
        or isinstance(chunk_size, bool)
        or chunk_size <= 0
    ):
        raise ValueError("chunk_size must be a positive integer.")


# Read a CSV file in smaller batches and close its resources safely.
def read_csv_chunks(file_path, chunk_size=100_000):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.suffix.lower() != ".csv":
        raise ValueError(
            f"Chunk reading supports CSV files only: {file_path.name}"
        )

    validate_chunk_size(chunk_size)

    with file_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        reader = pd.read_csv(
            file,
            chunksize=chunk_size
        )

        try:
            yield from reader
        finally:
            reader.close()


# Read an Excel worksheet in smaller batches using read-only mode.
def read_excel_chunks(file_path, chunk_size=100_000):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_path.suffix.lower() != ".xlsx":
        raise ValueError(
            f"Chunk reading supports XLSX files only: {file_path.name}"
        )

    validate_chunk_size(chunk_size)

    workbook = load_workbook(
        filename=file_path,
        read_only=True,
        data_only=True
    )

    try:
        worksheet = workbook.active
        rows = worksheet.iter_rows(values_only=True)

        headers = next(rows, None)

        if headers is None:
            raise ValueError(
                f"The Excel file is empty: {file_path.name}"
            )

        if any(header is None for header in headers):
            raise ValueError(
                f"Excel contains empty column headers: {file_path.name}"
            )

        if len(headers) != len(set(headers)):
            raise ValueError(
                f"Excel contains duplicate column headers: {file_path.name}"
            )

        batch = []
        found_data = False

        for row in rows:
            if all(value is None for value in row):
                continue

            batch.append(row)
            found_data = True

            if len(batch) >= chunk_size:
                yield pd.DataFrame(batch, columns=headers)
                batch = []

        if batch:
            yield pd.DataFrame(batch, columns=headers)

        if not found_data:
            raise ValueError(
                f"The Excel file contains no data rows: {file_path.name}"
            )

    finally:
        workbook.close()


# Select the appropriate chunk reader based on the file extension.
def read_file_chunks(file_path, chunk_size=100_000):
    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = file_path.suffix.lower()

    if extension == ".csv":
        yield from read_csv_chunks(
            file_path,
            chunk_size=chunk_size
        )

    elif extension == ".xlsx":
        yield from read_excel_chunks(
            file_path,
            chunk_size=chunk_size
        )

    else:
        raise ValueError(
            f"Unsupported file format for chunk reading: {extension}"
        )