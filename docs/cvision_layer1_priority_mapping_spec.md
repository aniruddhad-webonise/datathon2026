# CVision — Layer 1 Priority Mapping Specification
## Patient Ingestion / Review-Priority Assignment
### Version 1.0

## Purpose
This document defines the **priority mapping rules** for **Layer 1** of the CVision system.

Layer 1 does **not** diagnose cancer.  
It reads a patient free-text complaint, extracts structured symptom signals, and assigns a **review-priority bucket** to help determine how urgently the case should move through the downstream diagnostic workflow.

This specification is intentionally designed to be:

- **guideline-informed**
- **operationally useful**
- **deterministic after extraction**
- **medically conservative**
- **compatible with the broader 3-layer CVision architecture**

---

# 1. Layer 1 within the CVision system

The full system is:

```text
Patient remark
→ Layer 1: Patient ingestion + priority triage
→ black-box diagnostic analysis
→ Layer 2: morphology-based benign/malignant inference
→ Layer 3: recommended next diagnostic steps
```

Layer 1 only answers:

> “How urgently should this case be prioritized for review and downstream diagnostic workup?”

It does **not** answer:

- “Does this patient have cancer?”
- “Is the tumor malignant or benign?”
- “What are the exact diagnostic feature values?”

---

# 2. Source-of-truth principles

## 2.1 Priority is not diagnosis
A high-priority complaint means the case may deserve **earlier review**, not that the patient definitely has cancer.

## 2.2 Symptoms alone are insufficient for malignancy classification
Symptoms can indicate concern and urgency, but they do not replace imaging, pathology, biopsy, or morphology-based analysis.

## 2.3 Guideline-inspired, not clinician-replacing
This layer is a **guideline-informed triage abstraction** for a prototype. It is not a substitute for clinician judgment or formal referral pathways.

## 2.4 Conservative handling of uncertainty
If the complaint is incomplete or ambiguous:
- use one clarifying question only if it could change the priority bucket
- otherwise assign a conservative priority and mark uncertainty

## 2.5 Structured reasoning only
The final priority bucket should be determined from the **structured extraction schema**, not directly from raw free text.

---

# 3. Medical guidance basis

This spec is informed by patient-facing and referral guidance that identifies breast symptoms warranting prompt assessment.

## 3.1 NICE NG12 (Suspected cancer: recognition and referral)
NICE guidance includes:
- urgent suspected-cancer-pathway referral for people aged **30 and over with an unexplained breast lump with or without pain**
- urgent referral consideration for **skin changes suggestive of breast cancer**
- urgent referral consideration for people aged **30 and over with an unexplained lump in the axilla**
- non-urgent referral consideration for people **under 30 with an unexplained breast lump with or without pain**

These details are useful because they show that:
- a **new unexplained lump** is an important concern
- **skin changes** and **axillary lumps/swelling** increase concern
- **age can matter**, but because age is not guaranteed in our Layer 1 schema, the prototype should remain conservative and avoid overfitting to age-dependent pathways

## 3.2 American Cancer Society symptom guidance
The ACS identifies warning signs such as:
- a new lump in the breast or underarm
- swelling of all or part of a breast
- skin dimpling
- nipple retraction
- nipple discharge other than breast milk
- red, dry, flaky, or thickened nipple or breast skin
- swollen lymph nodes under the arm or near the collar bone

The ACS also emphasizes that:
- **most breast lumps are not cancer**
- symptoms should prompt medical assessment, not self-diagnosis

## 3.3 How CVision uses these sources
CVision uses these sources to define **priority for review**, not definitive diagnosis.  
Accordingly:
- suspicious structural changes increase priority
- non-specific symptoms alone do not imply malignancy
- multiple concerning features together raise the priority more than a single vague symptom

---

# 4. Input schema for mapping

The priority mapper should consume a validated structured extraction object such as:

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
  "extraction_completeness": "high"
}
```

## Recommended fields
- `breast_related_complaint`
- `lump_present`
- `pain_present`
- `firmness`
- `shape_feel`
- `skin_change`
- `nipple_change`
- `discharge`
- `underarm_swelling`
- `duration`
- `laterality`
- `location_detail`
- `uncertainty_flag`
- `extraction_completeness`

---

# 5. Priority buckets

## P0 — Not applicable / redirect
Use when:
- complaint is not breast-related
- complaint is too vague to process meaningfully
- the user is asking a general question rather than describing a complaint
- extraction fails and safe classification is not possible

### Example outcomes
- redirect to a broader health help path
- ask user to describe the breast-related symptom more clearly
- mark `handoff_ready = false`

---

## P1 — Highest review priority
Use when the extracted complaint contains **stronger concerning signals** suggestive of the need for earlier review.

Typical signals:
- persistent lump plus firm/hard description
- skin dimpling / puckering / pulling
- nipple inversion / retraction
- nipple discharge (non-breastfeeding context not always available in text, so use conservatively)
- underarm swelling / axillary lump
- multiple concerning signals together

This bucket is intended to capture the kinds of symptom patterns that guideline sources treat as more concerning for prompt medical assessment.

---

## P2 — Expedited review priority
Use when the complaint suggests meaningful concern but does not clearly meet the stronger pattern for P1.

Typical signals:
- new lump with limited detail
- persistent focal change
- lump described but firmness unclear
- mixed or incomplete complaint with one meaningful warning feature
- complaint that is suspicious enough for earlier review but not clearly high-priority

---

## P3 — Routine review priority
Use when the complaint sounds lower concern based on the available text alone.

Typical signals:
- soreness or tenderness without a clear lump
- vague mild change without structural warning signs
- uncertain discomfort with no strong concerning descriptors

Important: P3 does **not** mean “safe” or “benign.” It means lower review priority based on symptom text alone.

---

# 6. Signal catalog

| Signal | Interpretation for Layer 1 | Priority effect |
|---|---|---|
| New lump / lump-like area | common concerning sign | raises priority |
| Firm / hard feel | more concerning than vague soreness alone | raises priority |
| Persistence over weeks | strengthens concern | raises priority |
| Skin dimpling / pulling | strong structural concern | strongly raises priority |
| Nipple inversion / retraction | concerning change | strongly raises priority |
| Nipple discharge | concerning in some contexts | raises priority |
| Underarm swelling / axillary lump | potentially concerning regional sign | strongly raises priority |
| Pain or soreness only | non-specific symptom | weak effect alone |
| Vague discomfort only | non-specific symptom | weak effect alone |
| Multiple concerning signs together | stronger combined concern | raises priority more than any single weak sign |

---

# 7. Deterministic mapping rules

## 7.1 Rule order
Evaluate in this order:

1. **P0 screening**
2. **P1 rules**
3. **P2 rules**
4. **P3 fallback**

This prevents weaker rules from overriding stronger concern patterns.

---

## 7.2 P0 rules
Assign **P0_not_applicable** if any of the following is true:
- `breast_related_complaint == false`
- extracted text is unrelated to breast symptoms
- complaint is too general to classify
- extraction fails twice and no safe structured interpretation is available

### Example
> “I have a headache and chest tightness.”
→ `P0_not_applicable`

---

## 7.3 P1 rules
Assign **P1_highest_review_priority** if **any** of the following applies:

### Structural warning-sign rule
- `skin_change == true`
or
- `nipple_change == true`
or
- `discharge == true`
or
- `underarm_swelling == true`

### Persistent concerning lump rule
- `lump_present == true`
and
- `duration in {few_weeks, persistent}`
and
- `firmness in {firm, hard}`

### Multi-signal concern rule
- `lump_present == true`
and at least **two** of:
  - `firmness in {firm, hard}`
  - `skin_change == true`
  - `nipple_change == true`
  - `discharge == true`
  - `underarm_swelling == true`
  - `duration in {few_weeks, persistent}`

### Notes
- P1 reflects the highest review priority in this prototype.
- It does **not** imply malignancy.
- If age is available in a future version, age-conditioned NICE logic can be incorporated carefully.

---

## 7.4 P2 rules
Assign **P2_expedited_review_priority** if P1 does not apply and **any** of the following applies:

### Basic lump rule
- `lump_present == true`

### Persistent focal-change rule
- complaint suggests a localized breast change
and
- `duration in {few_weeks, persistent}`

### Intermediate suspicion rule
- one meaningful warning feature is present
but
- stronger P1 combination is not met

### Ambiguous-but-concerning rule
- complaint is incomplete
but includes enough concern that routine review would be too weak

Examples:
- “I noticed a lump in my breast.”
- “There is a firm area that has stayed for a few weeks.”
- “I found something unusual in my breast and it has not gone away.”

---

## 7.5 P3 rules
Assign **P3_routine_review_priority** if:
- complaint is breast-related
- P1 and P2 do not apply
- symptom pattern is lower concern based on available text

Examples:
- soreness only
- mild tenderness without lump
- vague awareness of change without warning signs
- uncertain complaint with no structural concern signals

Examples:
- “My breast feels sore.”
- “I have some tenderness but I do not feel a lump.”
- “It feels a bit uncomfortable, but I’m not sure what changed.”

---

# 8. Tie-breakers and ambiguity handling

## 8.1 Principle
When in doubt:
- avoid diagnosing
- avoid overstating urgency without cause
- but do not ignore meaningful structural concern

## 8.2 Ambiguous lump cases
If `lump_present == true` but details are sparse:
- default to **P2**
- ask one follow-up only if it could change the case to P1

## 8.3 Pain-only cases
If `pain_present == true` and `lump_present != true` and no warning signs are present:
- default to **P3**

## 8.4 Mixed reassuring + concerning signals
If a complaint includes both:
- one concerning signal and
- one reassuring or vague signal

prefer:
- **P2** if the concerning signal is structural
- **P3** if the complaint is mostly non-specific and structural concern is absent

## 8.5 Low completeness
If `extraction_completeness == low`:
- use one clarifying question only if it could alter the bucket
- otherwise assign the safest conservative bucket
- add a note in reasoning that the result is based on limited information

---

# 9. Clarification policy

## Ask one follow-up question only if:
- the answer could change P2 → P1
- the complaint is breast-related but too incomplete for safe classification
- a structural warning sign is hinted at but not clear

## Do not ask follow-up if:
- current evidence is already enough for P1
- complaint is clearly P0
- question would not change the bucket materially

### Good follow-up examples
- “Have you noticed any skin dimpling or pulling?”
- “Has the lump remained for more than a few weeks?”
- “Have you noticed any nipple discharge or inversion?”

---

# 10. Reasoning output template

The system should always return:

## 10.1 Priority bucket
Example:
- `P2_expedited_review_priority`

## 10.2 Reasoning summary
Use 2–4 short bullet points.

Example:
- “A breast lump is described.”
- “The change appears to have persisted over time.”
- “Because the complaint describes a persistent localized breast change, this case is being prioritized for earlier review.”
- “This priority reflects review urgency only and is not a diagnosis.”

## 10.3 Missing information
Optional, only when useful.

Example:
- “Do you notice any skin dimpling or nipple changes?”

## 10.4 Disclaimer
Always include a short disclaimer such as:

> This result is a review-priority estimate based on symptom text only and is not a medical diagnosis.

---

# 11. Suggested pseudo-scoring layer (optional internal implementation)

To simplify implementation, you may assign internal concern points:

- lump present = +2
- firm/hard = +1
- persistence = +1
- skin change = +2
- nipple change = +2
- discharge = +2
- underarm swelling = +2
- pain only = +0 or +0.5
- vague discomfort only = +0

Then map approximately:

- structural red-flag present → P1 regardless of score
- score ≥ 4 with lump/persistence context → P1
- score 2–3 → P2
- score 0–1 without red flags → P3

This score should remain **secondary to the explicit rules above**, not replace them.

---

# 12. Failure handling

## Extraction failure
If the LLM returns malformed output:
- retry once
- if failure repeats, return:
  - `priority_bucket = P0_not_applicable`
  - `handoff_ready = false`
  - `reasoning_summary = ["The complaint could not be safely interpreted."]`

## Schema conflict
If values are contradictory:
- prefer explicit warning features over weak symptoms
- mark `uncertainty_flag = true`
- use conservative classification

---

# 13. Audit logging requirements

For every processed complaint, log:
- original complaint text
- extracted schema
- assigned priority bucket
- reasoning summary
- follow-up question used or not
- extraction completeness
- uncertainty flag
- timestamp
- prompt version
- model version

This is important for:
- debugging
- evaluation
- transparency
- future refinement

---

# 14. Evaluation criteria

## 14.1 Functional checks
- extraction succeeds on the large majority of cases
- deterministic mapper returns stable outputs
- handoff payload is complete

## 14.2 Distribution checks
Review:
- percentage of P0 / P1 / P2 / P3 outputs
- whether the bucket distribution seems plausible
- whether one keyword dominates the mapping too strongly

## 14.3 Manual review
Inspect at least 30–50 examples for:
- medical plausibility
- conservative framing
- clarity of reasoning
- non-diagnostic behavior
- sensible ambiguity handling

## 14.4 Edge cases
Stress-test:
- very vague complaints
- contradictory complaints
- non-breast complaints
- panic-style wording
- short inputs
- incomplete inputs

---

# 15. Examples

## Example A
**Remark:**  
“I found a firm lump in my right breast that has not gone away for a few weeks.”

**Extracted signals:**  
- lump present = true  
- firmness = firm  
- duration = few_weeks  

**Priority:**  
- `P1_highest_review_priority`

**Reasoning:**  
- A lump is described in the breast.  
- The lump is described as firm.  
- The change appears persistent over several weeks.  
- Because the complaint describes a firm, persistent lump, this case is prioritized for earlier review.  
- This priority reflects urgency only and is not a diagnosis.

---

## Example B
**Remark:**  
“I noticed a lump in my breast recently.”

**Priority:**  
- `P2_expedited_review_priority`

**Reasoning:**  
- A lump is described in the breast.  
- Persistence and additional structural warning signs are not clearly described.  
- Because the complaint includes a new breast lump, this case is prioritized for review.  
- This priority reflects urgency only and is not a diagnosis.

---

## Example C
**Remark:**  
“My breast feels sore and tender, but I do not feel a lump.”

**Priority:**  
- `P3_routine_review_priority`

**Reasoning:**  
- Tenderness is described.  
- A lump or other structural warning sign is not clearly described.  
- Based on the available text, this complaint is assigned a lower review priority.  
- This priority reflects urgency only and is not a diagnosis.

---

## Example D
**Remark:**  
“I’ve noticed some skin pulling around a lump and my nipple seems to look different.”

**Priority:**  
- `P1_highest_review_priority`

**Reasoning:**  
- Skin change is described.  
- Nipple change is described.  
- Multiple structural warning signs are present.  
- Because the complaint includes strong concerning structural changes, this case is prioritized for earlier review.  
- This priority reflects urgency only and is not a diagnosis.

---

## Example E
**Remark:**  
“I have shoulder pain and a headache.”

**Priority:**  
- `P0_not_applicable`

**Reasoning:**  
- The complaint is not clearly breast-related.  
- A breast-specific review-priority bucket cannot be assigned safely.  

---

# 16. Integration with Layer 2 and Layer 3

## Layer 1 output should include
- priority bucket
- reasoning summary
- extracted symptom schema
- uncertainty flag
- extraction completeness
- handoff_ready boolean

## Layer 2 should use
- downstream diagnostic feature values only
- not the patient text as a substitute for morphology features

## Layer 3 may later use
- priority bucket
- morphology result
- selected diagnostic signals
- clinician-facing reasoning

---

# 17. Prototype disclaimer

Use language such as:

> CVision Layer 1 assigns a review-priority bucket based on patient-entered symptom text and guideline-informed mapping rules. It is an educational decision-support prototype and is not a substitute for clinician assessment, referral pathways, imaging, pathology, or diagnosis.

---

# 18. References

## Primary sources used for this specification
1. NICE. *Suspected cancer: recognition and referral (NG12)*. Breast cancer referral recommendations include urgent referral for people aged 30 and over with an unexplained breast lump, consideration of urgent referral for skin changes suggestive of breast cancer, consideration of urgent referral for unexplained axillary lump in people aged 30 and over, and non-urgent referral consideration for unexplained breast lump in people under 30.
2. American Cancer Society. *Breast Cancer Signs and Symptoms*. Describes warning signs including a new breast or underarm lump, breast swelling, skin dimpling, nipple retraction, nipple discharge, skin redness/flaking/thickening, and swollen lymph nodes. Also emphasizes that most breast lumps are not cancer and symptoms require medical assessment rather than self-diagnosis.

## Notes
- This priority mapping spec is **guideline-informed**, not a verbatim clinical referral engine.
- Age-dependent rules from NICE are only partially represented because age is not guaranteed in the current Layer 1 schema.
- The system should remain conservative and transparent about its limits.
