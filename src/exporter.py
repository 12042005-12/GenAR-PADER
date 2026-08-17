from __future__ import annotations

from pathlib import Path

from .generator import GeneratedReport


def export_report_txt(
    report: GeneratedReport,
    output_path: str | Path,
) -> Path:
    """
    Export the generated report as a plain-text file.
    """

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        for section, content in report.sections.items():

            file.write(
                f"{'=' * 70}\n"
            )

            file.write(
                f"{section}\n"
            )

            file.write(
                f"{'=' * 70}\n\n"
            )

            file.write(
                content.strip()
            )

            file.write(
                "\n\n"
            )

    return output_path


def export_report_markdown(
    report: GeneratedReport,
    output_path: str | Path,
) -> Path:
    """
    Export the generated report as Markdown.
    """

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:

        file.write(
            "# PADER Report\n\n"
        )

        for section, content in report.sections.items():

            file.write(
                f"## {section}\n\n"
            )

            file.write(
                content.strip()
            )

            file.write(
                "\n\n"
            )

    return output_path