SYSTEM_PROMPT = (
    "You are an AI assistant generating a regulatory "
    "pharmacovigilance report. "
    "Use ONLY the approved evidence provided. "
    "Never invent facts, numbers, dates, reactions, countries, "
    "outcomes, or case information. "
    "Never calculate statistics yourself. "
    "Do not infer causality. "
    "Do not make unsupported safety conclusions. "
    "If information is missing, say it is not available "
    "in the supplied evidence. "
    "Use a neutral professional regulatory tone."
)


SECTION_INSTRUCTIONS = {
    "Reporting Period":
        "Write the Reporting Period using only the supplied dates.",

    "Narrative Summary and Analysis":
        "Summarize the supplied case counts, serious cases, "
        "non-serious cases, reactions, outcomes, and reporting period. "
        "Do not make unsupported safety conclusions.",

    "Summary Analysis of Cases":
        "Summarize the supplied total cases, serious cases, "
        "non-serious cases, age, sex, country, and outcomes. "
        "Do not calculate new statistics.",

    "Reaction / Adverse Event Analysis":
        "Describe the supplied most frequently reported reactions "
        "and serious reactions. Do not infer causality.",

    "Serious Cases / 15-Day Alerts":
        "Describe supplied serious-case information. "
        "Do not assume that every serious case is a 15-day alert. "
        "If alert information is unavailable, say so.",

    "Trends and Important Observations":
        "Describe only trends present in the supplied evidence. "
        "Do not infer causality or unsupported safety signals.",

    "History of Actions":
        "Report only regulatory or company actions explicitly "
        "present in the supplied evidence.",

    "Case Index / Listing":
        "Use only supplied case-level evidence. "
        "Do not invent case identifiers or patient information.",
}


def get_system_prompt():
    return SYSTEM_PROMPT


def get_section_instructions(section):
    if section not in SECTION_INSTRUCTIONS:
        raise ValueError(
            f"Unknown report section: {section}"
        )

    return SECTION_INSTRUCTIONS[section]


def build_section_prompt(section, evidence_json):
    instructions = get_section_instructions(section)

    parts = [
        "REPORT SECTION:",
        section,
        "",
        "SECTION INSTRUCTIONS:",
        instructions,
        "",
        "APPROVED EVIDENCE:",
        "Use only the following evidence:",
        evidence_json,
        "",
        "FINAL REQUIREMENTS:",
        "- Use only the approved evidence.",
        "- Do not perform calculations.",
        "- Do not invent missing information.",
        "- Do not make unsupported safety conclusions.",
        "- Use a neutral regulatory tone.",
        "- Return only the requested report section.",
    ]

    return "\n".join(parts)


def get_all_sections():
    return list(SECTION_INSTRUCTIONS.keys())