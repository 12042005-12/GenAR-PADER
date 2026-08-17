"""
AI output validation for the GenAR PADER system.

Purpose:
- Check whether generated report text is grounded in approved evidence.
- Detect unsupported numbers and obvious unsupported factual values.
- Flag potentially unsafe conclusions.
- Provide a simple evaluation layer before human approval.

This is a prototype validator, not a regulatory-grade validation system.
Human review is still required.
"""

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ValidationIssue:
    """Represents one issue found in generated text."""

    issue_type: str
    message: str
    severity: str = "warning"


@dataclass
class AIValidationResult:
    """Result of validating one generated report section."""

    valid: bool
    issues: list[ValidationIssue] = field(
        default_factory=list
    )
    checked_numbers: list[str] = field(
        default_factory=list
    )


# ---------------------------------------------------------
# Number extraction
# ---------------------------------------------------------

def extract_numbers(text: str) -> list[str]:
    """
    Extract numbers from generated text.

    Handles:
    - integers
    - decimal values
    - percentages
    - comma-separated numbers

    Example:
        "1,024 cases (99.9%)"

    returns:
        ["1,024", "99.9"]
    """

    pattern = r"\b\d[\d,]*(?:\.\d+)?\b"

    return re.findall(pattern, text)


def normalize_number(value: str) -> float:
    """Convert a textual number into a numeric value."""

    cleaned = value.replace(",", "")

    return float(cleaned)


# ---------------------------------------------------------
# Evidence number extraction
# ---------------------------------------------------------

def extract_evidence_numbers(
    evidence: dict[str, Any],
) -> set[float]:
    """
    Recursively collect numeric values from evidence.

    This allows us to check whether numbers appearing in generated
    text exist in the approved evidence.
    """

    numbers: set[float] = set()

    def collect(value: Any) -> None:

        if isinstance(value, bool):
            return

        if isinstance(value, (int, float)):
            numbers.add(float(value))
            return

        if isinstance(value, str):
            matches = extract_numbers(value)

            for match in matches:
                try:
                    numbers.add(
                        normalize_number(match)
                    )
                except ValueError:
                    pass

            return

        if isinstance(value, dict):
            for nested_value in value.values():
                collect(nested_value)

            return

        if isinstance(value, (list, tuple)):
            for item in value:
                collect(item)

    collect(evidence)

    return numbers


# ---------------------------------------------------------
# Unsupported number checking
# ---------------------------------------------------------

def check_numbers(
    generated_text: str,
    evidence: dict[str, Any],
) -> list[ValidationIssue]:
    """
    Check whether numeric claims in generated text are present
    in the approved evidence.
    """

    issues: list[ValidationIssue] = []

    generated_numbers = extract_numbers(
        generated_text
    )

    evidence_numbers = extract_evidence_numbers(
        evidence
    )

    for number_text in generated_numbers:

        try:
            number = normalize_number(
                number_text
            )
        except ValueError:
            continue

        if number not in evidence_numbers:

            issues.append(
                ValidationIssue(
                    issue_type="unsupported_number",
                    message=(
                        f"Generated number '{number_text}' "
                        "was not found in the approved evidence."
                    ),
                    severity="error",
                )
            )

    return issues


# ---------------------------------------------------------
# Unsupported safety conclusion checking
# ---------------------------------------------------------

UNSUPPORTED_SAFETY_PHRASES = [
    "no safety concerns",
    "no safety concern",
    "safe",
    "unsafe",
    "confirmed safety signal",
    "confirmed signal",
    "caused by bisoprolol",
    "causally related to bisoprolol",
    "proves that bisoprolol",
]


def check_unsupported_safety_language(
    generated_text: str,
) -> list[ValidationIssue]:
    """
    Detect potentially unsupported safety conclusions.

    These phrases are flagged for human review rather than
    automatically being treated as incorrect.
    """

    issues: list[ValidationIssue] = []

    text = generated_text.lower()

    for phrase in UNSUPPORTED_SAFETY_PHRASES:

        if phrase in text:

            issues.append(
                ValidationIssue(
                    issue_type="potential_safety_conclusion",
                    message=(
                        f"Generated text contains potentially "
                        f"unsupported safety language: '{phrase}'."
                    ),
                    severity="error",
                )
            )

    return issues


# ---------------------------------------------------------
# Evidence text checking
# ---------------------------------------------------------

def extract_evidence_strings(
    evidence: dict[str, Any],
) -> set[str]:
    """
    Collect meaningful textual values from the evidence.
    """

    values: set[str] = set()

    def collect(value: Any) -> None:

        if isinstance(value, str):

            cleaned = value.strip()

            if cleaned:
                values.add(cleaned.lower())

            return

        if isinstance(value, dict):

            for key, nested_value in value.items():

                # Keys themselves can represent meaningful terms.
                if isinstance(key, str):
                    values.add(
                        key.strip().lower()
                    )

                collect(nested_value)

            return

        if isinstance(value, (list, tuple)):

            for item in value:
                collect(item)

    collect(evidence)

    return values


# ---------------------------------------------------------
# Required section checking
# ---------------------------------------------------------

def check_empty_output(
    generated_text: str,
) -> list[ValidationIssue]:
    """Check whether the model generated any content."""

    if not generated_text.strip():

        return [
            ValidationIssue(
                issue_type="empty_output",
                message="The LLM generated an empty section.",
                severity="error",
            )
        ]

    return []


# ---------------------------------------------------------
# Main validation
# ---------------------------------------------------------

def validate_generated_section(
    generated_text: str,
    evidence: dict[str, Any],
) -> AIValidationResult:
    """
    Validate an LLM-generated report section.

    Checks:
    1. Empty output
    2. Unsupported numbers
    3. Potentially unsupported safety conclusions
    """

    issues: list[ValidationIssue] = []

    issues.extend(
        check_empty_output(
            generated_text
        )
    )

    issues.extend(
        check_numbers(
            generated_text,
            evidence
        )
    )

    issues.extend(
        check_unsupported_safety_language(
            generated_text
        )
    )

    has_errors = any(
        issue.severity == "error"
        for issue in issues
    )

    return AIValidationResult(
        valid=not has_errors,
        issues=issues,
        checked_numbers=extract_numbers(
            generated_text
        ),
    )


# ---------------------------------------------------------
# Human-readable output
# ---------------------------------------------------------

def print_validation_result(
    result: AIValidationResult,
) -> None:
    """Print validation results."""

    print("\n" + "=" * 60)
    print("AI OUTPUT VALIDATION")
    print("=" * 60)

    print(
        f"Status: {'PASSED' if result.valid else 'FLAGGED'}"
    )

    if result.checked_numbers:

        print("\nNumbers checked:")

        for number in result.checked_numbers:
            print(f"  - {number}")

    if result.issues:

        print("\nIssues:")

        for issue in result.issues:

            print(
                f"  [{issue.severity.upper()}] "
                f"{issue.message}"
            )

    else:

        print("\nNo validation issues detected.")

    print("=" * 60)