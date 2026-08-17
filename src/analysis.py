from __future__ import annotations

from typing import Any

import pandas as pd


def _clean_text(value: Any) -> str:
    """Convert a value to clean text."""

    if pd.isna(value):
        return "Unknown"

    text = str(value).strip()

    if not text:
        return "Unknown"

    return text


def _value_counts(
    df: pd.DataFrame,
    column: str,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Return frequency counts for a column."""

    if column not in df.columns:
        return []

    values = (
        df[column]
        .map(_clean_text)
        .value_counts()
    )

    if limit is not None:
        values = values.head(limit)

    return [
        {
            "value": str(value),
            "count": int(count),
        }
        for value, count in values.items()
    ]


def _percentage(
    numerator: int,
    denominator: int,
) -> float:
    """Calculate a percentage safely."""

    if denominator == 0:
        return 0.0

    return round(
        (numerator / denominator) * 100,
        2,
    )


def _case_level_dataframe(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Create a case-level dataframe using unique safetyreportid.

    The supplied dataset contains multiple rows for some safety
    reports. A PADER case count should therefore be based on
    unique safety report IDs rather than raw dataset rows.
    """

    if "safetyreportid" not in df.columns:
        return df.copy()

    working = df.copy()

    # Normalize case IDs.
    working["safetyreportid"] = (
        working["safetyreportid"]
        .astype("string")
        .str.strip()
    )

    # Keep rows without an ID from being silently lost.
    missing_id_mask = (
        working["safetyreportid"].isna()
        | working["safetyreportid"].eq("")
    )

    # If there are no usable IDs, fall back to the original data.
    if working.loc[~missing_id_mask].empty:
        return working.copy()

    identified = working.loc[
        ~missing_id_mask
    ].copy()

    # Sort so the first valid value can be selected consistently.
    identified = identified.reset_index(drop=True)

    # Default case-level aggregation:
    # first non-null value for each field.
    def first_valid(series: pd.Series) -> Any:
        non_null = series.dropna()

        if not non_null.empty:
            return non_null.iloc[0]

        return pd.NA

    aggregations = {}

    for column in identified.columns:
        if column == "safetyreportid":
            continue

        aggregations[column] = first_valid

    case_level = (
        identified
        .groupby(
            "safetyreportid",
            sort=False,
            as_index=False,
        )
        .agg(aggregations)
    )

    # Preserve rows without safetyreportid as separate records.
    missing_rows = working.loc[
        missing_id_mask
    ].copy()

    if not missing_rows.empty:
        case_level = pd.concat(
            [
                case_level,
                missing_rows,
            ],
            ignore_index=True,
        )

    return case_level


def analyze_total_cases(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """Analyze total number of unique cases."""

    total_rows = len(df)

    case_level = _case_level_dataframe(df)

    total_cases = len(case_level)

    return {
        "metric": "Total cases",
        "value": int(total_cases),
        "total_rows": int(total_rows),
        "unique_case_ids": int(total_cases),
    }


def analyze_serious_cases(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Analyze serious and non-serious cases at case level.

    Multiple source rows can belong to the same safety report.
    Seriousness is therefore calculated using unique cases.
    """

    if "serious" not in df.columns:
        return {
            "metric": "Serious cases",
            "total_cases": 0,
            "serious_cases": 0,
            "non_serious_cases": 0,
            "unknown_cases": 0,
            "error": "serious column not found",
        }

    case_level = _case_level_dataframe(df)

    serious = (
        case_level["serious"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    serious_count = int(
        serious.isin(
            [
                "1",
                "serious",
                "true",
                "yes",
            ]
        ).sum()
    )

    non_serious_count = int(
        serious.isin(
            [
                "0",
                "not serious",
                "non-serious",
                "non serious",
                "false",
                "no",
            ]
        ).sum()
    )

    total_cases = len(case_level)

    unknown_count = total_cases - (
        serious_count + non_serious_count
    )

    return {
        "metric": "Serious case analysis",
        "total_cases": int(total_cases),
        "serious_cases": int(serious_count),
        "non_serious_cases": int(non_serious_count),
        "unknown_cases": max(
            0,
            int(unknown_count),
        ),
        "serious_percentage": _percentage(
            serious_count,
            total_cases,
        ),
        "non_serious_percentage": _percentage(
            non_serious_count,
            total_cases,
        ),
    }


def analyze_reactions(
    df: pd.DataFrame,
    limit: int = 20,
) -> dict[str, Any]:
    """Analyze reported adverse reactions."""

    column = (
        "patient_reaction_reactionmeddrapt"
    )

    reactions = _value_counts(
        df,
        column,
        limit=limit,
    )

    return {
        "metric": "Reported reactions",
        "column": column,
        "reactions": reactions,
    }


def analyze_serious_reactions(
    df: pd.DataFrame,
    limit: int = 20,
) -> dict[str, Any]:
    """Analyze reactions among serious cases."""

    if "serious" not in df.columns:
        return {
            "metric": "Serious case reactions",
            "reactions": [],
        }

    serious = (
        df["serious"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    serious_mask = serious.isin(
        [
            "1",
            "serious",
            "true",
            "yes",
        ]
    )

    serious_df = df.loc[
        serious_mask
    ]

    reactions = _value_counts(
        serious_df,
        "patient_reaction_reactionmeddrapt",
        limit=limit,
    )

    return {
        "metric": "Serious case reactions",
        "serious_case_rows": int(
            len(serious_df)
        ),
        "reactions": reactions,
    }


def _create_age_group(
    age: pd.Series,
) -> pd.Series:
    """Create standardized age groups."""

    numeric_age = pd.to_numeric(
        age,
        errors="coerce",
    )

    return pd.cut(
        numeric_age,
        bins=[
            -float("inf"),
            17,
            29,
            44,
            59,
            74,
            float("inf"),
        ],
        labels=[
            "<18",
            "18-29",
            "30-44",
            "45-59",
            "60-74",
            "75+",
        ],
    ).astype("string").fillna("Unknown")


def analyze_demographics(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Analyze age and sex distributions at case level.

    Age groups are derived from patient_patientonsetage when
    available instead of relying only on the pre-populated
    patient_patientagegroup field.
    """

    case_level = _case_level_dataframe(df)

    result = {
        "metric": "Demographic analysis",
        "sex_distribution": [],
        "age_distribution": [],
    }

    if "patient_patientsex" in case_level.columns:
        result["sex_distribution"] = _value_counts(
            case_level,
            "patient_patientsex",
        )

    if "patient_patientonsetage" in case_level.columns:
        age_groups = _create_age_group(
            case_level[
                "patient_patientonsetage"
            ]
        )

        age_counts = (
            age_groups
            .value_counts()
            .sort_index()
        )

        result["age_distribution"] = [
            {
                "value": str(value),
                "count": int(count),
            }
            for value, count
            in age_counts.items()
        ]

    elif "patient_patientagegroup" in case_level.columns:
        result["age_distribution"] = _value_counts(
            case_level,
            "patient_patientagegroup",
        )

    return result


def analyze_countries(
    df: pd.DataFrame,
    limit: int = 20,
) -> dict[str, Any]:
    """
    Analyze geographic distribution.

    occurcountry is used as the selected geographic field.
    """

    case_level = _case_level_dataframe(df)

    return {
        "metric": "Country distribution",
        "source_column": "occurcountry",
        "countries": _value_counts(
            case_level,
            "occurcountry",
            limit=limit,
        ),
    }


def analyze_outcomes(
    df: pd.DataFrame,
    limit: int = 20,
) -> dict[str, Any]:
    """Analyze reaction outcomes."""

    return {
        "metric": "Reaction outcomes",
        "outcomes": _value_counts(
            df,
            "patient_reaction_reactionoutcome",
            limit=limit,
        ),
    }


def analyze_reporting_period(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """Determine the reporting period from receivedate."""

    if "receivedate" not in df.columns:
        return {
            "metric": "Reporting period",
            "start_date": None,
            "end_date": None,
            "error": "receivedate column not found",
        }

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

    missing_mask = dates.isna()

    if missing_mask.any():
        fallback_dates = pd.to_datetime(
            raw_dates[missing_mask],
            errors="coerce",
        )

        dates.loc[missing_mask] = (
            fallback_dates
        )

    valid_dates = dates.dropna()

    if valid_dates.empty:
        return {
            "metric": "Reporting period",
            "start_date": None,
            "end_date": None,
            "error": "No valid receivedate values found",
        }

    return {
        "metric": "Reporting period",
        "start_date": valid_dates.min().strftime(
            "%Y-%m-%d"
        ),
        "end_date": valid_dates.max().strftime(
            "%Y-%m-%d"
        ),
        "record_count_with_valid_date": int(
            len(valid_dates)
        ),
    }


def analyze_monthly_trends(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Analyze monthly unique-case counts.

    This prevents duplicated safety reports from being
    counted multiple times in the case-level trend.
    """

    if "receivedate" not in df.columns:
        return {
            "metric": "Monthly trends",
            "monthly_counts": [],
        }

    case_level = _case_level_dataframe(df)

    raw_dates = (
        case_level["receivedate"]
        .astype("string")
        .str.strip()
    )

    dates = pd.to_datetime(
        raw_dates,
        format="%Y%m%d",
        errors="coerce",
    )

    missing_mask = dates.isna()

    if missing_mask.any():
        fallback_dates = pd.to_datetime(
            raw_dates[missing_mask],
            errors="coerce",
        )

        dates.loc[missing_mask] = (
            fallback_dates
        )

    valid_dates = dates.dropna()

    if valid_dates.empty:
        return {
            "metric": "Monthly trends",
            "monthly_counts": [],
        }

    monthly = (
        valid_dates
        .dt.to_period("M")
        .value_counts()
        .sort_index()
    )

    monthly_counts = [
        {
            "month": str(period),
            "count": int(count),
        }
        for period, count in monthly.items()
    ]

    return {
        "metric": "Monthly trends",
        "monthly_counts": monthly_counts,
    }


def analyze_15_day_alerts(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Analyze expedited / 15-day alert criteria.

    Uses fulfillexpeditecriteria when available.
    Counts are calculated at unique-case level.
    """

    if "fulfillexpeditecriteria" not in df.columns:
        return {
            "metric": "15-day alert analysis",
            "alert_cases": 0,
            "non_alert_cases": 0,
            "unknown_cases": 0,
            "error": (
                "fulfillexpeditecriteria "
                "column not found"
            ),
        }

    case_level = _case_level_dataframe(df)

    values = (
        case_level[
            "fulfillexpeditecriteria"
        ]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    alert_mask = values.isin(
        [
            "yes",
            "1",
            "true",
        ]
    )

    non_alert_mask = values.isin(
        [
            "no",
            "0",
            "false",
        ]
    )

    alert_count = int(
        alert_mask.sum()
    )

    non_alert_count = int(
        non_alert_mask.sum()
    )

    unknown_count = len(case_level) - (
        alert_count + non_alert_count
    )

    return {
        "metric": "15-day alert analysis",
        "total_cases": int(len(case_level)),
        "alert_cases": alert_count,
        "non_alert_cases": non_alert_count,
        "unknown_cases": max(
            0,
            int(unknown_count),
        ),
        "alert_percentage": _percentage(
            alert_count,
            len(case_level),
        ),
    }


def analyze_case_index(
    df: pd.DataFrame,
    limit: int = 100,
) -> dict[str, Any]:
    """
    Create a traceable case-level listing.

    The listing is limited for report readability but the
    analysis records the total number of unique cases.
    """

    case_level = _case_level_dataframe(df)

    columns = [
        "safetyreportid",
        "receivedate",
        "occurcountry",
        "patient_patientsex",
        "patient_patientonsetage",
        "serious",
        "fulfillexpeditecriteria",
        "patient_reaction_reactionmeddrapt",
        "patient_reaction_reactionoutcome",
    ]

    available_columns = [
        column
        for column in columns
        if column in case_level.columns
    ]

    listing_df = case_level[
        available_columns
    ].head(limit).copy()

    records = []

    for record in listing_df.to_dict(
        orient="records"
    ):
        cleaned_record = {
            key: _clean_text(value)
            for key, value in record.items()
        }

        records.append(cleaned_record)

    return {
        "metric": "Case index",
        "total_unique_cases": int(
            len(case_level)
        ),
        "displayed_cases": int(
            len(records)
        ),
        "limit": int(limit),
        "columns": available_columns,
        "cases": records,
    }


def run_all_analysis(
    df: pd.DataFrame,
) -> dict[str, Any]:
    """
    Run all deterministic analyses.

    These results form the evidence layer used by
    the report-generation stage.

    Important distinction:
    - total_rows = raw dataset rows
    - total_cases = unique safety report IDs
    """

    results: dict[str, Any] = {}

    # ---------------------------------------------------------
    # Dataset size
    # ---------------------------------------------------------

    total_rows = len(df)

    results["total_rows"] = {
        "metric": "Total dataset rows",
        "value": int(total_rows),
    }

    results["total_cases"] = (
        analyze_total_cases(df)
    )

    # ---------------------------------------------------------
    # Serious / non-serious cases
    # ---------------------------------------------------------

    serious_result = (
        analyze_serious_cases(df)
    )

    results["serious_cases"] = {
        "metric": "Serious cases",
        "value": serious_result.get(
            "serious_cases",
            0,
        ),
    }

    results["non_serious_cases"] = {
        "metric": "Non-serious cases",
        "value": serious_result.get(
            "non_serious_cases",
            0,
        ),
    }

    results["serious_case_analysis"] = (
        serious_result
    )

    # ---------------------------------------------------------
    # Reactions
    # ---------------------------------------------------------

    results["reactions"] = (
        analyze_reactions(df)
    )

    results["serious_reactions"] = (
        analyze_serious_reactions(df)
    )

    # ---------------------------------------------------------
    # Demographics
    # ---------------------------------------------------------

    results["demographics"] = (
        analyze_demographics(df)
    )

    # ---------------------------------------------------------
    # Countries
    # ---------------------------------------------------------

    results["countries"] = (
        analyze_countries(df)
    )

    # ---------------------------------------------------------
    # Outcomes
    # ---------------------------------------------------------

    results["outcomes"] = (
        analyze_outcomes(df)
    )

    # ---------------------------------------------------------
    # Reporting period
    # ---------------------------------------------------------

    results["reporting_period"] = (
        analyze_reporting_period(df)
    )

    # ---------------------------------------------------------
    # Monthly trends
    # ---------------------------------------------------------

    results["monthly_trends"] = (
        analyze_monthly_trends(df)
    )

    # ---------------------------------------------------------
    # 15-day / expedited cases
    # ---------------------------------------------------------

    results["fifteen_day_alerts"] = (
        analyze_15_day_alerts(df)
    )

    # ---------------------------------------------------------
    # Case index
    # ---------------------------------------------------------

    results["case_index"] = (
        analyze_case_index(df)
    )

    return results