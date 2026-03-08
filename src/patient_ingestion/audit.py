"""
Audit logging for Layer 1 extraction and priority assignment.

Logs to logs/layer1_audit.jsonl for debugging and governance.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from .schema import ExtractedSymptoms

MODEL_VERSION = "gemini-2.5-pro"
PROMPT_VERSION = "1.0"


def log_extraction(
    remark: str,
    extracted: ExtractedSymptoms,
    priority_bucket: str,
    reasoning_summary: list[str],
    followup_used: bool = False,
) -> Path:
    """
    Append one extraction result to the audit log.

    Args:
        remark: Original patient remark
        extracted: Validated extraction
        priority_bucket: Assigned bucket
        reasoning_summary: Reasoning bullets
        followup_used: Whether a follow-up was shown

    Returns:
        Path to the log file
    """
    log_dir = Path(__file__).resolve().parent.parent.parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "layer1_audit.jsonl"

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "original_remark": remark[:500],  # Truncate very long remarks
        "extracted_symptoms": extracted.model_dump(),
        "assigned_bucket": priority_bucket,
        "reasoning_summary": reasoning_summary,
        "followup_used": followup_used,
        "model_version": MODEL_VERSION,
        "prompt_version": PROMPT_VERSION,
    }

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    return log_path
