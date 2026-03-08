"""Layer 3 — Diagnostic recommendation engine."""

from .morphology_bridge import get_morphology_inference, get_sample_features, get_test_sample_options
from .recommendation_mapper import recommend

__all__ = [
    "get_morphology_inference",
    "get_sample_features",
    "get_test_sample_options",
    "recommend",
]
