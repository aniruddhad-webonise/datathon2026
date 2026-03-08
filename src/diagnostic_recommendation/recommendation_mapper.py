"""
Layer 3 recommendation mapper: priority + malignancy probability + clinical context → diagnostic pathway.

Deterministic rules; no LLM. See docs/cvision_layer3_recommendation_spec.md.
"""

from typing import Optional

DISCLAIMER = (
    "This recommendation is decision-support only and must be interpreted by a qualified clinician."
)

# Reasoning bullets per recommendation code
REASONING_TEMPLATES = {
    "R1": [
        "Symptom priority and/or morphology evidence warrant specialist review.",
        "A specialist breast clinic can coordinate further diagnostic workup.",
        "This ensures appropriate follow-through based on the full clinical picture.",
    ],
    "R2": [
        "Morphology features indicate intermediate malignancy probability.",
        "Targeted breast ultrasound helps determine cystic vs solid lesion structure.",
        "Imaging results guide whether biopsy may be needed.",
    ],
    "R3": [
        "Morphology features indicate structural evaluation is warranted.",
        "Diagnostic mammography or tomosynthesis can characterize the lesion.",
        "Imaging results guide next diagnostic steps.",
    ],
    "R4": [
        "Morphology features are strongly suggestive of concern.",
        "Image-guided core needle biopsy provides tissue confirmation.",
        "Pathology results guide definitive management.",
    ],
    "R5": [
        "Prior imaging or pathology exists; correlation is needed.",
        "Imaging–pathology correlation helps reconcile findings.",
        "This ensures consistent interpretation before next steps.",
    ],
    "R6": [
        "Malignancy probability is low and no strong structural red flags are present.",
        "Lower-intensity reassessment or clinician-confirmed follow-up may be appropriate.",
        "This is a prototype recommendation; timing must be confirmed by a clinician.",
    ],
}

RECOMMENDATION_LABELS = {
    "R1": "Specialist Breast Clinic Review",
    "R2": "Targeted Breast Ultrasound",
    "R3": "Diagnostic Mammography / Tomosynthesis",
    "R4": "Image-Guided Core Needle Biopsy",
    "R5": "Imaging–Pathology Correlation",
    "R6": "Lower-intensity reassessment / clinician-confirmed follow-up",
}

P0_MESSAGE = (
    "Layer 3 recommendation not applicable — complaint not related to breast diagnostic workflow."
)

P1 = "P1_highest_review_priority"
P2 = "P2_expedited_review_priority"
P3 = "P3_routine_review_priority"
P0 = "P0_not_applicable"


def _choose_imaging(
    age: Optional[int],
    pregnancy_status: Optional[str],
) -> tuple[str, Optional[str]]:
    """
    Choose R2 (ultrasound) vs R3 (mammography) based on age and pregnancy.
    Returns (code, optional_context_reasoning).
    """
    if pregnancy_status in ("pregnant", "lactating"):
        return "R2", "Pregnancy or lactation favors ultrasound as the initial imaging modality."
    if age is not None and age < 30:
        return "R2", "Younger age (<30) favors ultrasound as first-line imaging."
    if age is not None and age >= 40:
        return "R3", "Patient age (≥40) supports mammography as the imaging modality."
    return "R2", None  # Default to ultrasound when age unknown


def _build_response(code: str, extra_reasoning: Optional[list[str]] = None) -> dict:
    reasoning = REASONING_TEMPLATES[code].copy()
    if extra_reasoning:
        reasoning = extra_reasoning + reasoning
    return {
        "recommendation_code": code,
        "recommendation_label": RECOMMENDATION_LABELS[code],
        "reasoning": reasoning,
        "disclaimer": DISCLAIMER,
        "not_applicable": False,
    }


def recommend(
    priority_bucket: Optional[str],
    malignancy_probability: float,
    top_morphology_features: Optional[list] = None,
    age: Optional[int] = None,
    pregnancy_status: Optional[str] = None,
    prior_imaging_status: Optional[str] = None,
    prior_biopsy_status: Optional[str] = None,
    **kwargs: object,
) -> dict:
    """
    Map priority + malignancy probability + clinical context to a diagnostic recommendation.

    Args:
        priority_bucket: P0/P1/P2/P3 or None (no Layer 1 mode)
        malignancy_probability: 0–1
        top_morphology_features: Optional; for reasoning
        age, pregnancy_status, prior_imaging_status, prior_biopsy_status: Optional context

    Returns:
        dict with recommendation_code, recommendation_label, reasoning, disclaimer, not_applicable
    """
    # P0: not applicable
    if priority_bucket == P0:
        return {
            "recommendation_code": None,
            "recommendation_label": None,
            "reasoning": [P0_MESSAGE],
            "disclaimer": DISCLAIMER,
            "not_applicable": True,
        }

    effective_priority = priority_bucket if priority_bucket != P0 else None
    prob = malignancy_probability

    # --- R5: Imaging–Pathology Correlation (check before other rules) ---
    prior_imaging_exists = prior_imaging_status in ("ultrasound_completed", "mammography_completed")
    prior_fna = prior_biopsy_status == "fna_performed"
    prior_core_biopsy = prior_biopsy_status == "core_biopsy_performed"
    morphology_concerning = prob >= 0.50

    # Prior imaging exists and morphology concerning → R5
    if prior_imaging_exists and morphology_concerning:
        return _build_response("R5", ["Prior imaging has been performed; correlation with morphology is needed."])

    # FNA done and evidence discordant: (high priority + low prob) or (low priority + high prob)
    discordant = (
        (effective_priority in (P1, P2) and prob < 0.50)
        or (effective_priority in (P3, None) and prob >= 0.80)
    )
    if prior_fna and discordant:
        return _build_response("R5", ["FNA has been performed; findings appear discordant with symptom priority — correlation is needed."])

    # Core biopsy done and morphology still concerning → R5
    if prior_core_biopsy and morphology_concerning:
        return _build_response("R5", ["Core biopsy has been performed; imaging–pathology correlation may be needed."])

    # --- Priority low but morphology highly suspicious → R1 ---
    if effective_priority in (P2, P3, None) and prob >= 0.80:
        return _build_response("R1")

    # --- P1 + high prob → R4 (core biopsy) ---
    if effective_priority == P1 and prob >= 0.80:
        return _build_response("R4")

    # --- P1, P2 + mid prob → R2 or R3 (age/pregnancy) ---
    if effective_priority in (P1, P2) and 0.50 <= prob < 0.80:
        code, ctx = _choose_imaging(age, pregnancy_status)
        extra = [ctx] if ctx else None
        return _build_response(code, extra)

    # --- P3 + mid prob → R2 or R3 (age/pregnancy) ---
    if effective_priority == P3 and 0.50 <= prob < 0.80:
        code, ctx = _choose_imaging(age, pregnancy_status)
        extra = [ctx] if ctx else None
        return _build_response(code, extra)

    # --- P3 + low prob → R6 ---
    if effective_priority == P3 and prob < 0.50:
        return _build_response("R6")

    # --- No Layer 1 mode: base on prob + age/pregnancy when imaging choice ---
    if effective_priority is None:
        if prob >= 0.80:
            return _build_response("R1")
        if 0.50 <= prob < 0.80:
            code, ctx = _choose_imaging(age, pregnancy_status)
            extra = [ctx] if ctx else None
            return _build_response(code, extra)
        return _build_response("R6")

    # --- Default: conservative fallback ---
    if prob < 0.30:
        return _build_response("R6")
    return _build_response("R1")
