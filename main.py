from __future__ import annotations

import argparse
from pathlib import Path

from src.config import DEFAULT_DATASET
from src.pipeline import PADERPipeline
from src.exporter import (
    export_report_txt,
    export_report_markdown,
)


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Automated PADER Generation Pipeline"
    )

    parser.add_argument(
        "--dataset",
        type=str,
        default=str(DEFAULT_DATASET),
        help="Path to input dataset",
    )

    parser.add_argument(
        "--section",
        type=str,
        action="append",
        help="Report section to generate",
    )

    parser.add_argument(
        "--no-review",
        action="store_true",
        help="Skip report review",
    )

    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Generate report without OpenAI",
    )

    parser.add_argument(
        "--output",
        type=str,
        default="output/pader_report.txt",
        help="Output text report path",
    )

    parser.add_argument(
        "--markdown",
        action="store_true",
        help="Also generate Markdown report",
    )

    return parser.parse_args()


def print_validation(pipeline):
    result = pipeline.validation_result

    print("\n" + "=" * 70)
    print("PADER DATASET VALIDATION")
    print("=" * 70)

    print(
        "Status:",
        "PASSED" if result.valid else "FAILED",
    )

    print(
        f"Rows: {result.statistics.get('row_count', 0)}"
    )

    print(
        f"Columns: {result.statistics.get('column_count', 0)}"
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


def print_report(report):
    print("\n" + "=" * 70)
    print("GENERATED PADER REPORT")
    print("=" * 70)

    for section, content in report.sections.items():
        print(f"\n### {section}\n")
        print(content)

    print("\n" + "=" * 70)


def print_review(pipeline):
    print("\n" + "=" * 70)
    print("PADER REPORT REVIEW")
    print("=" * 70)

    for section, result in pipeline.review_results.items():

        status = (
            "PASSED"
            if result.passed
            else "FAILED"
        )

        print(f"\n{section}: {status}")

        for warning in result.warnings:
            print(f"  WARNING: {warning}")

        for error in result.errors:
            print(f"  ERROR: {error}")

    print("\n" + "=" * 70)


def main():
    args = parse_arguments()

    dataset_path = Path(args.dataset)

    print("\nStarting PADER pipeline...")
    print(f"Dataset: {dataset_path}")

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    pipeline = PADERPipeline(
        dataset_path=dataset_path
    )

    # -----------------------------
    # Validation
    # -----------------------------

    print("\nLoading and validating dataset...")

    validation = pipeline.validate()

    print_validation(pipeline)

    if not validation.valid:
        print(
            "\nPipeline stopped because "
            "dataset validation failed."
        )
        return 1

    # -----------------------------
    # Analysis
    # -----------------------------

    print("\nRunning deterministic analysis...")

    pipeline.analyze()

    print(
        "Analysis completed successfully."
    )

    # -----------------------------
    # Sections
    # -----------------------------

    sections = args.section

    if sections:
        print("\nRequested sections:")

        for section in sections:
            print(f"- {section}")

    else:
        print(
            "\nNo specific section supplied. "
            "Generating default sections."
        )

    # -----------------------------
    # Generation
    # -----------------------------

    use_llm = not args.no_llm

    if use_llm:
        print(
            "\nLLM generation enabled."
        )
    else:
        print(
            "\nLLM generation disabled."
        )
        print(
            "Using deterministic generation."
        )

    report = pipeline.generate_report(
        sections=sections,
        use_llm=use_llm,
    )

    # -----------------------------
    # Review
    # -----------------------------

    if args.no_review:

        print(
            "\nReport review skipped."
        )

    else:

        print(
            "\nRunning report review..."
        )

        pipeline.review_report()

        print_review(pipeline)

    # -----------------------------
    # Display
    # -----------------------------

    print_report(report)

    # -----------------------------
    # Export TXT
    # -----------------------------

    output_path = export_report_txt(
        report,
        args.output,
    )

    print(
        f"\nTXT report saved to: "
        f"{output_path}"
    )

    # -----------------------------
    # Export Markdown
    # -----------------------------

    if args.markdown:

        markdown_path = Path(
            args.output
        ).with_suffix(".md")

        export_report_markdown(
            report,
            markdown_path,
        )

        print(
            f"Markdown report saved to: "
            f"{markdown_path}"
        )

    print(
        "\nPipeline completed successfully."
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())