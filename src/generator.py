from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .llm import LLMClient


@dataclass
class GeneratedReport:
    """Stores generated PADER report sections."""

    sections: dict[str, str] = field(default_factory=dict)

    def add_section(
        self,
        section: str,
        content: str,
    ) -> None:
        self.sections[section] = content

    def get_section(
        self,
        section: str,
    ) -> str:
        return self.sections.get(section, "")

    def to_dict(self) -> dict[str, str]:
        return dict(self.sections)


class ReportGenerator:
    """Generate PADER report sections."""

    DEFAULT_SECTIONS = [
        "Reporting Period",
        "Narrative Summary and Analysis",
        "Summary Analysis of Cases",
        "Reaction / Adverse Event Analysis",
        "Serious Cases / 15-Day Alerts",
        "Trends and Important Observations",
        "History of Actions",
        "Case Index / Listing",
    ]

    def __init__(
        self,
        llm_client: LLMClient | None = None,
    ) -> None:
        self.llm_client = llm_client
            

    def generate_section(
        self,
        section: str,
        analyses: dict[str, Any],
    ) -> str:
        """
        Generate a single report section using the LLM.
        """

        return self.llm_client.generate_section(
            section=section,
            analyses=analyses,
        )

    def generate(
        self,
        analyses: dict[str, Any],
        sections: list[str] | None = None,
    ) -> GeneratedReport:
        """
        Generate requested report sections using LLM.
        """

        requested_sections = (
            sections
            if sections
            else self.DEFAULT_SECTIONS
        )

        report = GeneratedReport()

        for section in requested_sections:

            content = self.generate_section(
                section=section,
                analyses=analyses,
            )

            report.add_section(
                section=section,
                content=content,
            )

        return report

    def generate_without_llm(
        self,
        analyses: dict[str, Any],
        sections: list[str] | None = None,
    ) -> GeneratedReport:
        """
        Generate deterministic report sections
        without making an API request.
        """

        requested_sections = (
            sections
            if sections
            else self.DEFAULT_SECTIONS
        )

        report = GeneratedReport()

        for section in requested_sections:

            content = self._build_deterministic_section(
                section,
                analyses,
            )

            report.add_section(
                section=section,
                content=content,
            )

        return report

    def _build_deterministic_section(
        self,
        section: str,
        analyses: dict[str, Any],
    ) -> str:
        """
        Build deterministic report content from
        calculated analysis results.
        """

        # ==================================================
        # 1. REPORTING PERIOD
        # ==================================================

        if section == "Reporting Period":

            period = analyses.get(
                "reporting_period",
                {},
            )

            start = period.get(
                "start_date",
                "Not available",
            )

            end = period.get(
                "end_date",
                "Not available",
            )

            return (
                f"The reporting period extends "
                f"from {start} to {end}."
            )

        # ==================================================
        # 2. NARRATIVE SUMMARY AND ANALYSIS
        # ==================================================

        if section == "Narrative Summary and Analysis":

            total_rows = analyses.get(
                "total_rows",
                {},
            ).get(
                "value",
                0,
            )

            total_cases = analyses.get(
                "total_cases",
                {},
            ).get(
                "value",
                0,
            )

            period = analyses.get(
                "reporting_period",
                {},
            )

            start = period.get(
                "start_date",
                "N/A",
            )

            end = period.get(
                "end_date",
                "N/A",
            )

            return (
                f"The safety database contained "
                f"{total_rows} source records representing "
                f"{total_cases} unique safety cases. "
                f"The reporting period covered "
                f"{start} through {end}."
            )

        # ==================================================
        # 3. SUMMARY ANALYSIS OF CASES
        # ==================================================

        if section == "Summary Analysis of Cases":

            total_rows = analyses.get(
                "total_rows",
                {},
            ).get(
                "value",
                0,
            )

            total_cases = analyses.get(
                "total_cases",
                {},
            ).get(
                "value",
                0,
            )

            serious = analyses.get(
                "serious_case_analysis",
                {},
            )

            serious_count = serious.get(
                "serious_cases",
                0,
            )

            non_serious_count = serious.get(
                "non_serious_cases",
                0,
            )

            unknown_count = serious.get(
                "unknown_cases",
                0,
            )

            serious_percentage = serious.get(
                "serious_percentage",
                0,
            )

            non_serious_percentage = serious.get(
                "non_serious_percentage",
                0,
            )

            return (
                f"A total of {total_cases} unique cases "
                f"were identified from {total_rows} source "
                f"records. Of these, {serious_count} cases "
                f"({serious_percentage}%) were classified "
                f"as serious and {non_serious_count} case "
                f"({non_serious_percentage}%) was classified "
                f"as non-serious. "
                f"{unknown_count} case(s) had an unknown "
                f"seriousness classification."
            )

        # ==================================================
        # 4. REACTION / ADVERSE EVENT ANALYSIS
        # ==================================================

        if section == "Reaction / Adverse Event Analysis":

            reactions = analyses.get(
                "reactions",
                {},
            ).get(
                "reactions",
                [],
            )

            serious_reactions = analyses.get(
                "serious_reactions",
                {},
            ).get(
                "reactions",
                [],
            )

            if not reactions:

                return (
                    "No reaction frequency information "
                    "was available."
                )

            lines = [
                "Most frequently reported reactions:"
            ]

            for item in reactions[:10]:

                value = item.get(
                    "value",
                    "Unknown",
                )

                count = item.get(
                    "count",
                    0,
                )

                lines.append(
                    f"- {value}: {count} cases"
                )

            if serious_reactions:

                lines.append("")
                lines.append(
                    "Most frequently reported serious reactions:"
                )

                for item in serious_reactions[:10]:

                    value = item.get(
                        "value",
                        "Unknown",
                    )

                    count = item.get(
                        "count",
                        0,
                    )

                    lines.append(
                        f"- {value}: {count} cases"
                    )

            return "\n".join(lines)

        # ==================================================
        # 5. SERIOUS CASES / 15-DAY ALERTS
        # ==================================================

        if section == "Serious Cases / 15-Day Alerts":

            serious = analyses.get(
                "serious_case_analysis",
                {},
            )

            alerts = analyses.get(
                "fifteen_day_alerts",
                {},
            )

            serious_count = serious.get(
                "serious_cases",
                0,
            )

            total_cases = serious.get(
                "total_cases",
                0,
            )

            serious_percentage = serious.get(
                "serious_percentage",
                0,
            )

            non_serious_count = serious.get(
                "non_serious_cases",
                0,
            )

            alert_count = alerts.get(
                "alert_cases",
                0,
            )

            alert_percentage = alerts.get(
                "alert_percentage",
                0,
            )

            non_alert_count = alerts.get(
                "non_alert_cases",
                0,
            )

            return (
                f"Serious cases: {serious_count} of "
                f"{total_cases} cases "
                f"({serious_percentage}%).\n\n"
                f"Non-serious cases: "
                f"{non_serious_count}.\n\n"
                f"Expedited (15-day) alert cases: "
                f"{alert_count} "
                f"({alert_percentage}%).\n\n"
                f"Non-alert cases: "
                f"{non_alert_count}."
            )

        # ==================================================
        # 6. TRENDS AND IMPORTANT OBSERVATIONS
        # ==================================================

        if section == "Trends and Important Observations":

            trends = analyses.get(
                "monthly_trends",
                {},
            ).get(
                "monthly_counts",
                [],
            )

            countries = analyses.get(
                "countries",
                {},
            ).get(
                "countries",
                [],
            )

            demographics = analyses.get(
                "demographics",
                {},
            )

            sex_distribution = demographics.get(
                "sex_distribution",
                [],
            )

            age_distribution = demographics.get(
                "age_distribution",
                [],
            )

            lines: list[str] = []

            # Monthly trends
            if trends:

                lines.append(
                    "Monthly case counts were:"
                )

                for item in trends:

                    month = item.get(
                        "month",
                        "Unknown",
                    )

                    count = item.get(
                        "count",
                        0,
                    )

                    lines.append(
                        f"- {month}: {count} cases"
                    )

            # Countries
            if countries:

                lines.append("")
                lines.append(
                    "Top reporting countries:"
                )

                for item in countries[:10]:

                    value = item.get(
                        "value",
                        "Unknown",
                    )

                    count = item.get(
                        "count",
                        0,
                    )

                    lines.append(
                        f"- {value}: {count} cases"
                    )

            # Sex
            if sex_distribution:

                lines.append("")
                lines.append(
                    "Sex distribution:"
                )

                for item in sex_distribution:

                    value = item.get(
                        "value",
                        "Unknown",
                    )

                    count = item.get(
                        "count",
                        0,
                    )

                    lines.append(
                        f"- {value}: {count} cases"
                    )

            # Age groups
            if age_distribution:

                lines.append("")
                lines.append(
                    "Age-group distribution:"
                )

                for item in age_distribution:

                    value = item.get(
                        "value",
                        "Unknown",
                    )

                    count = item.get(
                        "count",
                        0,
                    )

                    lines.append(
                        f"- {value}: {count} cases"
                    )

            if not lines:

                return (
                    "No valid trend or demographic "
                    "information was available."
                )

            return "\n".join(lines)

        # ==================================================
        # 7. HISTORY OF ACTIONS
        # ==================================================

        if section == "History of Actions":

            return (
                "No regulatory or company action "
                "information was available in the "
                "provided dataset."
            )

        # ==================================================
        # 8. CASE INDEX / LISTING
        # ==================================================

        if section == "Case Index / Listing":

            case_index = analyses.get(
                "case_index",
                {},
            )

            total_unique_cases = case_index.get(
                "total_unique_cases",
                analyses.get(
                    "total_cases",
                    {},
                ).get(
                    "value",
                    0,
                ),
            )

            displayed_cases = case_index.get(
                "displayed_cases",
                0,
            )

            cases = case_index.get(
                "cases",
                [],
            )

            lines = [
                f"Displaying {displayed_cases} of "
                f"{total_unique_cases} unique cases.",
                "",
                "| Case ID | Country | Serious | Reaction |",
                "|---|---|---|---|",
            ]

            for case in cases[:20]:

                case_id = case.get(
                    "safetyreportid",
                    "Unknown",
                )

                country = case.get(
                    "occurcountry",
                    "Unknown",
                )

                serious_value = case.get(
                    "serious",
                    "Unknown",
                )

                reaction = case.get(
                    "patient_reaction_reactionmeddrapt",
                    "Unknown",
                )

                lines.append(
                    f"| {case_id} | "
                    f"{country} | "
                    f"{serious_value} | "
                    f"{reaction} |"
                )

            return "\n".join(lines)

        # ==================================================
        # UNKNOWN SECTION
        # ==================================================

        return (
            f"No deterministic content is available "
            f"for the section '{section}'."
        )