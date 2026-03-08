"""
End-to-end pipeline: remark → extraction → priority → handoff + audit.
"""

from .audit import log_extraction
from .extractor import extract_symptoms
from .handoff import build_handoff
from .priority_mapper import assign_priority


def process_remark(remark: str) -> dict:
    """
    Full Layer 1 pipeline: extract, assign priority, build handoff, log.

    Args:
        remark: Free-text patient complaint

    Returns:
        Handoff payload (priority_bucket, reasoning_summary, etc.)
    """
    extracted = extract_symptoms(remark)
    priority_bucket, reasoning_summary = assign_priority(extracted)
    handoff = build_handoff(extracted, priority_bucket, reasoning_summary)

    log_extraction(
        remark=remark,
        extracted=extracted,
        priority_bucket=priority_bucket,
        reasoning_summary=reasoning_summary,
        followup_used=extracted.followup_needed == "true",
    )

    return handoff
