from __future__ import annotations

import json
from typing import Any


def build_evidence_packet(
    analyses: dict[str, Any],
) -> dict[str, Any]:
    """
    Build the approved evidence packet used by the
    report-generation layer.

    This layer does not create new statistics.
    It only organizes deterministic analysis results.
    """

    return {
        "source": "deterministic_analysis",
        "evidence": analyses,
    }


def evidence_for_section(
    analyses: dict[str, Any],
    section: str,
) -> dict[str, Any]:
    """
    Return only the evidence relevant to a report section.
    """

    if section == "Reporting Period":
        return {
            "reporting_period": analyses.get(
                "reporting_period",
                {},
            )
        }

    if section == "Narrative Summary and Analysis":
        return {
            "reporting_period": analyses.get(
                "reporting_period",
                {},
            ),
            "total_cases": analyses.get(
                "total_cases",
                {},
            ),
            "serious_cases": analyses.get(
                "serious_case_analysis",
                {},
            ),
            "reactions": analyses.get(
                "reactions",
                {},
            ),
            "outcomes": analyses.get(
                "outcomes",
                {},
            ),
        }

    if section == "Summary Analysis of Cases":
        return {
            "total_cases": analyses.get(
                "total_cases",
                {},
            ),
            "serious_cases": analyses.get(
                "serious_case_analysis",
                {},
            ),
            "demographics": analyses.get(
                "demographics",
                {},
            ),
            "countries": analyses.get(
                "countries",
                {},
            ),
            "outcomes": analyses.get(
                "outcomes",
                {},
            ),
        }

    if section == "Reaction / Adverse Event Analysis":
        return {
            "reactions": analyses.get(
                "reactions",
                {},
            ),
            "serious_reactions": analyses.get(
                "serious_reactions",
                {},
            ),
        }

    if section == "Serious Cases / 15-Day Alerts":
        return {
            "serious_cases": analyses.get(
                "serious_case_analysis",
                {},
            ),
            "serious_reactions": analyses.get(
                "serious_reactions",
                {},
            ),
        }

    if section == "Trends and Important Observations":
        return {
            "reporting_period": analyses.get(
                "reporting_period",
                {},
            ),
            "monthly_trends": analyses.get(
                "monthly_trends",
                {},
            ),
        }

    if section == "History of Actions":
        return {
            "history_of_actions": (
                "No regulatory or company action "
                "information was supplied in the "
                "deterministic analysis."
            )
        }

    if section == "Case Index / Listing":
        return {
            "case_index": (
                "Case-level listing information "
                "is not included in the deterministic "
                "analysis packet."
            )
        }

    return {
        "evidence": analyses,
    }


def evidence_to_json(
    evidence: dict[str, Any],
) -> str:
    """
    Convert evidence into JSON for the LLM prompt.
    """

    return json.dumps(
        evidence,
        indent=2,
        ensure_ascii=False,
        default=str,
    )


def build_section_evidence_json(
    analyses: dict[str, Any],
    section: str,
) -> str:
    """
    Build JSON evidence specifically for one
    report section.
    """

    evidence = evidence_for_section(
        analyses,
        section,
    )

    return evidence_to_json(evidence)