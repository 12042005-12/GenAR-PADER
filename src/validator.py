from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd


@dataclass
class ValidationResult:
    """Stores dataset validation results."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    statistics: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.valid,
            "errors": self.errors,
            "warnings": self.warnings,
            "statistics": self.statistics,
        }


REQUIRED_COLUMNS = [
    "safetyreportid",
    "receivedate",
    "patient_patientsex",
    "patient_drug_medicinalproduct",
    "patient_reaction_reactionmeddrapt",
]


def validate_dataset(
    df: pd.DataFrame,
) -> ValidationResult:
    """
    Validate the source ICSR safety dataset.

    This performs structural and basic data-quality
    checks only. It does not modify the dataset.
    """

    errors: list[str] = []
    warnings: list[str] = []

    # --------------------------------------------------
    # Basic dataframe checks
    # --------------------------------------------------

    if df is None:
        return ValidationResult(
            valid=False,
            errors=["Dataset is None."],
        )

    if not isinstance(df, pd.DataFrame):
        return ValidationResult(
            valid=False,
            errors=[
                "Input is not a pandas DataFrame."
            ],
        )

    row_count = len(df)
    column_count = len(df.columns)

    statistics = {
        "row_count": row_count,
        "column_count": column_count,
        "missing_values": {},
        "duplicate_safety_report_ids": 0,
    }

    if row_count == 0:
        errors.append(
            "Dataset contains no rows."
        )

    if column_count == 0:
        errors.append(
            "Dataset contains no columns."
        )

    # --------------------------------------------------
    # Required columns
    # --------------------------------------------------

    actual_columns = {
        str(column).strip().lower()
        for column in df.columns
    }

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in actual_columns
    ]

    if missing_columns:
        errors.append(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    # --------------------------------------------------
    # Missing values
    # --------------------------------------------------

    missing_values = {}

    for column in df.columns:

        missing_count = int(
            df[column].isna().sum()
        )

        if missing_count > 0:

            missing_values[str(column)] = (
                missing_count
            )

    statistics["missing_values"] = (
        missing_values
    )

    # --------------------------------------------------
    # Safety report ID checks
    # --------------------------------------------------

    if "safetyreportid" in df.columns:

        ids = (
            df["safetyreportid"]
            .dropna()
            .astype(str)
            .str.strip()
        )

        duplicate_count = int(
            ids.duplicated().sum()
        )

        statistics[
            "duplicate_safety_report_ids"
        ] = duplicate_count

        if duplicate_count > 0:

            warnings.append(
                f"{duplicate_count} duplicate "
                "safety report IDs found."
            )

    # --------------------------------------------------
    # Reporting date checks
    # --------------------------------------------------

    if "receivedate" in df.columns:

        raw_dates = (
            df["receivedate"]
            .astype("string")
            .str.strip()
        )

        dates = pd.to_datetime(
            raw_dates,
            format="%Y%m%d",
            errors="coerce",
        )

        remaining = dates.isna()

        if remaining.any():

            fallback = pd.to_datetime(
                raw_dates[remaining],
                errors="coerce",
            )

            dates.loc[remaining] = fallback

        valid_date_count = int(
            dates.notna().sum()
        )

        invalid_date_count = (
            row_count - valid_date_count
        )

        statistics[
            "valid_receivedate_count"
        ] = valid_date_count

        statistics[
            "invalid_receivedate_count"
        ] = invalid_date_count

        if invalid_date_count > 0:

            warnings.append(
                f"{invalid_date_count} records have "
                "invalid or missing receivedate values."
            )

    # --------------------------------------------------
    # Seriousness fields
    # --------------------------------------------------

    seriousness_columns = [
        "seriousnessdeath",
        "seriousnesslifethreatening",
        "seriousnesshospitalization",
        "seriousnessdisabling",
        "seriousnesscongenitalanomali",
        "seriousnessother",
    ]

    available_seriousness = [
        column
        for column in seriousness_columns
        if column in df.columns
    ]

    statistics[
        "seriousness_columns_available"
    ] = available_seriousness

    if not available_seriousness:

        warnings.append(
            "No seriousness classification "
            "columns were found."
        )

    # --------------------------------------------------
    # Product information
    # --------------------------------------------------

    if (
        "patient_drug_medicinalproduct"
        in df.columns
    ):

        product_count = int(
            df[
                "patient_drug_medicinalproduct"
            ]
            .notna()
            .sum()
        )

        statistics[
            "records_with_product"
        ] = product_count

        if product_count == 0:

            warnings.append(
                "No medicinal product values "
                "were found."
            )

    # --------------------------------------------------
    # Reaction information
    # --------------------------------------------------

    if (
        "patient_reaction_reactionmeddrapt"
        in df.columns
    ):

        reaction_count = int(
            df[
                "patient_reaction_reactionmeddrapt"
            ]
            .notna()
            .sum()
        )

        statistics[
            "records_with_reaction"
        ] = reaction_count

        if reaction_count == 0:

            warnings.append(
                "No adverse reaction values "
                "were found."
            )

    # --------------------------------------------------
    # Final result
    # --------------------------------------------------

    valid = len(errors) == 0

    return ValidationResult(
        valid=valid,
        errors=errors,
        warnings=warnings,
        statistics=statistics,
    )


def print_validation_result(
    result: ValidationResult,
) -> None:
    """Print validation results to the console."""

    print("\n" + "=" * 70)
    print("DATASET VALIDATION")
    print("=" * 70)

    print(
        "Status:",
        "PASSED" if result.valid else "FAILED",
    )

    print(
        f"Rows: "
        f"{result.statistics.get('row_count', 0)}"
    )

    print(
        f"Columns: "
        f"{result.statistics.get('column_count', 0)}"
    )

    if result.errors:

        print("\nErrors:")

        for error in result.errors:
            print(f"- {error}")

    if result.warnings:

        print("\nWarnings:")

        for warning in result.warnings:
            print(f"- {warning}")

    print("=" * 70)