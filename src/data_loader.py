from pathlib import Path
import logging

import pandas as pd


logger = logging.getLogger(__name__)


def load_data(path: str | Path) -> pd.DataFrame:
    """
    Load the safety dataset from CSV or Excel.

    This function only loads and performs basic normalization.
    It does not perform validation or statistical analysis.
    """

    file_path = Path(path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"Dataset path is not a file: {file_path}"
        )

    # -----------------------------------------
    # Load CSV or Excel
    # -----------------------------------------

    try:

        suffix = file_path.suffix.lower()

        if suffix == ".csv":
            df = pd.read_csv(file_path)

        elif suffix in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path)

        else:
            raise ValueError(
                f"Unsupported dataset format: {suffix}. "
                "Use CSV or Excel."
            )

    except pd.errors.EmptyDataError as exc:

        raise ValueError(
            f"The dataset is empty: {file_path}"
        ) from exc

    except Exception as exc:

        raise ValueError(
            f"Unable to read dataset: {file_path}\n"
            f"Reason: {exc}"
        ) from exc

    # -----------------------------------------
    # Check rows
    # -----------------------------------------

    if df.empty:
        raise ValueError(
            f"The dataset contains no rows: {file_path}"
        )

    # -----------------------------------------
    # Normalize column names
    # -----------------------------------------

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # -----------------------------------------
    # Normalize text values
    # -----------------------------------------

    for column in df.select_dtypes(
        include=["object"]
    ).columns:

        df[column] = df[column].apply(
            lambda value:
                value.strip()
                if isinstance(value, str)
                else value
        )

    # -----------------------------------------
    # Empty strings → missing values
    # -----------------------------------------

    df = df.replace(
        r"^\s*$",
        pd.NA,
        regex=True
    )

    logger.info(
        "Dataset loaded successfully: %s rows, %s columns",
        len(df),
        len(df.columns),
    )

    logger.info(
        "Dataset path: %s",
        file_path,
    )

    return df


def get_dataset_info(
    df: pd.DataFrame
) -> dict:
    """
    Return basic information about the loaded dataset.
    """

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
    }