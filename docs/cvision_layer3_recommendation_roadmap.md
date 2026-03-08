# CVision — Layer 3 Diagnostic Recommendation Roadmap
## Recommended Next Diagnostic Steps After Layer 2 Morphology Inference
### Version 1.0

## Purpose
This roadmap defines how to design and implement **Layer 3** of the CVision system.

Layer 3 is the **post-morphology recommendation layer**. It takes outputs from:

- **Layer 1 — Patient Ingestion / Priority Triage**
- **Layer 2 — Diagnostic Morphology Analysis**

and produces a **guideline-informed recommendation for the next diagnostic step**.

---

# 1. Layer 3 in the full CVision architecture

The updated 3-layer system is:

```text
Patient remark
→ Layer 1: patient ingestion + priority triage
→ black-box diagnostic analysis
→ Layer 2: morphology-based benign/malignant inference
→ Layer 3: recommended next diagnostic step
```

## Role of Layer 3
Layer 3 answers:

> “Given the symptom-priority signal and the current morphology-based inference, what is the most appropriate next diagnostic step to clarify or confirm the case?”

It does **not** answer:
- “This patient definitely has cancer.”
- “This is the final diagnosis.”
- “Treatment should start now.”

Layer 3 is a **decision-support recommender**, not a clinician replacement.

---

# 2. Important design nuance

## 2.1 Why Layer 3 must be framed carefully
The WDBC / FNA-derived feature set used in Layer 2 reflects a **downstream diagnostic stage**. That means some real-world first-line tests (such as breast ultrasound or diagnostic mammography) often occur **before** or **alongside** tissue sampling, not always after it.

Therefore, Layer 3 should not be framed as:

> “What test always comes after FNA?”

Instead, it should be framed as:

> “What diagnostic action or confirmatory step is most appropriate next, given the information currently available in this prototype?”

This lets the system remain medically honest.

## 2.2 Real-world workflow context
Guidelines for a palpable breast mass often use combinations of:
- clinical examination
- breast imaging (ultrasound, mammography, tomosynthesis)
- tissue sampling / biopsy

This is often described as a **triple assessment** style workflow.

---

# 3. Medical guidance basis for Layer 3

This roadmap is informed by official guidance and patient-facing standards.

## 3.1 NICE NG12 — suspected cancer referral guidance
NICE indicates that:
- unexplained breast lump in adults 30 and over merits urgent suspected-cancer-pathway consideration
- skin changes suggestive of breast cancer merit urgent pathway consideration
- unexplained axillary lump in adults 30 and over also increases concern
- under 30 with unexplained breast lump may still warrant non-urgent referral

Implication for Layer 3:
- Layer 1 should already surface urgency
- Layer 3 should interpret downstream evidence conservatively and support diagnostic clarification, not override referral logic

## 3.2 ACR Appropriateness Criteria — Palpable Breast Masses
Key operational guidance:
- **Breast ultrasound** is the primary imaging modality for palpable breast lumps in patients who are **pregnant, lactating, or younger than 30**
- For people **40 and older**, **diagnostic mammography** is generally recommended first and is followed in most cases by **ultrasound**
- When imaging is suspicious, **image-guided core biopsy** is recommended
- Combined benign/negative imaging at the site of concern can sometimes support avoidance of unnecessary biopsy depending on the case

Implication for Layer 3:
- age and imaging context matter
- if age is unavailable, Layer 3 should avoid hardcoding age-specific imaging recommendations too strongly
- image-guided core biopsy should be treated as a higher-confidence confirmatory test when suspicion is sufficiently strong

## 3.3 American Cancer Society
The ACS notes:
- common warning signs include a new lump, skin dimpling, nipple retraction, nipple discharge, swelling, and underarm lymph node swelling
- most breast lumps are not cancer
- biopsy is needed when cancer is suspected to establish diagnosis

Implication for Layer 3:
- do not equate suspicious symptoms or suspicious morphology with final diagnosis
- biopsy-oriented recommendations should be framed as confirmatory when suspicion is high

## 3.4 NCCN patient guidance
NCCN patient guidance describes diagnosis and staging pathways as relying on **imaging and biopsy results**, and describes **core needle biopsy** as a common tissue-sampling approach.

Implication for Layer 3:
- imaging and biopsy belong in the recommendation space
- recommendations should be framed as part of diagnostic confirmation rather than treatment decisions

---

# 4. Layer 3 goal

The layer should output one of a small number of recommendation categories, for example:

- **clinical_review_only**
- **targeted_breast_ultrasound**
- **diagnostic_mammography_or_tomosynthesis**
- **image_guided_core_needle_biopsy**
- **specialist_breast_clinic_review**
- **imaging_pathology_correlation**
- **short_interval_followup** (only when evidence is lower concern and this can be justified conservatively)

The final list should remain small and operationally interpretable.

---

# 5. Inputs Layer 3 should use

## 5.1 From Layer 1
- priority bucket
- structured symptom schema
- reasoning summary
- uncertainty / completeness flags

## 5.2 From Layer 2
- benign / malignant probability
- confidence or uncertainty marker
- top morphology drivers
- relevant feature patterns (e.g. strong size / irregularity signals)

## 5.3 Optional future metadata
If available later:
- age
- pregnancy / lactation status
- prior imaging already done
- prior biopsy already done
- clinician-entered notes
- family history or risk context

These fields would make recommendations more guideline-specific.

---

# 6. Success criteria

Layer 3 is successful if it can:

1. Accept Layer 1 + Layer 2 outputs as input
2. Map those inputs to a small, guideline-informed recommendation set
3. Explain why a recommendation was selected
4. Avoid overclaiming certainty
5. Stay compatible with age- or imaging-aware refinement later
6. Maintain a clear distinction between:
   - review priority
   - malignancy inference
   - next diagnostic step

---

# 7. Scope control

## Must-have
- clear Layer 3 input contract
- small recommendation set
- deterministic recommendation logic
- explanation template
- safety disclaimer
- explicit handling of limited or missing context

## Nice-to-have
- age-aware branching
- imaging-availability branching
- confidence score
- clinician-facing recommendation card
- alternative recommendation list
- pathway trace (why this and not other recommendations)

## Avoid (for v1)
- treatment planning
- medication recommendations
- surgical planning
- staging recommendations
- pretending the prototype reproduces full clinical workflow
- claiming guideline completeness where data is missing

---

# 8. Recommended recommendation categories

## R1 — Specialist breast clinic / urgent diagnostic review
Use when:
- Layer 1 priority is high
- Layer 2 morphology is concerning or uncertain enough that specialist review is justified
- structural warning signs are present

## R2 — Targeted breast ultrasound
Use when:
- the main next question is whether a palpable finding is cystic vs solid
- the case appears to need imaging clarification
- patient context suggests ultrasound may be an appropriate next imaging step
- age is unavailable but imaging clarification is still reasonable

## R3 — Diagnostic mammography / tomosynthesis
Use when:
- age / imaging context suggests mammographic evaluation is appropriate
- there is a palpable mass requiring structural imaging assessment
- no adequate imaging context is yet available

Note: if age is missing, Layer 3 should phrase this carefully as a possible or clinician-dependent next step rather than a universal rule.

## R4 — Image-guided core needle biopsy
Use when:
- suspicion is high enough that tissue confirmation is warranted
- Layer 2 morphology and/or combined evidence suggests a more definitive tissue diagnosis is needed
- imaging has been or is presumed to be suspicious / concordant with concern

## R5 — Imaging–pathology correlation / confirmatory review
Use when:
- the system already has FNA-derived morphology evidence
- the next most honest action is to recommend correlation of pathology-style evidence with imaging and specialist review
- a direct imaging-first recommendation would be temporally unclear

## R6 — Short-interval follow-up / lower-intensity reassessment
Use only when:
- Layer 1 priority is lower
- Layer 2 inference is lower suspicion or uncertain without strong red flags
- the recommendation is framed conservatively

This category should be used sparingly in v1.

---

# 9. Key design principle for Layer 3 logic

Layer 3 should not rely on Layer 2 probability alone.

Instead, use a combination such as:

```text
Layer 1 priority
+ Layer 2 malignancy probability
+ Layer 2 uncertainty
+ strongest morphology signals
+ available context
→ recommendation
```

This is important because:
- a high probability may still require confirmatory testing
- a moderate probability with strong symptom priority may justify escalation
- low symptom priority does not automatically cancel concerning downstream evidence

---

# 10. Recommended v1 decision logic

## Step 1 — Determine whether context is sufficient
If critical context is missing:
- choose the safest recommendation that does not overclaim
- prefer specialist review / imaging-pathology correlation over highly specific next-test recommendations

## Step 2 — Branch on combined concern level
Define a combined concern tier from:
- Layer 1 priority
- Layer 2 malignancy probability band
- Layer 2 uncertainty
- presence of strong morphology drivers

Suggested probability bands:
- **High concern:** ≥ 0.80
- **Intermediate concern:** 0.50 to < 0.80
- **Lower concern:** < 0.50

These are prototype thresholds and should be treated as implementation parameters, not medical cutoffs.

## Step 3 — Map to recommendation family
Example logic:

### Case family A — High review priority + high morphology concern
Likely outputs:
- `image_guided_core_needle_biopsy`
or
- `specialist_breast_clinic_review`
or
- `imaging_pathology_correlation`

### Case family B — Medium review priority + intermediate morphology concern
Likely outputs:
- `targeted_breast_ultrasound`
or
- `diagnostic_mammography_or_tomosynthesis`
or
- `specialist_breast_clinic_review`

### Case family C — Lower review priority + low morphology concern
Likely outputs:
- `short_interval_followup`
or
- `clinical_review_only`
or
- `targeted_breast_ultrasound` if localized clarification is still reasonable

---

# 11. Proposed deterministic rule sketch

## 11.1 High-escalation rule
If:
- `priority_bucket == P1`
and
- `malignancy_probability >= 0.80`

recommend one of:
- `image_guided_core_needle_biopsy`
- `specialist_breast_clinic_review`

Add note:
- “Tissue confirmation or specialist review is appropriate because both symptom urgency and downstream morphology suggest a concerning case.”

## 11.2 Imaging-clarification rule
If:
- `priority_bucket in {P1, P2}`
and
- `0.50 <= malignancy_probability < 0.80`

recommend one of:
- `targeted_breast_ultrasound`
- `diagnostic_mammography_or_tomosynthesis`
- `imaging_pathology_correlation`

Use age/imaging context if available.  
If unavailable, prefer wording like:
- “additional diagnostic imaging or specialist review is appropriate; exact modality depends on age and prior imaging status.”

## 11.3 Lower-concern rule
If:
- `priority_bucket == P3`
and
- `malignancy_probability < 0.50`
and
- no strong structural red flags remain active

recommend one of:
- `clinical_review_only`
- `short_interval_followup`
- `targeted_breast_ultrasound` if localized clarification still makes sense

## 11.4 Discordance rule
If:
- Layer 1 is low priority
but
- Layer 2 morphology is high concern

or the reverse

recommend:
- `specialist_breast_clinic_review`
or
- `imaging_pathology_correlation`

Reason:
- discordant evidence deserves review instead of overconfident automated routing.

---

# 12. Recommended explanation format

Layer 3 should return:

## 12.1 Recommendation label
Example:
- `image_guided_core_needle_biopsy`

## 12.2 Recommendation rationale
2–4 short bullets, for example:
- “Layer 1 assigned high review priority because the complaint described a persistent firm lump.”
- “Layer 2 indicates a high likelihood of malignancy based on morphology features.”
- “Because diagnosis should be confirmed with tissue and/or specialist assessment, image-guided core biopsy is being recommended as the next diagnostic step.”
- “This is a decision-support recommendation and not a diagnosis.”

## 12.3 Confidence / certainty note
Optional:
- high / medium / low recommendation confidence

## 12.4 Missing-context note
Example:
- “Age and prior imaging are not available in this prototype, so imaging modality selection should be clinician-confirmed.”

---

# 13. Safety rules

## 13.1 Never output treatment recommendations
No surgery, chemotherapy, radiation, endocrine therapy, or staging advice in Layer 3.

## 13.2 Never present recommendation as certainty
Use phrases like:
- “recommended next diagnostic step”
- “may be appropriate”
- “should be clinician-confirmed”

## 13.3 Respect guideline context gaps
If age, prior imaging, or pregnancy status is missing, do not overstate ultrasound vs mammography branching.

## 13.4 Prefer correlation / specialist review under uncertainty
When the prototype lacks enough context for a clean test recommendation, default toward:
- specialist review
- imaging–pathology correlation
rather than pretending certainty.

---

# 14. Recommended implementation strategy

## Option A — Recommended for v1
**Deterministic Layer 3 recommender**

Components:
- Layer 3 input schema
- recommendation mapping function
- reasoning template
- output serializer

Why:
- aligns with Layer 1 design
- easier to test
- easier to audit
- safer medically

## Option B — LLM-assisted explanation only
Use LLM only to convert deterministic output into patient-friendly or clinician-friendly text.

Do **not** let the LLM freely decide the recommendation in v1.

---

# 15. Suggested files

```text
docs/
├── layer3_recommendation_roadmap.md
├── layer3_recommendation_spec.md
├── layer2_to_layer3_contract.md
├── layer3_guideline_sources.md
└── findings_layer3_review.md

src/layer3/
├── schema.py
├── recommender.py
├── reasoning.py
├── handoff.py
└── __init__.py
```

---

# 16. Roadmap phases

# Phase 0 — Freeze Layer 3 boundaries

## Step 0.1 — Define Layer 3 purpose
Write a one-sentence definition:

> Layer 3 combines symptom-priority context and morphology-based inference to recommend the next diagnostic step in a guideline-informed, non-diagnostic way.

**Deliverable**
- architecture note in README / docs

## Step 0.2 — Freeze what Layer 3 does not do
Explicitly document that Layer 3 does not:
- diagnose cancer
- prescribe treatment
- replace clinician judgment

**Deliverable**
- safety scope section

---

# Phase 1 — Define Layer 3 input contract

## Step 1.1 — Finalize input schema
Recommended fields:
- priority_bucket
- layer1_reasoning
- extracted_symptoms
- malignancy_probability
- morphology_confidence
- top_morphology_drivers
- discordance_flag
- age_if_available
- prior_imaging_status_if_available
- prior_biopsy_status_if_available

**Deliverable**
- `docs/layer2_to_layer3_contract.md`

## Step 1.2 — Define output schema
Recommended fields:
- recommendation_label
- recommendation_reasoning
- recommendation_confidence
- missing_context
- handoff_ready
- disclaimer

**Deliverable**
- `docs/layer3_recommendation_spec.md`

---

# Phase 2 — Define recommendation categories and rules

## Step 2.1 — Freeze recommendation set
Choose the small recommendation set used in v1.

**Deliverable**
- recommendation category table

## Step 2.2 — Map combined concern patterns to recommendations
Define deterministic rules using:
- Layer 1 bucket
- Layer 2 probability band
- uncertainty
- morphology context
- available age/imaging context

**Deliverable**
- mapping rules section

## Step 2.3 — Define discordance handling
Plan specific outputs for:
- low-priority symptoms + high morphology concern
- high-priority symptoms + low morphology concern
- missing imaging context after FNA-like evidence

**Deliverable**
- discordance rules section

---

# Phase 3 — Implement the deterministic recommender

## Step 3.1 — Build Layer 3 schema
Use Pydantic for both inputs and outputs.

## Step 3.2 — Implement recommendation mapper
Create:
```python
recommend_next_step(layer1_output, layer2_output) -> layer3_output
```

## Step 3.3 — Add reasoning generator
Produce short explanation bullets.

## Step 3.4 — Add safety disclaimer
Always append a non-diagnostic, clinician-confirmation disclaimer.

---

# Phase 4 — Build evaluation and review workflow

## Step 4.1 — Create synthetic evaluation scenarios
Build scenario sets such as:
- high priority + high morphology concern
- high priority + low morphology concern
- low priority + high morphology concern
- lower priority + lower morphology concern
- missing context

## Step 4.2 — Manual expert-style review
Review whether recommendations:
- are medically plausible
- respect prototype scope
- do not overclaim certainty

## Step 4.3 — Check recommendation distribution
Ensure one recommendation does not dominate unnaturally.

---

# Phase 5 — UI and system integration

## Step 5.1 — Add Layer 3 result card
Display:
- recommendation
- explanation
- confidence note
- disclaimer

## Step 5.2 — Integrate with Layer 2 output
Pass malignancy probability and top drivers into Layer 3.

## Step 5.3 — Keep future extensibility
Reserve fields for:
- actual imaging status
- age-aware branching
- clinician confirmation
- richer pathway suggestions

---

# 17. Risks and mitigations

## Risk: recommending tests too confidently without enough context
**Mitigation:** use “specialist review” or “imaging-pathology correlation” when age/imaging context is missing.

## Risk: treating FNA-derived features as if they were pre-imaging data
**Mitigation:** document the temporal limitation clearly and allow correlation-oriented recommendations.

## Risk: overusing biopsy recommendation
**Mitigation:** reserve core biopsy for high combined concern or suspicious/confirmatory contexts.

## Risk: Layer 3 becomes treatment planning
**Mitigation:** explicitly ban treatment outputs in v1.

## Risk: guideline mismatch because age is missing
**Mitigation:** keep age-aware rules optional and conservative until age is added.

---

# 18. Recommended first build

For the first implementation, keep Layer 3 small:

1. One Layer 3 input schema
2. One deterministic recommendation mapper
3. One short explanation template
4. One disclaimer block
5. One result card in the app
6. One manual review notebook

That is enough to make Layer 3 real without overengineering it.

---

# 19. Suggested short pitch

> CVision Layer 3 translates symptom-priority context and morphology-based risk inference into a guideline-informed recommendation for the next diagnostic step, helping structure what should happen next without claiming diagnosis or replacing clinician judgment.

---

# 20. References and design sources

## Core medical sources used for this roadmap
1. **NICE NG12 — Suspected cancer: recognition and referral**
   - Breast cancer recommendations include urgent pathway consideration for skin changes suggestive of breast cancer, unexplained axillary lump in adults 30+, and urgent pathway referral for unexplained breast lump in adults 30+, with non-urgent referral consideration for unexplained breast lump in those under 30.

2. **American College of Radiology (ACR) Appropriateness Criteria — Palpable Breast Masses**
   - Breast ultrasound is the primary imaging modality for palpable lumps in pregnant/lactating patients and those under 30.
   - For people 40+, diagnostic mammography is generally recommended first, usually followed by ultrasound.
   - Suspicious imaging findings support image-guided core biopsy.

3. **American Cancer Society — Breast Cancer Signs and Symptoms / Breast Biopsy**
   - Warning signs include new lump, swelling, skin dimpling, nipple retraction/discharge, and underarm lymph node swelling.
   - Biopsy is needed to establish diagnosis when cancer is suspected.
   - Core needle biopsy is often the preferred biopsy type when breast cancer is suspected.

4. **NCCN patient guidance**
   - Diagnostic and staging pathways rely on imaging and biopsy results.
   - Core needle biopsy is a common tissue-sampling approach in breast cancer workup.

## Notes
- This roadmap is **guideline-informed**, not a verbatim referral or imaging engine.
- The prototype currently lacks age, pregnancy/lactation status, and prior imaging context, so Layer 3 should remain conservative until those fields are added.
- Because Layer 2 is based on FNA-derived numerical morphology features, Layer 3 should support both direct next-test recommendations and correlation-oriented recommendations depending on context.
