"""
Pydantic schema for Layer 1 symptom extraction.

Matches docs/cvision_layer1_patient_ingestion_schema.md.
LLM returns JSON with string values; we validate and coerce to allowed enums.
"""

from typing import Literal, Optional

from pydantic import BaseModel, Field


# Enum literals from schema doc
BreastRelated = Literal["true", "false", "unclear"]
TriState = Literal["true", "false", "unknown"]
Firmness = Literal["soft", "smooth", "firm", "hard", "unknown"]
ShapeFeel = Literal["smooth", "rounded", "uneven", "irregular", "unknown"]
Duration = Literal["recent", "few_days", "few_weeks", "persistent", "unknown"]
Laterality = Literal["left", "right", "bilateral", "unknown"]
LocationDetail = Literal[
    "near_nipple", "outer_side", "upper_outer", "underarm", "general_breast", "unknown"
]
Completeness = Literal["high", "medium", "low"]
BoolLike = Literal["true", "false"]


class ExtractedSymptoms(BaseModel):
    """Structured symptom extraction from a patient remark."""

    breast_related_complaint: BreastRelated = Field(
        description="Whether the complaint is breast-related"
    )
    lump_present: TriState = Field(description="Whether a lump or mass is described")
    pain_present: TriState = Field(description="Whether pain/soreness/tenderness is described")
    firmness: Firmness = Field(description="Described feel of lump/area")
    shape_feel: ShapeFeel = Field(description="Described shape or surface feel")
    skin_change: TriState = Field(description="Dimpling, puckering, pulling, redness")
    nipple_change: TriState = Field(description="Nipple inversion, retraction, change")
    discharge: TriState = Field(description="Nipple discharge described")
    underarm_swelling: TriState = Field(description="Swelling or lump under arm")
    duration: Duration = Field(description="How long the complaint has been present")
    laterality: Laterality = Field(description="Which side is mentioned")
    location_detail: LocationDetail = Field(description="More specific location")
    uncertainty_flag: BoolLike = Field(description="Meaningful ambiguity or contradiction")
    extraction_completeness: Completeness = Field(
        description="How complete the extracted picture is"
    )
    followup_needed: BoolLike = Field(
        description="Whether one follow-up question should be asked"
    )
    followup_question: Optional[str] = Field(
        default=None,
        description="Single follow-up question if needed",
    )

    def is_breast_related(self) -> bool:
        """True if complaint is breast-related (not P0)."""
        return self.breast_related_complaint == "true"

    def lump_present_bool(self) -> bool:
        """True if lump is explicitly present."""
        return self.lump_present == "true"

    def skin_change_bool(self) -> bool:
        """True if skin change is described."""
        return self.skin_change == "true"

    def nipple_change_bool(self) -> bool:
        """True if nipple change is described."""
        return self.nipple_change == "true"

    def discharge_bool(self) -> bool:
        """True if discharge is described."""
        return self.discharge == "true"

    def underarm_swelling_bool(self) -> bool:
        """True if underarm swelling is described."""
        return self.underarm_swelling == "true"
