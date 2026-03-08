# CVision — Patient Ingestion Layer Roadmap
## Layer 1 of the 3-Layer Cancer Decision-Support System

## Purpose
This roadmap defines how to design and implement the **Patient Ingestion Layer** for **CVision**.

This layer is the **first layer** of the updated 3-layer system:

1. **Layer 1 — Patient Ingestion / Priority Triage**
   - Input: patient free-text remark
   - Output: extracted symptom schema, priority bucket, reasoning summary, and handoff metadata

2. **Layer 2 — Diagnostic Morphology Analysis**
   - Input: numeric diagnostic features produced by a separate downstream diagnostic process
   - Output: benign/malignant inference with explainable reasoning

3. **Layer 3 — Recommended Next Diagnostic Steps**
   - Input: priority bucket + morphology output + selected feature patterns
   - Output: suggested next diagnostic steps with reasoning and disclaimer

This roadmap focuses only on **Layer 1** while keeping it aligned with the broader system.

---

# Product Vision

**CVision** is an AI-assisted cancer workflow platform that supports:

- intake of patient complaints
- urgency-based prioritization for diagnostic review
- diagnostic interpretation using downstream feature data
- explainable assistance for recommending next steps

For Layer 1 specifically, the goal is to create a **simple patient-facing chatbot interface** that accepts a patient complaint and assigns a **priority bucket** indicating how urgently the case should be reviewed.

---

# Why this layer matters

The patient ingestion layer does **not diagnose cancer**.

Instead, it helps answer:

> “How urgently should this case be prioritized for downstream diagnostic workup?”

This keeps the layer medically safer and more realistic than trying to infer tumor morphology directly from symptoms.

Recognized warning signs of breast cancer include a new lump or mass, skin dimpling, nipple inversion or discharge, swelling, and underarm lymph node enlargement. The most common symptom is a new lump, but most breast lumps are not cancer, and symptoms alone should not be treated as a diagnosis.

---

# Updated system framing

## Previous framing (Layer 2 only)
The original roadmap focused on morphology-based prediction from WDBC-style features.

## Updated framing (3-layer system)
The system is now:

```text
Patient remark
→ Layer 1: Intake + priority triage
→ black-box diagnostic analysis
→ Layer 2: morphology model
→ Layer 3: next-step recommendation
```

This means the old roadmap for the morphology model remains useful, but it should now be treated as **Layer 2**, not the whole product.

---

# Story-first principles for Layer 1

## 1. Patient language should be respected
The chatbot should handle free-text complaints in patient-style language, not require structured medical terminology.

## 2. Output should be priority, not diagnosis
The ingestion layer should classify:
- **P1 — urgent review priority**
- **P2 — expedited review priority**
- **P3 — routine review priority**

This avoids overclaiming from symptom text alone.

## 3. Reasoning must be transparent
The chatbot should explain *why* a priority bucket was assigned using extracted signals such as:
- lump present
- firmness / hardness
- persistence
- skin change
- nipple change
- underarm swelling
- pain / tenderness
- laterality / location

## 4. The handoff should be structured
Layer 1 should produce structured output that Layer 2 and Layer 3 can consume reliably.

---

# Success criteria

The ingestion layer is successful if it can:

1. Accept a free-text patient complaint
2. Extract a structured symptom schema
3. Assign a priority bucket (P1 / P2 / P3)
4. Return a short reasoning summary in plain language
5. Flag missing or clarifying information when needed
6. Produce a handoff payload for the downstream system
7. Stay framed as an educational decision-support prototype, not a clinical diagnostic system

---

# Scope control

## Must-have
- symptom extraction schema
- priority bucket logic
- reasoning template
- simple chatbot UI
- handoff payload
- safety disclaimer

## Nice-to-have
- follow-up questions for missing information
- confidence / uncertainty score
- guideline retrieval layer
- conversation memory within a session
- clinician-facing summary card

## Avoid (for v1)
- direct diagnosis from remarks
- generating numeric morphology features from remarks
- full multi-agent orchestration from day one
- overcomplicated medical workflow modeling
- claiming clinical validity

---

# Priority buckets

## P1 — Urgent review priority
Use when the complaint contains stronger concerning signals, for example:
- firm or hard lump
- persistent new lump
- skin dimpling or pulling
- nipple inversion or unusual discharge
- underarm swelling
- multiple concerning signs together

## P2 — Expedited review priority
Use when the case appears concerning enough for earlier review but not clearly urgent, for example:
- new lump with limited detail
- uncertain but persistent change
- focal change that does not clearly sound benign
- mixed or incomplete presentation with some warning signals

## P3 — Routine review priority
Use when the complaint sounds lower concern based on available text, for example:
- soreness or tenderness without a clear lump
- vague change without strong warning signs
- uncertain minor concern with no clear escalation features

Important: Layer 1 still does **not** decide whether the patient is benign or malignant. It only helps prioritize review.

---

# Input / output contract

## Input
Free-text patient complaint, for example:

> “I noticed a firm lump near the outer side of my right breast that has not gone away for a few weeks.”

## Internal structured extraction schema
Recommended fields:

```json
{
  "lump_present": true,
  "pain_present": false,
  "firmness": "firm",
  "shape_feel": "unknown",
  "skin_change": false,
  "nipple_change": false,
  "discharge": false,
  "underarm_swelling": false,
  "duration": "few_weeks",
  "laterality": "right",
  "location_detail": "outer_side",
  "uncertainty_flag": false
}
```

## Output
Recommended response payload:

```json
{
  "priority_bucket": "P2_expedited_review",
  "reasoning_summary": [
    "A lump is described in the breast.",
    "The lump is described as firm.",
    "The change appears persistent over a period of weeks."
  ],
  "missing_information": [
    "Any skin dimpling or nipple changes?"
  ],
  "handoff_ready": true
}
```

---

# Design principles

## 1. LLM for extraction + controlled decision logic
For v1, use the LLM primarily to:
- read the remark
- normalize patient language
- extract structured fields

Then use a **controlled priority-mapping layer** to assign P1/P2/P3.

This is preferable to letting the LLM freely invent the final decision each time.

## 2. Deterministic post-processing
Priority assignment should be reproducible:
- same symptom pattern → same priority output
- easier debugging
- easier auditing
- easier future MCP wrapping if desired

## 3. Ask for clarification only when useful
For v1, one follow-up question is enough if critical information is missing.

Example:
- “Do you notice any skin dimpling or nipple changes?”

## 4. Keep the output short and useful
The first layer should not produce a long essay.
It should return:
- extracted signals
- priority bucket
- short reasoning
- optional clarifying question
- disclaimer

---

# Recommended implementation strategy

## Option A — Recommended for v1
**Simple app + extraction prompt + rules engine**

Components:
- chatbot UI (Streamlit or lightweight web interface)
- extraction prompt
- structured schema parser
- priority mapping function
- handoff serializer

Why:
- fast to build
- transparent
- easy to debug
- enough for a strong prototype

## Option B — MCP-based version (recommended later)
Use MCP only when:
- you want each layer to become a modular tool/service
- you want multi-agent orchestration
- you want reusable tool contracts for demo or platform growth

Possible future MCP servers:
- `symptom-extractor`
- `priority-triage-engine`
- `morphology-predictor`
- `next-step-recommender`

For v1, MCP is likely **unnecessary complexity**. Build the logic first, then wrap it later if needed.

---

# Suggested tech stack

## v1 stack
- Python
- Streamlit
- pydantic or dataclasses for schema validation
- one LLM API for extraction
- plain Python rules engine for priority logic
- optional logging to JSON or CSV

## Optional later additions
- MCP wrappers
- vector retrieval for guidelines
- session memory
- audit dashboard

---

# Roadmap phases

# Phase 0 — Freeze the layer contract

## Step 0.1 — Define the exact purpose
Write a one-sentence definition:

> The patient ingestion layer reads a free-text complaint, extracts relevant symptom signals, and assigns a review-priority bucket for downstream diagnostic handling.

**Verification**
- The team can explain Layer 1 in under 20 seconds.
- Everyone agrees it is not a diagnosis engine.

**Deliverable**
- short architecture statement in README / docs

---

## Step 0.2 — Freeze the boundary with Layer 2
Document the handoff:

Layer 1 outputs:
- structured symptom fields
- priority bucket
- reasoning
- metadata

Layer 2 expects:
- downstream numeric feature values from black-box analysis
- not patient text as a substitute for diagnostic data

**Verification**
- No one on the team is treating remarks as a source of WDBC feature values.

**Deliverable**
- handoff schema doc

---

# Phase 1 — Define the symptom schema

## Step 1.1 — Finalize extraction fields
Recommended fields:
- lump_present
- pain_present
- firmness
- shape_feel
- skin_change
- nipple_change
- discharge
- underarm_swelling
- duration
- laterality
- location_detail
- uncertainty_flag

**Verification**
- Fields cover the majority of synthetic remarks and realistic patient complaints.

**Deliverable**
- `docs/patient_ingestion_schema.md`

---

## Step 1.2 — Define allowed values
Examples:
- firmness: soft / smooth / firm / hard / unknown
- duration: recent / few_days / few_weeks / persistent / unknown
- laterality: left / right / bilateral / unknown

**Verification**
- No free-text chaos inside the structured schema.

**Deliverable**
- enum/value reference

---

## Step 1.3 — Define missing-data behavior
Decide when the chatbot should:
- proceed with available data
- ask one follow-up question
- mark uncertainty and keep the current priority conservative

**Verification**
- Missing data handling is consistent.

**Deliverable**
- missing-info rules section

---

# Phase 2 — Build the priority logic

## Step 2.1 — Create symptom-to-priority mapping rules
Examples:

### Likely P1 triggers
- hard/firm lump + persistence
- skin dimpling
- nipple inversion or discharge
- underarm swelling
- multiple concerning signs

### Likely P2 triggers
- new lump with limited detail
- persistent focal change
- uncertain but notable structural change

### Likely P3 triggers
- soreness only
- vague mild concern
- no clear warning sign described

**Verification**
- You can explain why each example maps to its bucket.

**Deliverable**
- `docs/priority_mapping_spec.md`

---

## Step 2.2 — Add reasoning template
The output should always include:
- detected signals
- why those signals matter for urgency
- short non-diagnostic disclaimer

Example:
- “A breast lump is described.”
- “The change appears persistent.”
- “Because the complaint includes a firm, persistent lump, this case is being prioritized for earlier review.”

**Verification**
- A non-technical user can understand the rationale.

**Deliverable**
- reasoning template spec

---

## Step 2.3 — Add tie-breaking / ambiguity handling
Examples:
- lump present but pain only and no persistence
- multiple unknown fields
- mixed reassuring and concerning signals

Define how ambiguous cases map:
- often to P2 if meaningful concern exists
- otherwise P3 with clarification request

**Verification**
- Edge cases do not produce random outputs.

**Deliverable**
- ambiguity rules section

---

# Phase 3 — Implement extraction pipeline

## Step 3.1 — Build the extraction prompt
The prompt should instruct the LLM to:
- read the patient complaint
- extract only supported fields
- return structured JSON
- avoid diagnosing
- mark unknown when unclear

**Verification**
- 10–20 sample remarks parse consistently.

**Deliverable**
- `prompts/patient_ingestion_extract.txt`

---

## Step 3.2 — Add schema validation
Use Pydantic or equivalent so malformed LLM output is corrected or rejected safely.

**Verification**
- Invalid outputs do not crash the pipeline.

**Deliverable**
- `src/patient_ingestion/schema.py`

---

## Step 3.3 — Implement deterministic priority mapper
Create a Python function:

```python
assign_priority(extracted_symptoms) -> priority_bucket, reasoning_summary
```

**Verification**
- Same input schema always returns the same bucket.

**Deliverable**
- `src/patient_ingestion/priority_mapper.py`

---

# Phase 4 — Build the chatbot interface

## Step 4.1 — Create a simple UI
Recommended v1:
- one text input
- submit button
- priority result card
- reasoning bullets
- extracted fields expander
- disclaimer footer

**Verification**
- A user can paste a complaint and get a result in one interaction.

**Deliverable**
- `app.py` or `pages/0_Intake.py`

---

## Step 4.2 — Add clarification flow
If critical information is missing, ask one short follow-up question.

Examples:
- “Do you notice any skin dimpling?”
- “Has this lump stayed for more than a few weeks?”
- “Is there any nipple discharge?”

**Verification**
- Follow-up works without breaking the chat flow.

**Deliverable**
- clarification state handler

---

## Step 4.3 — Add handoff output panel
Display the structured payload that would be passed downstream.

Example:
- priority bucket
- extracted symptoms
- handoff id / timestamp
- handoff_ready = true

**Verification**
- Team can see how Layer 1 hands off to Layer 2.

**Deliverable**
- handoff card component

---

# Phase 5 — Validation and evaluation

## Step 5.1 — Test on the synthetic remarks dataset
Use the generated `patient_remark` column to test:
- extraction quality
- priority consistency
- ambiguous case handling

**Verification**
- The system handles most rows without parse failure.
- Priority output distribution is sensible.

**Deliverable**
- evaluation notebook / CSV of outputs

---

## Step 5.2 — Manual review sample
Review at least 30–50 outputs for:
- medical plausibility
- wording quality
- correct handling of missing info
- overly aggressive or overly weak prioritization

**Verification**
- Team agrees the outputs feel coherent and safe for a prototype.

**Deliverable**
- `findings_layer1_review.md`

---

## Step 5.3 — Stress-test adversarial or unclear inputs
Examples:
- vague complaint
- contradictory complaint
- very short complaint
- non-breast complaint
- panic-driven wording with little substance

**Verification**
- The system stays stable and conservative.

**Deliverable**
- edge-case test set

---

# Phase 6 — Integration into the 3-layer system

## Step 6.1 — Define Layer 1 → Layer 2 contract
When priority is assigned:
- create a handoff object
- mark the case for downstream black-box analysis
- do not attempt to fabricate numeric features

**Verification**
- Clear interface boundary is documented.

**Deliverable**
- `docs/layer1_to_layer2_contract.md`

---

## Step 6.2 — Align Layer 2 roadmap terminology
Update the old morphology roadmap so it is labeled clearly as:

> Layer 2 — Diagnostic Morphology Analysis

not the whole system.

**Verification**
- Architecture docs no longer imply Layer 2 is the full platform.

**Deliverable**
- updated system architecture note

---

## Step 6.3 — Prepare for Layer 3
Reserve fields in the handoff object that later support:
- morphology result
- confidence / explanation
- recommended next diagnostic steps

**Verification**
- The architecture can expand cleanly without rework.

**Deliverable**
- forward-compatible schema version

---

# Suggested file structure

```text
project/
├── app.py
├── data/
│   ├── wdbc.dataAndRemarks
│   └── wdbc.data
├── docs/
│   ├── patient_ingestion_layer_roadmap.md
│   ├── patient_ingestion_schema.md
│   ├── priority_mapping_spec.md
│   ├── layer1_to_layer2_contract.md
│   └── findings_layer1_review.md
├── prompts/
│   └── patient_ingestion_extract.txt
├── src/
│   ├── patient_ingestion/
│   │   ├── schema.py
│   │   ├── extractor.py
│   │   ├── priority_mapper.py
│   │   ├── reasoning.py
│   │   └── handoff.py
│   ├── train_model.py
│   └── explain.py
├── pages/
│   ├── 0_Intake.py
│   ├── 1_Explore.py
│   ├── 2_Predict.py
│   └── 3_Simulate.py
└── README.md
```

---

# Incremental checklist

## Phase 0 — Layer contract
- [ ] Layer 1 purpose frozen
- [ ] Layer 1 / Layer 2 boundary frozen

## Phase 1 — Schema
- [ ] extraction fields defined
- [ ] allowed values defined
- [ ] missing-info behavior defined

## Phase 2 — Priority logic
- [ ] P1 / P2 / P3 rules documented
- [ ] reasoning template documented
- [ ] ambiguity rules documented

## Phase 3 — Extraction pipeline
- [ ] extraction prompt built
- [ ] schema validation works
- [ ] deterministic priority mapping works

## Phase 4 — UI
- [ ] chatbot input works
- [ ] clarification flow works
- [ ] handoff panel works

## Phase 5 — Evaluation
- [ ] tested on synthetic remarks dataset
- [ ] manual review completed
- [ ] edge-case tests completed

## Phase 6 — Integration
- [ ] Layer 1 handoff contract documented
- [ ] Layer 2 roadmap relabeled as Layer 2
- [ ] Layer 3 compatibility reserved

---

# Risk management

## Risk: LLM outputs inconsistent fields
**Mitigation:** strict schema validation + deterministic fallback handling.

## Risk: priority assignment becomes too “creative”
**Mitigation:** extraction by LLM, bucket assignment by fixed rules.

## Risk: symptom text is treated as diagnosis
**Mitigation:** keep all wording focused on urgency / priority, not malignancy prediction.

## Risk: synthetic remarks are too label-leaky
**Mitigation:** preserve ambiguity and overlap; validate manually.

## Risk: too much architecture too early
**Mitigation:** start with a simple app and rules engine. Consider MCP only later.

---

# Recommended first build

For the first implementation, keep it small:

1. One text box
2. One extraction prompt
3. One validated symptom schema
4. One deterministic priority mapper
5. One result card with reasoning and disclaimer
6. One handoff payload

That is enough to make Layer 1 real.

---

# Suggested short pitch

> CVision’s patient ingestion layer reads a patient’s complaint, extracts clinically relevant symptom signals, and assigns a review-priority bucket to help downstream diagnostic workflows focus earlier on more concerning cases. It does not diagnose cancer from text; it prioritizes review and prepares a structured handoff for deeper analysis.

---

# References
1. NICE Suspected cancer: recognition and referral (NG12) — symptom-based referral urgency guidance.
2. American Cancer Society — Breast Cancer Signs and Symptoms.
3. Previous morphology roadmap should now be treated as **Layer 2** of the full CVision architecture.
