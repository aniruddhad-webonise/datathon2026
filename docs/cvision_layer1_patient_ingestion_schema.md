# CVision — Layer 1 Patient Ingestion Schema
## Structured Extraction Contract for Patient Remark Intake
### Version 1.0

## Purpose
This document defines the **structured schema** used by **Layer 1** of the CVision system.

Layer 1 reads a patient free-text complaint and converts it into a validated symptom object that can be used by:

1. the **priority mapper**
2. the **reasoning generator**
3. the **handoff serializer**
4. later audit / evaluation workflows

This schema is the **contract** between the LLM-based extraction step and the deterministic priority assignment logic.

---

# 1. Why this schema exists

Without a schema, the LLM could return:
- inconsistent wording
- extra fields
- missing keys
- vague summaries instead of structured data
- unstable outputs across similar cases

With a schema, the pipeline becomes:

```text
patient remark
→ LLM extraction
→ validated structured schema
→ deterministic priority mapping
→ reasoning + handoff
```

This makes Layer 1:
- more consistent
- easier to debug
- easier to evaluate
- safer medically
- easier to connect to Layer 2 and Layer 3

---

# 2. Layer 1 role in the full system

The full CVision system is:

```text
Patient remark
→ Layer 1: patient ingestion + priority triage
→ black-box diagnostic analysis
→ Layer 2: morphology-based benign/malignant inference
→ Layer 3: recommended next diagnostic steps
```

Layer 1 does **not** diagnose cancer.  
It only:
- extracts symptom signals from patient text
- assigns a review-priority bucket
- prepares a structured handoff for downstream layers

---

# 3. Schema design principles

## 3.1 Keep fields clinically relevant
Only include fields that matter for:
- symptom interpretation
- review priority
- handoff reasoning

## 3.2 Keep values controlled
Use enums and booleans wherever possible.

## 3.3 Preserve uncertainty
Use `unknown`, `unclear`, or flags where the text does not support a confident extraction.

## 3.4 Separate extraction from interpretation
The schema stores **what was said or implied**, not the final priority decision.

## 3.5 Support future extensibility
The schema should remain compatible with:
- better triage logic
- Layer 2 handoff
- Layer 3 recommendations
- clinician-facing summaries

---

# 4. Schema object

## Canonical schema

```json
{
  "breast_related_complaint": "true",
  "lump_present": "true",
  "pain_present": "false",
  "firmness": "firm",
  "shape_feel": "unknown",
  "skin_change": "false",
  "nipple_change": "false",
  "discharge": "false",
  "underarm_swelling": "false",
  "duration": "few_weeks",
  "laterality": "right",
  "location_detail": "outer_side",
  "uncertainty_flag": "false",
  "extraction_completeness": "high",
  "followup_needed": "false",
  "followup_question": null
}
```

---

# 5. Field definitions

## 5.1 `breast_related_complaint`
**Type:** enum  
**Allowed values:** `true`, `false`, `unclear`

**Meaning:**  
Whether the remark is clearly about a breast-related concern.

**Examples:**
- “I found a lump in my right breast.” → `true`
- “I have shoulder pain and a headache.” → `false`
- “Something feels off near my chest.” → `unclear`

**Why it matters:**  
Used for `P0_not_applicable` routing.

---

## 5.2 `lump_present`
**Type:** enum  
**Allowed values:** `true`, `false`, `unknown`

**Meaning:**  
Whether the patient describes a lump, lump-like area, firm area, swelling, or localized mass.

**Examples:**
- “I noticed a lump…” → `true`
- “I feel soreness but no lump.” → `false`
- vague complaint with no lump mention → `unknown`

**Why it matters:**  
One of the strongest signals affecting priority.

---

## 5.3 `pain_present`
**Type:** enum  
**Allowed values:** `true`, `false`, `unknown`

**Meaning:**  
Whether pain, soreness, or tenderness is described.

**Examples:**
- “It feels tender.” → `true`
- “No pain, just a lump.” → `false`
- no pain mention → `unknown`

**Why it matters:**  
Pain alone is non-specific, but still useful context.

---

## 5.4 `firmness`
**Type:** enum  
**Allowed values:** `soft`, `smooth`, `firm`, `hard`, `unknown`

**Meaning:**  
The described feel of the lump or area.

**Examples:**
- “firm lump” → `firm`
- “hard knot” → `hard`
- “soft swelling” → `soft`

**Why it matters:**  
Firm/hard findings raise review priority more than vague tenderness alone.

---

## 5.5 `shape_feel`
**Type:** enum  
**Allowed values:** `smooth`, `rounded`, `uneven`, `irregular`, `unknown`

**Meaning:**  
How the patient describes the shape or surface feel.

**Examples:**
- “feels smooth” → `smooth`
- “feels uneven” → `uneven`
- “irregular” → `irregular`

**Why it matters:**  
Useful supporting signal, especially for reasoning.

---

## 5.6 `skin_change`
**Type:** enum  
**Allowed values:** `true`, `false`, `unknown`

**Meaning:**  
Whether the patient describes dimpling, puckering, pulling, redness, rash-like change, or abnormal skin thickening.

**Examples:**
- “the skin looks pulled in” → `true`
- “no skin change” → `false`

**Why it matters:**  
Structural warning feature with higher triage importance.

---

## 5.7 `nipple_change`
**Type:** enum  
**Allowed values:** `true`, `false`, `unknown`

**Meaning:**  
Whether the patient describes nipple inversion, retraction, or change in appearance.

**Examples:**
- “my nipple looks different / pulled inward” → `true`

**Why it matters:**  
Structural warning feature.

---

## 5.8 `discharge`
**Type:** enum  
**Allowed values:** `true`, `false`, `unknown`

**Meaning:**  
Whether nipple discharge is described.

**Why it matters:**  
Can increase review priority, handled conservatively.

---

## 5.9 `underarm_swelling`
**Type:** enum  
**Allowed values:** `true`, `false`, `unknown`

**Meaning:**  
Whether swelling or a lump under the arm / in the axilla is described.

**Why it matters:**  
Strong structural concern signal.

---

## 5.10 `duration`
**Type:** enum  
**Allowed values:** `recent`, `few_days`, `few_weeks`, `persistent`, `unknown`

**Meaning:**  
How long the complaint has been present.

**Examples:**
- “started recently” → `recent`
- “for a few days” → `few_days`
- “for a few weeks” → `few_weeks`
- “has not gone away” → `persistent`

**Why it matters:**  
Persistence strengthens concern and can change priority.

---

## 5.11 `laterality`
**Type:** enum  
**Allowed values:** `left`, `right`, `bilateral`, `unknown`

**Meaning:**  
Which side is mentioned.

**Why it matters:**  
Useful context for handoff and follow-up.

---

## 5.12 `location_detail`
**Type:** enum  
**Allowed values:**  
`near_nipple`, `outer_side`, `upper_outer`, `underarm`, `general_breast`, `unknown`

**Meaning:**  
More specific location information when available.

**Why it matters:**  
Helpful for handoff, not usually a direct priority trigger on its own.

---

## 5.13 `uncertainty_flag`
**Type:** enum  
**Allowed values:** `true`, `false`

**Meaning:**  
Whether the extraction contains meaningful ambiguity or contradiction.

**Examples:**
- patient unsure
- wording is highly vague
- conflicting signals present

**Why it matters:**  
Supports conservative tie-breaking and reasoning.

---

## 5.14 `extraction_completeness`
**Type:** enum  
**Allowed values:** `high`, `medium`, `low`

**Meaning:**  
How complete the extracted symptom picture is.

**Guideline:**
- `high`: core signals clear
- `medium`: one or two important fields unknown
- `low`: too much missing to interpret confidently

**Why it matters:**  
Used for clarification policy and audit review.

---

## 5.15 `followup_needed`
**Type:** enum  
**Allowed values:** `true`, `false`

**Meaning:**  
Whether one follow-up question should be asked before finalizing the result.

**Why it matters:**  
Supports bounded clarification flow.

---

## 5.16 `followup_question`
**Type:** string or null

**Meaning:**  
A single follow-up question if needed.

**Examples:**
- “Have you noticed any skin dimpling or pulling?”
- “Has the lump remained for more than a few weeks?”

---

# 6. Allowed-value reference table

| Field | Type | Allowed values |
|---|---|---|
| breast_related_complaint | enum | true, false, unclear |
| lump_present | enum | true, false, unknown |
| pain_present | enum | true, false, unknown |
| firmness | enum | soft, smooth, firm, hard, unknown |
| shape_feel | enum | smooth, rounded, uneven, irregular, unknown |
| skin_change | enum | true, false, unknown |
| nipple_change | enum | true, false, unknown |
| discharge | enum | true, false, unknown |
| underarm_swelling | enum | true, false, unknown |
| duration | enum | recent, few_days, few_weeks, persistent, unknown |
| laterality | enum | left, right, bilateral, unknown |
| location_detail | enum | near_nipple, outer_side, upper_outer, underarm, general_breast, unknown |
| uncertainty_flag | enum | true, false |
| extraction_completeness | enum | high, medium, low |
| followup_needed | enum | true, false |
| followup_question | string/null | free text question or null |

---

# 7. Extraction rules

## 7.1 Only extract what is supported by the remark
Do not infer missing fields aggressively.

## 7.2 Prefer `unknown` over hallucination
If the complaint does not support a value, return `unknown`.

## 7.3 Normalize patient language
Examples:
- “hard knot” → `firmness = hard`
- “felt weird and uneven” → `shape_feel = uneven`
- “pulling skin” → `skin_change = true`

## 7.4 Separate pain from structural change
Pain and soreness should not overwrite structural concern fields.

## 7.5 Keep one follow-up maximum
If follow-up is needed, ask only one question that could materially change the bucket.

---

# 8. Validation behavior

## If required fields are missing
- set missing controlled fields to `unknown`
- reduce `extraction_completeness`
- optionally set `followup_needed = true`

## If values are invalid
- coerce to nearest valid enum where safe
- otherwise set to `unknown`
- log correction

## If the complaint is clearly irrelevant
- set `breast_related_complaint = false`
- mark downstream routing toward `P0_not_applicable`

---

# 9. Example extraction outputs

## Example A
**Remark:**  
“I found a firm lump in my right breast that has not gone away for a few weeks.”

```json
{
  "breast_related_complaint": "true",
  "lump_present": "true",
  "pain_present": "unknown",
  "firmness": "firm",
  "shape_feel": "unknown",
  "skin_change": "false",
  "nipple_change": "false",
  "discharge": "false",
  "underarm_swelling": "false",
  "duration": "few_weeks",
  "laterality": "right",
  "location_detail": "general_breast",
  "uncertainty_flag": "false",
  "extraction_completeness": "high",
  "followup_needed": "false",
  "followup_question": null
}
```

## Example B
**Remark:**  
“My breast feels sore and tender, but I do not feel a lump.”

```json
{
  "breast_related_complaint": "true",
  "lump_present": "false",
  "pain_present": "true",
  "firmness": "unknown",
  "shape_feel": "unknown",
  "skin_change": "unknown",
  "nipple_change": "unknown",
  "discharge": "unknown",
  "underarm_swelling": "unknown",
  "duration": "unknown",
  "laterality": "unknown",
  "location_detail": "general_breast",
  "uncertainty_flag": "false",
  "extraction_completeness": "medium",
  "followup_needed": "false",
  "followup_question": null
}
```

## Example C
**Remark:**  
“I’ve noticed some skin pulling around a lump and my nipple seems to look different.”

```json
{
  "breast_related_complaint": "true",
  "lump_present": "true",
  "pain_present": "unknown",
  "firmness": "unknown",
  "shape_feel": "unknown",
  "skin_change": "true",
  "nipple_change": "true",
  "discharge": "unknown",
  "underarm_swelling": "unknown",
  "duration": "unknown",
  "laterality": "unknown",
  "location_detail": "general_breast",
  "uncertainty_flag": "false",
  "extraction_completeness": "high",
  "followup_needed": "false",
  "followup_question": null
}
```

## Example D
**Remark:**  
“I have shoulder pain and a headache.”

```json
{
  "breast_related_complaint": "false",
  "lump_present": "unknown",
  "pain_present": "true",
  "firmness": "unknown",
  "shape_feel": "unknown",
  "skin_change": "unknown",
  "nipple_change": "unknown",
  "discharge": "unknown",
  "underarm_swelling": "unknown",
  "duration": "unknown",
  "laterality": "unknown",
  "location_detail": "unknown",
  "uncertainty_flag": "false",
  "extraction_completeness": "medium",
  "followup_needed": "false",
  "followup_question": null
}
```

---

# 10. How this schema is used in Layer 1

## 10.1 LLM extraction prompt
The LLM receives:
- the patient remark
- the schema field definitions
- allowed values
- instructions to return structured output only

## 10.2 Schema validation
The extraction result is validated using Pydantic or equivalent.

## 10.3 Priority mapping
The deterministic priority mapper reads only the validated schema object, not raw text.

## 10.4 Reasoning generation
The reasoning module turns the schema + priority result into short, patient-readable explanation bullets.

## 10.5 Handoff payload
The validated schema is included in the handoff object passed to downstream systems.

---

# 11. What this schema doc does for us

This document serves as:

## 11.1 The extraction contract
It tells the LLM exactly what to extract.

## 11.2 The validation reference
It tells the parser what fields and values are legal.

## 11.3 The mapper input definition
It tells the deterministic priority engine what it can rely on.

## 11.4 The debugging baseline
It makes it easier to inspect failures and compare outputs across versions.

## 11.5 The architecture boundary
It keeps Layer 1 focused on structured triage signals rather than uncontrolled free-text reasoning.

---

# 12. Recommended implementation artifacts

Suggested files:

```text
docs/patient_ingestion_schema.md
src/patient_ingestion/schema.py
prompts/patient_ingestion_extract.txt
src/patient_ingestion/extractor.py
src/patient_ingestion/priority_mapper.py
src/patient_ingestion/reasoning.py
src/patient_ingestion/handoff.py
```

---

# 13. Minimal Pydantic sketch

```python
from typing import Optional, Literal
from pydantic import BaseModel

class PatientIngestionSchema(BaseModel):
    breast_related_complaint: Literal["true", "false", "unclear"]
    lump_present: Literal["true", "false", "unknown"]
    pain_present: Literal["true", "false", "unknown"]
    firmness: Literal["soft", "smooth", "firm", "hard", "unknown"]
    shape_feel: Literal["smooth", "rounded", "uneven", "irregular", "unknown"]
    skin_change: Literal["true", "false", "unknown"]
    nipple_change: Literal["true", "false", "unknown"]
    discharge: Literal["true", "false", "unknown"]
    underarm_swelling: Literal["true", "false", "unknown"]
    duration: Literal["recent", "few_days", "few_weeks", "persistent", "unknown"]
    laterality: Literal["left", "right", "bilateral", "unknown"]
    location_detail: Literal["near_nipple", "outer_side", "upper_outer", "underarm", "general_breast", "unknown"]
    uncertainty_flag: Literal["true", "false"]
    extraction_completeness: Literal["high", "medium", "low"]
    followup_needed: Literal["true", "false"]
    followup_question: Optional[str] = None
```

---

# 14. Final note

This schema doc does **not** tell the system how to assign priority.  
That is the job of the **priority mapping spec**.

This schema doc tells the system:

> “When a patient says something in free text, what exact structured object should Layer 1 produce before any deterministic decision logic runs?”

That is why this document is foundational.

