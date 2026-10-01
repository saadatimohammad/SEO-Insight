
from pathlib import Path
import os
import tempfile

import pandas as pd
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

from config.settings import PROJECT_ROOT


REPORT_PATH = PROJECT_ROOT / "reports" / "data_validation_report.xlsx"

SUMMARY_COLUMNS = [
    "Dataset",
    "Source Files",
    "Raw Rows",
    "Validated Rows",
    "Rejected Rows",
    "Invalid Dates",
    "Invalid Numeric Records",
    "Duplicate Keys",
    "Missing Values Before",
    "Rows With Missing Before",
    "Country Values Filled",
    "Acceptance Rate (%)",
    "Validation Status"
]

SOURCE_COLUMNS = [
    "Dataset",
    "Source File",
    "Raw Rows",
    "Validated Rows",
    "Rejected Rows",
    "Acceptance Rate (%)"
]

DETAIL_COLUMNS = [
    "Dataset",
    "Saved",
    "Output File",
    "Rejected Records File",
    "Validation Status"
]

COUNT_COLUMNS = [
    "Source Files",
    "Raw Rows",
    "Validated Rows",
    "Rejected Rows",
    "Invalid Dates",
    "Invalid Numeric Records",
    "Duplicate Keys",
    "Missing Values Before",
    "Rows With Missing Before",
    "Country Values Filled"
]


# Calculate the percentage of accepted records.
def calculate_acceptance_rate(validated_rows, raw_rows):
    if raw_rows == 0:
        return 0.0

    return round(validated_rows / raw_rows * 100, 2)


# Check that pipeline results contain consistent row counts.
def validate_report_results(results):
    if not results:
        raise ValueError(
            "No pipeline results available for reporting."
        )

    dataset_names = set()

    for result in results:
        dataset = result["dataset_type"]

        if dataset in dataset_names:
            raise ValueError(
                f"Duplicate dataset result: {dataset}"
            )

        dataset_names.add(dataset)

        raw = result["raw_rows"]
        valid = result["validated_rows"]
        rejected = result["rejected_rows"]

        counts = [
            raw,
            valid,
            rejected,
            result["invalid_dates"],
            result["invalid_numeric_records"],
            result["duplicate_keys"],
            result["missing_values_before"],
            result["rows_with_missing_before"],
            result["country_values_filled"]
        ]

        if any(
            not isinstance(value, int) or value < 0
            for value in counts
        ):
            raise ValueError(
                f"{dataset}: Invalid report statistics."
            )

        if raw != valid + rejected:
            raise ValueError(
                f"{dataset}: Row counts do not reconcile."
            )

        rejection_total = (
            result["invalid_dates"]
            + result["invalid_numeric_records"]
            + result["duplicate_keys"]
        )

        if rejected != rejection_total:
            raise ValueError(
                f"{dataset}: Rejection categories do not reconcile."
            )

        if result["country_values_filled"] > valid:
            raise ValueError(
                f"{dataset}: Invalid country replacement count."
            )

        if result["rows_with_missing_before"] > valid:
            raise ValueError(
                f"{dataset}: Invalid missing-row count."
            )

        sources = result["source_files"]

        if result["files"] != len(sources):
            raise ValueError(
                f"{dataset}: Source file count does not reconcile."
            )

        if len({
            source["file_name"]
            for source in sources
        }) != len(sources):
            raise ValueError(
                f"{dataset}: Duplicate source filenames."
            )

        for source in sources:
            source_counts = [
                source["raw_rows"],
                source["validated_rows"],
                source["rejected_rows"]
            ]

            if any(
                not isinstance(value, int) or value < 0
                for value in source_counts
            ):
                raise ValueError(
                    f"{dataset}: Invalid source file statistics."
                )

            if source["raw_rows"] != (
                source["validated_rows"]
                + source["rejected_rows"]
            ):
                raise ValueError(
                    f"{dataset}: Source row counts do not reconcile."
                )

        for field in [
            "raw_rows",
            "validated_rows",
            "rejected_rows"
        ]:
            if sum(
                source[field]
                for source in sources
            ) != result[field]:
                raise ValueError(
                    f"{dataset}: Source totals do not match {field}."
                )


# Build summary, source-file, and processing-detail tables.
def build_report_tables(results):
    validate_report_results(results)

    summary_rows = []
    source_rows = []
    detail_rows = []

    for result in results:
        dataset = result["dataset_type"]
        raw = result["raw_rows"]
        valid = result["validated_rows"]
        rejected = result["rejected_rows"]

        summary_rows.append({
            "Dataset": dataset,
            "Source Files": result["files"],
            "Raw Rows": raw,
            "Validated Rows": valid,
            "Rejected Rows": rejected,
            "Invalid Dates": result["invalid_dates"],
            "Invalid Numeric Records": result["invalid_numeric_records"],
            "Duplicate Keys": result["duplicate_keys"],
            "Missing Values Before": result["missing_values_before"],
            "Rows With Missing Before": result["rows_with_missing_before"],
            "Country Values Filled": result["country_values_filled"],
            "Acceptance Rate (%)": calculate_acceptance_rate(
                valid, raw
            ),
            "Validation Status": "PASSED"
        })

        # Store row counts for each original source file.
        for source in result["source_files"]:
            source_rows.append({
                "Dataset": dataset,
                "Source File": source["file_name"],
                "Raw Rows": source["raw_rows"],
                "Validated Rows": source["validated_rows"],
                "Rejected Rows": source["rejected_rows"],
                "Acceptance Rate (%)": calculate_acceptance_rate(
                    source["validated_rows"],
                    source["raw_rows"]
                )
            })

        detail_rows.append({
            "Dataset": dataset,
            "Saved": "Yes" if result["saved"] else "No",
            "Output File": result["output_path"] or "Not saved",
            "Rejected Records File": (
                result["rejected_output_path"] or "None"
            ),
            "Validation Status": "PASSED"
        })

    summary_df = pd.DataFrame(
        summary_rows,
        columns=SUMMARY_COLUMNS
    )

    sources_df = pd.DataFrame(
        source_rows,
        columns=SOURCE_COLUMNS
    )

    details_df = pd.DataFrame(
        detail_rows,
        columns=DETAIL_COLUMNS
    )

    # Add a reconciled total row across all datasets.
    totals = {
        "Dataset": "TOTAL",
        "Validation Status": "PASSED"
    }

    for column in COUNT_COLUMNS:
        totals[column] = int(summary_df[column].sum())

    totals["Acceptance Rate (%)"] = calculate_acceptance_rate(
        totals["Validated Rows"],
        totals["Raw Rows"]
    )

    summary_df = pd.concat(
        [
            summary_df,
            pd.DataFrame([totals])
        ],
        ignore_index=True
    )

    return summary_df, sources_df, details_df


# Apply consistent formatting to all Excel report worksheets.
def format_report_workbook(workbook):
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="17365D"
    )

    header_font = Font(
        name="Aptos",
        size=11,
        bold=True,
        color="FFFFFF"
    )

    total_fill = PatternFill(
        fill_type="solid",
        fgColor="DCEAF7"
    )

    for worksheet in workbook.worksheets:
        worksheet.freeze_panes = "A2"
        worksheet.sheet_view.showGridLines = False
        worksheet.auto_filter.ref = worksheet.dimensions

        # Format header cells.
        for cell in worksheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                vertical="center"
            )

        worksheet.row_dimensions[1].height = 27

        # Alternate row shading for readability.
        for row_index in range(2, worksheet.max_row + 1):
            if row_index % 2 == 0:
                for cell in worksheet[row_index]:
                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="F2F6FA"
                    )

        # Highlight the total row in the summary sheet.
        if worksheet.title == "Summary":
            last_row = worksheet.max_row

            for cell in worksheet[last_row]:
                cell.fill = total_fill
                cell.font = Font(
                    name="Aptos",
                    bold=True,
                    color="17365D"
                )

        # Apply readable widths and numeric formatting.
        for column_cells in worksheet.columns:
            header = column_cells[0]
            column_letter = get_column_letter(
                header.column
            )

            max_length = max(
                len(str(cell.value))
                if cell.value is not None else 0
                for cell in column_cells
            )

            worksheet.column_dimensions[
                column_letter
            ].width = min(
                max(max_length + 3, 15),
                55
            )

            for cell in column_cells[1:]:
                if isinstance(cell.value, (int, float)):
                    if header.value == "Acceptance Rate (%)":
                        cell.number_format = '0.00"%"'
                    else:
                        cell.number_format = '#,##0'

                cell.alignment = Alignment(
                    vertical="center"
                )


# Generate the complete Excel report from successful pipeline results.
def create_validation_report(results):
    summary_df, sources_df, details_df = (
        build_report_tables(results)
    )

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_report = None

    try:
        # Build the workbook in a temporary file first.
        with tempfile.NamedTemporaryFile(
            suffix=".xlsx",
            prefix=".validation_report_",
            dir=REPORT_PATH.parent,
            delete=False
        ) as temp_file:
            temporary_report = Path(temp_file.name)

        with pd.ExcelWriter(
            temporary_report,
            engine="openpyxl"
        ) as writer:
            summary_df.to_excel(
                writer,
                sheet_name="Summary",
                index=False
            )

            sources_df.to_excel(
                writer,
                sheet_name="Source Files",
                index=False
            )

            details_df.to_excel(
                writer,
                sheet_name="Processing Details",
                index=False
            )

            format_report_workbook(
                writer.book
            )

        # Replace the previous report only after successful creation.
        os.replace(
            temporary_report,
            REPORT_PATH
        )

        temporary_report = None

    finally:
        if temporary_report is not None:
            temporary_report.unlink(
                missing_ok=True
            )

    return REPORT_PATH
