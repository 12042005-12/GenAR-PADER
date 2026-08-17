from __future__ import annotations

from typing import Any

from openai import OpenAI

from .config import OPENAI_API_KEY, OPENAI_MODEL
from .evidence import build_section_evidence_json
from .prompts import build_section_prompt


class LLMClient:
    """Client for generating report sections with OpenAI."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:

        self.api_key = (
            api_key
            or OPENAI_API_KEY
        )

        self.model = (
            model
            or OPENAI_MODEL
        )

        if not self.api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured."
            )

        self.client = OpenAI(
            api_key=self.api_key
        )

    def generate_section(
        self,
        section: str,
        analyses: dict[str, Any],
    ) -> str:
        """
        Generate one report section using only
        the supplied deterministic evidence.
        """

        evidence_json = (
            build_section_evidence_json(
                analyses,
                section,
            )
        )

        prompt = build_section_prompt(
            section=section,
            evidence=evidence_json,
        )

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )

        text = response.output_text

        if not text or not text.strip():
            raise ValueError(
                f"OpenAI returned an empty response "
                f"for section: {section}"
            )

        return text.strip()

    def generate(
        self,
        section: str,
        analyses: dict[str, Any],
    ) -> str:
        """Alias for generate_section."""

        return self.generate_section(
            section,
            analyses,
        )

    def test_connection(self) -> bool:
        """Test whether the configured OpenAI API key works."""

        try:

            response = self.client.responses.create(
                model=self.model,
                input="Reply with the word OK.",
            )

            return bool(
                response.output_text
                and response.output_text.strip()
            )

        except Exception as exc:

            print(
                f"OpenAI connection test failed: {exc}"
            )

            return False