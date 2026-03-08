# CVision Layer 1 — Patient Ingestion Implementation Guide

**Purpose:** A granular, reversible implementation checklist for the Patient Ingestion Layer. Use alongside [cvision_patient_ingestion_layer_roadmap.md](cvision_patient_ingestion_layer_roadmap.md) for goals and scope.

**Principles:**
- Each step is **small** and **atomic**
- Each step has a **verification** command or checkpoint
- Each step is **reversible** (or notes when it isn’t)

**Layer 1 scope:** Read a free-text patient complaint → extract symptom signals → assign a review-priority bucket (P1/P2/P3 or P0_not_applicable when not breast-related) → produce a structured handoff. Layer 1 does **not** diagnose cancer; it prioritizes review for downstream diagnostic workup. Priority buckets are **operational queue priorities** (highest / medium / routine), not diagnosis.

**API note:** At runtime, one patient remark = one Gemini API call. Batch evaluation (Phase 5.1) may call the API many times; sample 50–100 synthetic remarks to control cost.

---

## Before You Start

**Prerequisites:**
- Python 3.9+
- Project root: `datathon/breast+cancer+wisconsin+diagnostic/`
- Google API key (Gemini) — needed from Phase 3 onward; stored in `.env`

**Reversibility baseline:** If you use git, commit after each phase. To revert: `git checkout -- <files>` or `git reset --hard HEAD~1` (use with care).

**Existing assets:**
- `data/wdbc.dataAndRemarks` — 569 synthetic patient remarks for evaluation
- `data/wdbc.remarks_audit.csv` — audit columns (remark_family, buckets)
- Layer 2 (morphology model) already implemented in `src/`, `pages/1_Explore.py`, etc.

---

## Phase 0 — Freeze the Layer Contract

### 0.1 Define the exact purpose

Write a one-sentence definition and add a short architecture statement to docs.

**Definition:**
> The patient ingestion layer reads a free-text complaint, extracts relevant symptom signals, and assigns a review-priority bucket for downstream diagnostic handling.

**Deliverable:** `docs/patient_ingestion_layer_contract.md` with:
- One-sentence purpose
- Explicit statement: *Layer 1 does not diagnose cancer*
- 2–3 bullet points on what it does (extract, prioritize, handoff)

**Verify:** A teammate can explain Layer 1 in under 20 seconds.

**Revert:** Delete or edit the contract doc.

---

### 0.2 Freeze the boundary with Layer 2

Document the handoff boundary so no one treats remarks as a source of WDBC feature values.

**Layer 1 outputs:**
- Structured symptom fields (extracted schema)
- Priority bucket (P1 / P2 / P3 or P0_not_applicable for non-breast / irrelevant complaints)
- Reasoning summary
- Handoff metadata

**Layer 2 expects:**
- Numeric feature values from a separate downstream diagnostic process (e.g. FNA analysis)
- **Not** patient text as a substitute for diagnostic data

**Deliverable:** Add a "Layer 1 ↔ Layer 2 boundary" section to `docs/patient_ingestion_layer_contract.md`.

**Verify:** No one on the team is treating remarks as a source of morphology features.

**Revert:** Edit the contract doc.

---

## Phase 1 — Define the Symptom Schema

### 1.1 Finalize extraction fields

Define the structured schema the LLM will populate. Use the roadmap’s recommended fields.

**Fields:**
- `breast_related_complaint` (bool) — `true` if complaint is breast-related, `false` if not (e.g. chest pain, shoulder bump), `unclear` if ambiguous
- `lump_present` (bool)
- `pain_present` (bool)
- `firmness` (enum)
- `shape_feel` (enum)
- `skin_change` (bool)
- `nipple_change` (bool)
- `discharge` (bool)
- `underarm_swelling` (bool)
- `duration` (enum)
- `laterality` (enum)
- `location_detail` (enum or string)
- `uncertainty_flag` (bool)
- `extraction_completeness` (enum) — internal only: `high` / `medium` / `low` (derived from how many fields are `unknown`; helps debugging and analytics)

**Deliverable:** `docs/patient_ingestion_schema.md` with field names and short descriptions.

**Verify:** Fields cover the majority of synthetic remarks in `wdbc.dataAndRemarks` (spot-check 10–20).

**Revert:** Edit the schema doc.

---

### 1.2 Define allowed values

Specify enums and allowed values so the schema stays structured (no free-text chaos).

**Examples:**
- `breast_related_complaint`: `true` | `false` | `unclear`
- `firmness`: `soft` | `smooth` | `firm` | `hard` | `unknown`
- `duration`: `recent` | `few_days` | `few_weeks` | `persistent` | `unknown`
- `laterality`: `left` | `right` | `bilateral` | `unknown`
- `shape_feel`: `rounded` | `uneven` | `irregular` | `unknown`
- `location_detail`: `outer_side` | `nipple` | `armpit` | `upper_outer` | `unknown` (or similar)
- `extraction_completeness`: `high` | `medium` | `low` (internal; can be derived from schema)

**Deliverable:** Add an "Allowed values" section to `docs/patient_ingestion_schema.md` with enum reference.

**Verify:** Every field has a closed set of values or `unknown`.

**Revert:** Edit the schema doc.

---

### 1.3 Define missing-data behavior and follow-up rule

Decide when the chatbot should:
- Proceed with available data
- Ask one follow-up question
- Mark uncertainty and keep priority conservative (e.g. default to P2)

**Formal follow-up rule:** Ask a follow-up **only if the answer could change the bucket**; otherwise proceed with conservative assignment. Example: if lump presence and persistence are already clear, asking about laterality should not block the result. But if "skin change" or "nipple discharge" could move a case from P2 to P1, a follow-up makes sense. This prevents annoying loops.

**Deliverable:** Add a "Missing-info rules" and "Follow-up rule" section to `docs/patient_ingestion_schema.md`.

**Verify:** Rules are consistent and documented.

**Revert:** Edit the schema doc.

---

## Phase 2 — Build the Priority Logic

### 2.1 Create symptom-to-priority mapping rules

Document which symptom patterns map to P0, P1, P2, P3. Priority buckets are **operational queue priorities** (highest / medium / routine), not diagnosis.

**P0 — Not applicable / needs redirect:**
- `breast_related_complaint == false` — complaint is not breast-related (e.g. chest pain, shoulder bump, family history question)
- `breast_related_complaint == unclear` with no breast-specific signals — may need redirect or clarification

**P1 — Highest review priority:**
- hard/firm lump + persistence
- skin dimpling
- nipple inversion or discharge
- underarm swelling
- multiple concerning signs

**P2 — Medium review priority:**
- new lump with limited detail
- persistent focal change
- uncertain but notable structural change

**P3 — Routine review priority:**
- soreness only
- vague mild concern
- no clear warning sign described

**Deliverable:** `docs/priority_mapping_spec.md` with rules and examples.

**Verify:** You can explain why each example maps to its bucket. Non-breast inputs do not get forced into P1/P2/P3.

**Revert:** Edit the spec.

---

### 2.2 Add reasoning template

Define how the output explains the priority in plain language.

**Template elements:**
- Detected signals (e.g. "A breast lump is described.")
- Why those signals matter for urgency
- Short non-diagnostic disclaimer

**Deliverable:** Add a "Reasoning template" section to `docs/priority_mapping_spec.md`.

**Verify:** A non-technical user can understand the rationale.

**Revert:** Edit the spec.

---

### 2.3 Add tie-breaking and ambiguity rules

Define how ambiguous cases map (e.g. lump present but pain only, no persistence).

**Rule of thumb:** When in doubt, often map to P2; otherwise P3 with optional clarification request.

**Deliverable:** Add an "Ambiguity rules" section to `docs/priority_mapping_spec.md`.

**Verify:** Edge cases do not produce random outputs.

**Revert:** Edit the spec.

---

## Phase 3 — Implement Extraction Pipeline

### 3.1 Add .env and Google API setup

Create `.env` with `GOOGLE_API_KEY=...`. Add `python-dotenv` and `google-generativeai` to dependencies. Ensure `.env` is in `.gitignore`.

**Deliverable:**
- `.env` (local only; user provides key)
- `.env.example` with `GOOGLE_API_KEY=your_key_here`
- `pyproject.toml` or `requirements.txt` updated

**Verify:**
```bash
# After adding key to .env
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
key = os.getenv('GOOGLE_API_KEY')
assert key and len(key) > 10, 'GOOGLE_API_KEY not set'
print('OK: API key loaded')
"
```

**Revert:** Remove `.env`, revert dependency changes.

---

### 3.2 Build the extraction prompt

Create a prompt that instructs the LLM to:
- Read the patient complaint
- Set `breast_related_complaint` to `true`/`false`/`unclear` (e.g. chest pain, shoulder bump, family history question → `false`)
- Extract only supported fields
- Return structured JSON
- Avoid diagnosing
- Mark `unknown` when unclear

**Deliverable:** `prompts/patient_ingestion_extract.txt`

**Verify:** Manually run the prompt on 3–5 sample remarks; output is parseable JSON.

**Revert:** Delete or edit the prompt file.

---

### 3.3 Add schema validation (Pydantic)

Define a Pydantic model for the extracted schema. Use it to validate (and optionally correct) LLM output.

**Deliverable:** `src/patient_ingestion/schema.py` with `ExtractedSymptoms` model.

**Verify:**
```bash
python -c "
from src.patient_ingestion.schema import ExtractedSymptoms
d = {'breast_related_complaint': True, 'lump_present': True, 'pain_present': False, 'firmness': 'firm', 'shape_feel': 'unknown',
     'skin_change': False, 'nipple_change': False, 'discharge': False, 'underarm_swelling': False,
     'duration': 'few_weeks', 'laterality': 'right', 'location_detail': 'outer_side', 'uncertainty_flag': False, 'extraction_completeness': 'high'}
m = ExtractedSymptoms(**d)
assert m.lump_present == True
print('OK: schema validates')
"
```

**Revert:** Delete `schema.py` or remove the model.

---

### 3.4 Implement the extractor

Create a function that:
- Takes a patient remark string
- Calls Gemini with the extraction prompt
- Parses JSON response
- Validates with Pydantic
- Returns `ExtractedSymptoms` or raises on failure

**Deliverable:** `src/patient_ingestion/extractor.py` with `extract_symptoms(remark: str) -> ExtractedSymptoms`.

**Verify:**
```bash
python -c "
from src.patient_ingestion.extractor import extract_symptoms
r = 'I noticed a firm lump near the outer side of my right breast that has not gone away for a few weeks.'
s = extract_symptoms(r)
assert s.lump_present == True
assert s.firmness in ('firm', 'hard')
print('OK: extraction works')
"
```

**Revert:** Remove or comment out the extractor.

---

### 3.5 Implement deterministic priority mapper

Create a pure function: `assign_priority(extracted: ExtractedSymptoms) -> (priority_bucket, reasoning_summary)`.

- Same input schema → same output (deterministic)
- No LLM calls in this step
- Must handle `breast_related_complaint == false` → P0_not_applicable

**Deliverable:** `src/patient_ingestion/priority_mapper.py`

**Verify:**
```bash
python -c "
from src.patient_ingestion.schema import ExtractedSymptoms
from src.patient_ingestion.priority_mapper import assign_priority
d = {'breast_related_complaint': True, 'lump_present': True, 'pain_present': False, 'firmness': 'firm', 'shape_feel': 'unknown',
     'skin_change': False, 'nipple_change': False, 'discharge': False, 'underarm_swelling': False,
     'duration': 'few_weeks', 'laterality': 'right', 'location_detail': 'outer_side', 'uncertainty_flag': False, 'extraction_completeness': 'high'}
s = ExtractedSymptoms(**d)
bucket, reasoning = assign_priority(s)
assert bucket in ('P0_not_applicable', 'P1', 'P2', 'P3')
assert len(reasoning) > 0
# Same input twice
b2, r2 = assign_priority(s)
assert bucket == b2
print('OK: priority mapper deterministic')
"
```

**Revert:** Remove the mapper.

---

### 3.6 Implement handoff serializer

Create a function that builds the full response payload:
- priority_bucket
- reasoning_summary
- missing_information (optional)
- handoff_ready
- schema_version (for future compatibility)

**Deliverable:** `src/patient_ingestion/handoff.py` with `build_handoff(extracted, priority, reasoning, missing_info) -> dict`.

**Verify:** Output matches the roadmap’s recommended payload structure.

**Revert:** Remove the handoff module.

---

### 3.7 Add audit logging

Log each request/response for debugging and presentation. Log to JSON file or CSV.

**Log fields:**
- original remark
- extracted schema (or summary)
- assigned bucket
- reasoning summary
- whether follow-up was used
- timestamp
- model / prompt version (if applicable)

**Deliverable:** `src/patient_ingestion/audit.py` or logging in extractor/handoff; output to `logs/layer1_audit.jsonl` or similar.

**Verify:** After one extraction, log file exists and contains the expected fields.

**Revert:** Remove logging; delete log files.

---

## Phase 4 — Build the Chatbot Interface

### 4.1 Create Intake page skeleton

Add `pages/0_Intake.py` as the first page (entry point before Explore/Predict/Simulate).

- One text input for patient complaint
- Submit button
- Placeholder for result (to be wired in 4.2)

**Verify:** `streamlit run app.py` — Intake page appears first in sidebar; input and button render.

**Revert:** Delete `pages/0_Intake.py` or remove from navigation.

---

### 4.2 Wire extraction and display result

On submit:
- Call `extract_symptoms(remark)`
- Call `assign_priority(extracted)`
- Build handoff
- Display: priority bucket, reasoning bullets, disclaimer

Use `st.session_state` to cache result per input so reruns don’t trigger duplicate API calls.

**Verify:** Paste a sample remark; priority and reasoning appear; no duplicate API calls on rerun.

**Revert:** Simplify to placeholder.

---

### 4.3 Add extracted fields expander

Add an expander that shows the raw extracted schema (for debugging and transparency).

**Verify:** User can expand and see structured fields.

**Revert:** Remove expander.

---

### 4.4 Add handoff output panel

Display the structured payload that would be passed downstream (priority, extracted symptoms, handoff_ready, timestamp).

**Verify:** Team can see how Layer 1 hands off to Layer 2.

**Revert:** Remove handoff panel.

---

### 4.5 Add clarification flow (optional for v1)

If critical information is missing **and** the answer could change the bucket, show one follow-up question (e.g. "Do you notice any skin dimpling or nipple changes?"). Otherwise proceed with conservative assignment. See Phase 1.3 follow-up rule.

**Verify:** Follow-up appears only when it could change the bucket; flow doesn’t break.

**Revert:** Remove clarification logic; keep single-pass flow.

---

## Phase 5 — Validation and Evaluation

### 5.1 Test on synthetic remarks (sampled)

Run extraction + priority on a sample of `wdbc.dataAndRemarks` (e.g. 50–100 rows) to check:
- Parse success rate
- Priority distribution (P0/P1/P2/P3) — count how many land in each bucket
- Whether distribution looks believable (e.g. not all P1, not all P3)
- Keyword dominance — e.g. does every "pain" → P2 or every "firm" → P1? Flag if so
- No crashes on edge cases

**Deliverable:** `scripts/evaluate_layer1.py` or a notebook that outputs a summary CSV with bucket counts and basic stats.

**Verify:** Most rows parse; bucket distribution is sensible; no single keyword over-dominates; no unhandled exceptions.

**Revert:** Delete evaluation script; no persistent changes to Layer 1 code.

---

### 5.2 Manual review sample

Review 30–50 outputs for:
- Medical plausibility
- Wording quality
- Correct handling of missing info
- Overly aggressive or weak prioritization

**Deliverable:** `docs/findings_layer1_review.md` with notes.

**Verify:** Team agrees outputs feel coherent and safe for a prototype.

**Revert:** Edit or delete the findings doc.

---

### 5.3 Stress-test edge cases

Test on:
- Vague complaint
- Very short complaint
- Non-breast complaint
- Contradictory wording

**Verify:** System stays stable and conservative (no crashes; sensible fallback).

**Revert:** No code changes; document edge-case behavior.

---

## Phase 6 — Integration

### 6.1 Document Layer 1 → Layer 2 contract

Create `docs/layer1_to_layer2_contract.md` with:
- Handoff payload structure
- What Layer 2 receives (numeric features from separate process)
- What Layer 2 does **not** receive (patient text as morphology input)

**Verify:** Clear interface boundary is documented.

**Revert:** Edit or delete the contract doc.

---

### 6.2 Align Layer 2 terminology

Update README and architecture docs so the morphology model is labeled as **Layer 2 — Diagnostic Morphology Analysis**, not the whole system.

**Verify:** Architecture docs no longer imply Layer 2 is the full platform.

**Revert:** Revert README/docs edits.

---

### 6.3 Reserve Layer 3 fields

Add placeholder fields in the handoff schema for future Layer 3 (morphology result, confidence, recommended next steps).

**Verify:** Schema can expand without rework.

**Revert:** Remove placeholder fields if not needed.

---

## Quick Reference — Verification Commands

| Phase | One-liner verification |
|-------|-------------------------|
| 0.1 | Contract doc exists; purpose is one sentence |
| 1.1 | Schema doc has all 14 fields (incl. breast_related_complaint, extraction_completeness) |
| 3.1 | `python -c "from dotenv import load_dotenv; load_dotenv(); import os; assert os.getenv('GOOGLE_API_KEY')"` |
| 3.4 | `python -c "from src.patient_ingestion.extractor import extract_symptoms; extract_symptoms('I have a lump.')"` |
| 3.5 | Same ExtractedSymptoms → same priority (deterministic); P0 for non-breast |
| 3.7 | Log file exists after one extraction |
| 4.1 | `streamlit run app.py` — Intake page visible |
| 5.1 | `uv run python scripts/evaluate_layer1.py` — no crashes |

---

## Rollback Cheat Sheet

| What to undo | How |
|--------------|-----|
| Contract / schema docs | `git checkout docs/patient_ingestion_*.md docs/priority_mapping_spec.md` |
| patient_ingestion module | `rm -rf src/patient_ingestion/` |
| Prompts | `git checkout prompts/` |
| Intake page | `rm pages/0_Intake.py` |
| .env | Delete `.env`; remove key from environment |
| Audit logs | Delete `logs/layer1_audit.jsonl` (or equivalent) |

---

*Reference: [cvision_patient_ingestion_layer_roadmap.md](cvision_patient_ingestion_layer_roadmap.md)*
