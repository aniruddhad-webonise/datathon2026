"""
Handoff payload builder for Layer 1 → Layer 2.

Produces structured output for downstream consumption.
"""

from datetime import datetime, timezone
from typing import Optional

from .schema import ExtractedSymptoms

SCHEMA_VERSION = "1.0"


def build_handoff(
    extracted: ExtractedSymptoms,
    priority_bucket: str,
    reasoning_summary: list[str],
    missing_information: Optional[list[str]] = None,
) -> dict:
    """
    Build the full handoff payload for downstream layers.

    Args:
        extracted: Validated symptom extraction
        priority_bucket: P0/P1/P2/P3
        reasoning_summary: Plain-language reasoning bullets
        missing_information: Optional follow-up questions (from followup_question)

    Returns:
        Handoff dict matching roadmap payload structure
    """
    missing = missing_information or []
    if extracted.followup_needed == "true" and extracted.followup_question:
        missing.append(extracted.followup_question)

    # P0 = not ready for Layer 2 (breast diagnostic workflow)
    handoff_ready = priority_bucket != "P0_not_applicable"

    return {
        "priority_bucket": priority_bucket,
        "reasoning_summary": reasoning_summary,
        "missing_information": missing,
        "handoff_ready": handoff_ready,
        "schema_version": SCHEMA_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "extracted_symptoms": extracted.model_dump(),
        # Placeholders for Layer 3
        "morphology_result": None,
        "recommended_next_steps": None,
    }
