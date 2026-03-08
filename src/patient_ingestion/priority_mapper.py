"""
Deterministic priority mapping from extracted symptoms.

Implements docs/cvision_layer1_priority_mapping_spec.md.
Rule order: P0 → P1 → P2 → P3 (stronger rules first).
"""

from typing import Tuple

from .schema import ExtractedSymptoms

# Bucket identifiers (match spec)
P0 = "P0_not_applicable"
P1 = "P1_highest_review_priority"
P2 = "P2_expedited_review_priority"
P3 = "P3_routine_review_priority"


def assign_priority(extracted: ExtractedSymptoms) -> Tuple[str, list[str]]:
    """
    Assign priority bucket and reasoning summary from extracted symptoms.

    Same input → same output (deterministic). No LLM calls.

    Returns:
        (priority_bucket, reasoning_summary)
    """
    reasoning: list[str] = []

    # --- P0 screening ---
    if extracted.breast_related_complaint == "false":
        reasoning.append("The complaint does not appear to be breast-related.")
        reasoning.append("This case is marked for redirect; it is outside the scope of breast symptom triage.")
        return P0, reasoning

    if extracted.breast_related_complaint == "unclear":
        # Too vague to classify; treat as P0
        reasoning.append("The complaint is unclear or too general to classify as a breast-related concern.")
        reasoning.append("Consider asking the patient to describe their breast-related symptom more specifically.")
        return P0, reasoning

    # --- P1 rules (structural warning signs) ---
    if extracted.skin_change == "true":
        reasoning.append("Skin change (dimpling, pulling, puckering) is described.")
        reasoning.append("This is a structural warning feature that warrants highest review priority.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P1, reasoning

    if extracted.nipple_change == "true":
        reasoning.append("Nipple change (inversion, retraction) is described.")
        reasoning.append("This is a structural warning feature that warrants highest review priority.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P1, reasoning

    if extracted.discharge == "true":
        reasoning.append("Nipple discharge is described.")
        reasoning.append("This warrants highest review priority.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P1, reasoning

    if extracted.underarm_swelling == "true":
        reasoning.append("Underarm swelling or axillary lump is described.")
        reasoning.append("This is a structural concern that warrants highest review priority.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P1, reasoning

    # --- P1: Persistent concerning lump ---
    lump_present = extracted.lump_present == "true"
    duration_persistent = extracted.duration in ("few_weeks", "persistent")
    firm_or_hard = extracted.firmness in ("firm", "hard")

    if lump_present and duration_persistent and firm_or_hard:
        reasoning.append("A breast lump is described.")
        reasoning.append("The lump is described as firm or hard.")
        reasoning.append("The change appears to have persisted over time.")
        reasoning.append("Because the complaint describes a persistent, firm lump, this case is being prioritized for highest review.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P1, reasoning

    # --- P1: Multi-signal concern ---
    warning_signals = 0
    if firm_or_hard:
        warning_signals += 1
    if extracted.skin_change == "true":
        warning_signals += 1
    if extracted.nipple_change == "true":
        warning_signals += 1
    if extracted.discharge == "true":
        warning_signals += 1
    if extracted.underarm_swelling == "true":
        warning_signals += 1
    if duration_persistent:
        warning_signals += 1

    if lump_present and warning_signals >= 2:
        reasoning.append("A breast lump is described with multiple concerning features.")
        reasoning.append("This combination warrants highest review priority.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P1, reasoning

    # --- Vague lump → P3 (not P2) ---
    # Lump described but no firmness/shape detail and no other warning signs → routine priority
    no_warning_signs = (
        extracted.skin_change != "true"
        and extracted.nipple_change != "true"
        and extracted.discharge != "true"
        and extracted.underarm_swelling != "true"
    )
    firmness_unknown = extracted.firmness == "unknown"
    shape_unknown = extracted.shape_feel == "unknown"

    if lump_present and firmness_unknown and shape_unknown and no_warning_signs:
        reasoning.append("A breast lump or lump-like area is described.")
        reasoning.append("No firmness, shape, or other structural detail is provided.")
        reasoning.append("This case is assigned routine review priority; more detail would help refine urgency.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P3, reasoning

    # --- P2 rules ---
    if lump_present:
        reasoning.append("A breast lump is described.")
        if firm_or_hard:
            reasoning.append("The lump is described as firm or hard.")
        if duration_persistent:
            reasoning.append("The change appears to have persisted over time.")
        reasoning.append("Because the complaint describes a lump, this case is being prioritized for expedited review.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P2, reasoning

    # Persistent focal change (lump not explicit but duration + concerning)
    if duration_persistent and (firm_or_hard or extracted.shape_feel in ("uneven", "irregular")):
        reasoning.append("A localized breast change is described.")
        reasoning.append("The change appears to have persisted over time.")
        reasoning.append("This case is being prioritized for expedited review.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P2, reasoning

    # One warning feature but not P1
    if firm_or_hard or extracted.shape_feel in ("uneven", "irregular"):
        reasoning.append("The complaint describes a structural change.")
        reasoning.append("This case is being prioritized for expedited review.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P2, reasoning

    # Ambiguous but concerning (breast-related, incomplete) — only if we have at least one concerning signal
    has_concerning_signal = (
        lump_present
        or firm_or_hard
        or extracted.shape_feel in ("uneven", "irregular")
        or extracted.skin_change == "true"
        or extracted.nipple_change == "true"
        or extracted.discharge == "true"
        or extracted.underarm_swelling == "true"
    )
    if (
        has_concerning_signal
        and extracted.uncertainty_flag == "true"
        and extracted.extraction_completeness in ("medium", "low")
    ):
        reasoning.append("The complaint suggests breast-related concern but details are incomplete.")
        reasoning.append("This case is being prioritized for expedited review out of caution.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P2, reasoning

    # --- P3 fallback (pain only, vague, no structural concern) ---
    if extracted.pain_present == "true":
        reasoning.append("Soreness or tenderness is described.")
        reasoning.append("No clear lump or structural warning sign is described.")
        reasoning.append("This case is assigned routine review priority.")
        reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
        return P3, reasoning

    reasoning.append("The complaint does not describe strong structural concern signals.")
    reasoning.append("This case is assigned routine review priority.")
    reasoning.append("This priority reflects review urgency only and is not a diagnosis.")
    return P3, reasoning
