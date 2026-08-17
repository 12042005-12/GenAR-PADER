from __future__ import annotations

from pathlib import Path
from typing import Any

from .analysis import run_all_analysis
from .data_loader import load_data
from .generator import GeneratedReport, ReportGenerator
from .reviewer import ReportReviewer
from .validator import validate_dataset


class PADERPipeline:
    """Main pipeline for the PADER generation workflow."""

    def __init__(
        self,
        dataset_path: str | Path,
        report_generator: ReportGenerator | None = None,
        reviewer: ReportReviewer | None = None,
    ) -> None:

        self.dataset_path = Path(dataset_path)

        self.report_generator = (
            report_generator
            or ReportGenerator()
        )

        self.reviewer = (
            reviewer
            or ReportReviewer()
        )

        self.data = None
        self.validation_result = None
        self.analyses: dict[str, Any] = {}
        self.report: GeneratedReport | None = None
        self.review_results = {}

    def load(self):
        """Load the source dataset."""

        self.data = load_data(
            self.dataset_path
        )

        return self.data

    def validate(self):
        """Validate the loaded dataset."""

        if self.data is None:
            self.load()

        self.validation_result = validate_dataset(
            self.data
        )

        return self.validation_result

    def analyze(self):
        """Run deterministic statistical analysis."""

        if self.data is None:
            self.load()

        self.analyses = run_all_analysis(
            self.data
        )

        return self.analyses

    def generate_report(
        self,
        sections: list[str] | None = None,
        use_llm: bool = True,
    ) -> GeneratedReport:
        """Generate the requested report sections."""

        if not self.analyses:
            self.analyze()

        if use_llm:

            self.report = (
                self.report_generator.generate(
                    analyses=self.analyses,
                    sections=sections,
                )
            )

        else:

            self.report = (
                self.report_generator
                .generate_without_llm(
                    analyses=self.analyses,
                    sections=sections,
                )
            )

        return self.report

    def review_report(self) -> dict:
        """Review the generated report."""

        if self.report is None:
            raise ValueError(
                "Generate the report before reviewing it."
            )

        self.review_results = (
            self.reviewer.review_report(
                report=self.report,
                analyses=self.analyses,
            )
        )

        return self.review_results

    def run(
        self,
        sections: list[str] | None = None,
        use_llm: bool = True,
        review: bool = True,
    ) -> GeneratedReport:
        """Run the complete PADER pipeline."""

        validation = self.validate()

        if not validation.valid:

            errors = "\n".join(
                validation.errors
            )

            raise ValueError(
                "Dataset validation failed:\n"
                + errors
            )

        self.analyze()

        self.generate_report(
            sections=sections,
            use_llm=use_llm,
        )

        if review:
            self.review_report()

        return self.report

    def get_analysis(
        self,
        key: str,
    ) -> Any:
        """Return one analysis result."""

        return self.analyses.get(key)

    def get_report_section(
        self,
        section: str,
    ) -> str:
        """Return generated content for one section."""

        if self.report is None:
            return ""

        return self.report.get_section(
            section
        )