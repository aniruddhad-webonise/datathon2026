"""
CVision Layer 1 — Patient Ingestion.

Extracts symptom signals from patient remarks and assigns review-priority buckets.
"""

from .handoff import build_handoff
from .pipeline import process_remark
from .priority_mapper import assign_priority
from .schema import ExtractedSymptoms

__all__ = [
    "ExtractedSymptoms",
    "assign_priority",
    "build_handoff",
    "process_remark",
]
