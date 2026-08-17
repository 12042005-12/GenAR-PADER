from pathlib import Path
import os


# --------------------------------------------------
# Project directories
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

OUTPUT_DIR = BASE_DIR / "output"


# --------------------------------------------------
# Dataset
# --------------------------------------------------

DEFAULT_DATASET = (
    DATA_DIR
    / "Bisoprolol_icsr_sample_1068rows.xlsx"
)


# --------------------------------------------------
# OpenAI configuration
# --------------------------------------------------

OPENAI_API_KEY = os.getenv(
    "OPENAI_API_KEY",
    "",
)

OPENAI_MODEL = os.getenv(
    "OPENAI_MODEL",
    "gpt-4o-mini",
)


# --------------------------------------------------
# PADER configuration
# --------------------------------------------------

PRODUCT_NAME = "Bisoprolol"

EXPECTED_MIN_ROWS = 1

SUPPORTED_DATA_FORMATS = [
    ".csv",
    ".xlsx",
    ".xls",
]


# --------------------------------------------------
# Output configuration
# --------------------------------------------------

DEFAULT_OUTPUT_FILE = (
    OUTPUT_DIR / "pader_report.txt"
)

DEFAULT_MARKDOWN_FILE = (
    OUTPUT_DIR / "pader_report.md"
)