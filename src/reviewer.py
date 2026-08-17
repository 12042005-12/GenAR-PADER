from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ReviewResult:
    """Result of reviewing a generated report."""

    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checks: dict[str, bool] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "passed": self.passed,
            "errors": self.errors,
            "warnings": self.warnings,
            "checks": self.checks,
        }


class ReportReviewer:
    """Perform deterministic quality checks on report sections."""

    def review_section(
        self,
        section: str,
        content: str,
        analyses: dict[str, Any],
    ) -> ReviewResult:
        errors: list[str] = []
        warnings: list[str] = []
        checks: dict[str, bool] = {}

        # Check 1: content exists
        has_content = bool(
            content and content.strip()
        )

        checks["has_content"] = has_content

        if not has_content:
            errors.append(
                f"Section '{section}' is empty."
            )

        # Check 2: avoid obvious placeholders
        placeholders = [
            "[INSERT]",
            "[TODO]",
            "TBD",
            "PLACEHOLDER",
            "<insert",
        ]

        has_placeholder = any(
            value.lower() in content.lower()
            for value in placeholders
        )

        checks["no_placeholders"] = (
            not has_placeholder
        )

        if has_placeholder:
            warnings.append(
                f"Section '{section}' contains "
                "a possible placeholder."
            )

        # Check 3: Reporting Period
        if section == "Reporting Period":

            period = analyses.get(
                "reporting_period",
                {},
            )

            start = period.get(
                "start_date"
            )

            end = period.get(
                "end_date"
            )

            dates_present = bool(
                start
                and end
            )

            checks["dates_available"] = (
                dates_present
            )

            if not dates_present:
                warnings.append(
                    "Reporting period dates "
                    "are unavailable."
                )

            else:

                if (
                    str(start) not in content
                    or str(end) not in content
                ):
                    warnings.append(
                        "Generated reporting-period "
                        "text does not contain the "
                        "calculated start and end dates."
                    )

        # Check 4: total case count
        if section in {
            "Summary Analysis of Cases",
            "Narrative Summary and Analysis",
        }:

            total = analyses.get(
                "total_cases",
                {},
            ).get(
                "value"
            )

            if total is not None:

                count_present = (
                    str(total)
                    in content
                )

                checks["total_case_count_present"] = (
                    count_present
                )

                if not count_present:
                    warnings.append(
                        "The calculated total case "
                        "count was not found in "
                        "the generated text."
                    )

        # Overall status
        passed = len(errors) == 0

        return ReviewResult(
            passed=passed,
            errors=errors,
            warnings=warnings,
            checks=checks,
        )

    def review_report(
        self,
        report,
        analyses: dict[str, Any],
    ) -> dict[str, ReviewResult]:
        """Review every generated section."""

        results = {}

        for section, content in report.sections.items():

            results[section] = (
                self.review_section(
                    section=section,
                    content=content,
                    analyses=analyses,
                )
            )

        return results

    @staticmethod
    def print_results(
        results: dict[str, ReviewResult],
    ) -> None:
        """Print review results."""

        print("\n" + "=" * 70)
        print("PADER REPORT REVIEW")
        print("=" * 70)

        for section, result in results.items():

            status = (
                "PASSED"
                if result.passed
                else "FAILED"
            )

            print(
                f"\n{section}: {status}"
            )

            for warning in result.warnings:
                print(
                    f"  WARNING: {warning}"
                )

            for error in result.errors:
                print(
                    f"  ERROR: {error}"
                )

        print("\n" + "=" * 70)