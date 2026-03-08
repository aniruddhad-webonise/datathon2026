# CVision Layer 3 — Diagnostic Recommendation Implementation Guide

**Purpose:** A granular, reversible implementation checklist for the Diagnostic Recommendation Layer. Use alongside [cvision_layer3_recommendation_roadmap_v3.md](cvision_layer3_recommendation_roadmap_v3.md) for goals and scope.

**Principles:**
- Each step is **small** and **atomic**
- Each step has a **verification** command or checkpoint
- Each step is **reversible** (or notes when it isn’t)

**Layer 3 scope:** Given patient context and morphology evidence, recommend the next diagnostic step. Layer 3 does **not** diagnose cancer or recommend treatment; it provides decision-support for diagnostic pathway selection only.

---

## Before You Start

**Prerequisites:**
- Python 3.9+
- Project root: `datathon/breast+cancer+wisconsin+diagnostic/`
- Layer 2 (morphology model) already implemented in `src/train_model.py`, `src/explain.py`
- Layer 1 (patient ingestion) already implemented in `src/patient_ingestion/`

**Reversibility baseline:** If you use git, commit after each phase. To revert: `git checkout -- <files>` or `git reset --hard HEAD~1` (use with care).

**Existing assets:**
- `models/logreg.pkl` — trained logistic regression + scaler
- `src/train_model.py` — `load_saved_model`, `FEATURE_COLUMNS`, `get_train_test_split`
- `src/explain.py` — `explain_prediction_shap`, `shap_to_story`
- `pages/3_Simulate.py` — pattern for median imputation when only subset of features is provided

**Feature bridging note:** Layer 2 expects **30 features**. The roadmap exposes **6** in the UI. Use **median imputation** for the remaining 24 (same pattern as Simulator). Alternatively, offer "Load from sample" to pre-fill all 30 from a test-set row.

**UI flexibility:** The UI should **not** require all six morphology values. Use sensible defaults (e.g. median from training data), optional sample loading, and minimal manual entry required. This makes the demo smoother.

---

## Phase 0 — Freeze the Layer Contract

### 0.1 Define the exact purpose

Write a one-sentence definition for Layer 3.

**Definition:**
> Layer 3 receives patient context and morphology evidence, and recommends the next diagnostic step to clarify or confirm the case.

**Deliverable:** Add a "Layer 3 purpose" section to `docs/cvision_layer3_contract.md` (or extend existing contract doc) with:
- One-sentence purpose
- Explicit statement: *Layer 3 does not diagnose cancer and does not recommend treatment*
- 2–3 bullet points (recommend diagnostic pathway, use priority + morphology + context, return structured reasoning)

**Verify:** A teammate can explain Layer 3 in under 20 seconds.

**Revert:** Edit or delete the contract doc.

---

### 0.2 Freeze the boundary with Layers 1 and 2

Document what Layer 3 receives and what it does not do.

**Layer 3 receives:**
- `priority_bucket` (P0/P1/P2/P3) — from Layer 1, optional
- `malignancy_probability` — from Layer 2
- `top_morphology_features` — from Layer 2 (SHAP drivers)
- Clinical context: `age`, `pregnancy_status`, `prior_imaging_status`, `prior_biopsy_status` — optional, may be missing

**Layer 3 does not:**
- Diagnose cancer
- Recommend treatment, surgery, or chemotherapy
- Override clinical judgment

**Deliverable:** Add "Layer 3 ↔ Layer 1/2 boundary" section to the contract doc.

**Verify:** No one treats Layer 3 output as a diagnosis.

**Revert:** Edit the contract doc.

---

## Phase 1 — Define the Recommendation Schema

### 1.1 Define recommendation categories

Document the six recommendation categories (R1–R6) and when each applies.

**Categories:**
- **R1** — Specialist Breast Clinic Review
- **R2** — Targeted Breast Ultrasound
- **R3** — Diagnostic Mammography / Tomosynthesis
- **R4** — Image-Guided Core Needle Biopsy
- **R5** — Imaging–Pathology Correlation
- **R6** — Lower-intensity reassessment / clinician-confirmed follow-up (prototype: "short-interval follow-up" when malignancy probability is low and no strong structural red flags remain; appropriate only when used conservatively in a prototype — not a universal clinical instruction)

**Deliverable:** `docs/cvision_layer3_recommendation_spec.md` with category definitions and trigger conditions (from roadmap §7).

**Verify:** Each category has a clear, medically grounded trigger.

**Revert:** Edit the spec.

---

### 1.2 Define the input contract

Specify the `Layer3Input` structure and allowed values.

**Fields:**
- `priority_bucket`: `P0_not_applicable` | `P1_highest_review_priority` | `P2_expedited_review_priority` | `P3_routine_review_priority` | `None` (missing)
- `malignancy_probability`: float 0–1
- `top_morphology_features`: list of (feature_name, shap_value) or similar
- `age`: int | None (years)
- `pregnancy_status`: `none` | `pregnant` | `lactating` | `unknown` | None
- `prior_imaging_status`: `none` | `ultrasound_completed` | `mammography_completed` | `unknown` | None
- `prior_biopsy_status`: `none` | `fna_performed` | `core_biopsy_performed` | `unknown` | None

**Missing-field behavior:** Treat as `unknown` or `None`; handle conservatively (e.g. when age unknown, do not assume <30 or ≥40).

**Deliverable:** Add "Input contract" section to `docs/cvision_layer3_recommendation_spec.md`.

**Verify:** Every field has defined allowed values and missing behavior.

**Revert:** Edit the spec.

---

### 1.3 Define the output contract

Specify the `Layer3Output` structure.

**Fields:**
- `recommendation_code`: R1 | R2 | R3 | R4 | R5 | R6
- `recommendation_label`: human-readable string
- `reasoning`: list of strings (bullets)
- `disclaimer`: string (decision-support only; must be interpreted by clinician)
- `not_applicable`: bool — True when P0; no recommendation produced

**Deliverable:** Add "Output contract" section to the spec.

**Verify:** Output structure supports UI display and audit logging.

**Revert:** Edit the spec.

---

### 1.4 Define P0 handling

When `priority_bucket == P0_not_applicable`, Layer 3 must not produce a diagnostic recommendation.

**Rule:**
- If `priority_bucket == P0_not_applicable` → return `not_applicable=True`, `recommendation_code=None`, message: "Layer 3 recommendation not applicable — complaint not related to breast diagnostic workflow."

**Deliverable:** Add "P0 handling" section to the spec.

**Verify:** P0 path is explicit and does not fall through to R1–R6.

**Revert:** Edit the spec.

---

## Phase 2 — Implement Core Rule Engine

### 2.1 Create recommendation mapper module

Create `src/diagnostic_recommendation/` package with `recommendation_mapper.py`.

**Function:** `recommend(priority_bucket, malignancy_probability, top_morphology_features=None, **context) -> dict`

**Logic (Phase 2 — priority + malignancy only):**
1. If `priority_bucket == "P0_not_applicable"` → return P0 response
2. If `priority_bucket in (P1,) and malignancy_probability >= 0.80` → R4 (core biopsy) or R1 (specialist)
3. If `priority_bucket in (P1, P2) and 0.50 <= malignancy_probability < 0.80` → R2 (ultrasound) or R3 (mammography)
4. If `priority_bucket == P3 and malignancy_probability < 0.50` → R6 (lower-intensity reassessment; see R6 wording in Phase 1.1)
5. If `priority_bucket in (P2, P3) and malignancy_probability >= 0.80` → R1 (specialist) — "priority low but morphology highly suspicious"
6. Default fallback → R1 (conservative) or R6 (if prob very low)

**Deliverable:** `src/diagnostic_recommendation/recommendation_mapper.py`

**Verify:**
```bash
uv run python -c "
from src.diagnostic_recommendation.recommendation_mapper import recommend
# P0
r = recommend('P0_not_applicable', 0.9)
assert r.get('not_applicable') == True
# P1 + high prob
r = recommend('P1_highest_review_priority', 0.85)
assert r['recommendation_code'] in ('R1', 'R4')
# P3 + low prob
r = recommend('P3_routine_review_priority', 0.2)
assert r['recommendation_code'] == 'R6'
print('OK: core mapper works')
"
```

**Revert:** Remove `src/diagnostic_recommendation/` directory.

---

### 2.2 Add reasoning template

Each recommendation must include structured reasoning bullets.

**Deliverable:** In `recommendation_mapper.py`, add a helper that returns 2–4 reasoning bullets per recommendation code. Example for R2: "Morphology features indicate intermediate malignancy probability." / "Imaging helps determine cystic vs solid lesion structure." / "Imaging results guide whether biopsy may be needed."

**Verify:** Every recommendation has non-empty `reasoning` list.

**Revert:** Simplify to placeholder reasoning.

---

### 2.3 Add disclaimer

Every output must include the safety disclaimer.

**Text:** "This recommendation is decision-support only and must be interpreted by a qualified clinician."

**Deliverable:** Add `disclaimer` field to every `recommend` output.

**Verify:** Output always contains disclaimer.

**Revert:** Remove disclaimer from output.

---

## Phase 3 — Clinical Context Integration

### 3.1 Extend mapper for age

When `age` is provided:
- `age < 30` → favor R2 (ultrasound) over R3 (mammography) when both are plausible
- `age >= 40` → favor R3 (mammography) when structural imaging needed
- `age is None` → do not assume; use morphology + priority only

**Deliverable:** Update `recommend` to accept `age` and adjust logic when present.

**Verify:** Pass `age=25` and `age=45` to same (priority, prob) pair; recommendations may differ where age affects pathway.

**Revert:** Remove age logic; treat as Phase 2.

---

### 3.2 Extend mapper for pregnancy/lactation

When `pregnancy_status in ("pregnant", "lactating")` → favor R2 (ultrasound) over R3 (mammography).

**Deliverable:** Update `recommend` to accept `pregnancy_status`.

**Verify:** Pregnancy status shifts recommendation toward ultrasound when applicable.

**Revert:** Remove pregnancy logic.

---

### 3.3 Extend mapper for prior imaging and biopsy

Add explicit R5 (Imaging–Pathology Correlation) triggers:

- **If prior imaging exists and morphology remains concerning** → prefer R5 (imaging–pathology correlation needed before next step)
- **If FNA is already done and evidence is discordant or incomplete** (e.g. symptom priority high but morphology low, or vice versa) → prefer R5

When `prior_imaging_status == "mammography_completed"` or `prior_biopsy_status == "core_biopsy_performed"` → consider R5 or next step (e.g. biopsy if imaging already done).

**Deliverable:** Update `recommend` to accept `prior_imaging_status`, `prior_biopsy_status` and implement R5 triggers. Document behavior when these are present.

**Verify:** Prior imaging/biopsy changes recommendation where appropriate; R5 fires when triggers are met.

**Revert:** Remove prior-imaging/biopsy logic.

---

### 3.4 Define defaults for missing context

Document and implement. **For v1, pick one behavior explicitly:**

- **In the app:** Use **"no Layer 1 mode"** — when the user selects "Not provided" for priority, pass `priority_bucket=None` and treat it as a distinct mode (no Layer 1 input). The mapper should handle `None` explicitly (e.g. use morphology + context only; do not silently assume P3).
- **In internal tests:** Allow a fallback default (e.g. P3) if needed for robustness when testing without Layer 1.

- `age is None` → do not use age in rules
- `pregnancy_status is None` → assume `unknown`; do not favor ultrasound
- `prior_imaging_status is None` → assume `none`
- `prior_biopsy_status is None` → assume `none`

**Deliverable:** Add "Missing context defaults" to spec; implement in mapper. Document that app uses "no Layer 1 mode" when priority is not provided.

**Verify:** All-None input produces a valid recommendation (no crash); app behavior is unambiguous when "Not provided" is selected.

**Revert:** Remove default handling; require all fields.

---

## Phase 4 — Morphology Bridge and Layer 2 Integration

### 4.1 Create morphology-to-probability helper

Layer 3 needs `malignancy_probability` and `top_morphology_features`. These come from Layer 2.

**Function:** `get_morphology_inference(feature_values: dict) -> (float, list)`

- Accept a dict of feature name → value (e.g. the 6 UI features)
- Fill missing features with median from training data (same as Simulator)
- Call `load_saved_model`, transform, `predict_proba`, `explain_prediction_shap`
- Return `(malignancy_probability, top_morphology_features)`

**Deliverable:** `src/diagnostic_recommendation/morphology_bridge.py` or add to existing module.

**Verify:**
```bash
uv run python -c "
from src.diagnostic_recommendation.morphology_bridge import get_morphology_inference
from src.data_loader import load_data
df = load_data(drop_id=True)
row = df.iloc[0]
vals = {c: row[c] for c in ['radius_mean','texture_mean','area_mean','concavity_mean','concave_points_mean','symmetry_mean']}
prob, top = get_morphology_inference(vals)
assert 0 <= prob <= 1
assert len(top) > 0
print('OK: morphology bridge works')
"
```

**Revert:** Remove morphology bridge.

---

### 4.2 Add "Load from sample" option

Allow pre-filling all 30 features from a test-set sample (by index or ID). This avoids median imputation when user wants to explore a real case.

**Deliverable:** Helper `get_sample_features(sample_id_or_index) -> dict` that returns full 30-feature dict. Used by UI to pre-fill.

**Verify:** Loading a test sample yields valid probability and recommendation.

**Revert:** Remove load-from-sample helper.

---

## Phase 5 — Build Interactive UI

### 5.1 Create Recommend page skeleton

Add `pages/4_Recommend.py` (or `4_Diagnostic_Recommendation.py`).

- Section: Morphology inputs — 6 sliders or number inputs with **sensible defaults** (median); not all required; "Load from sample" populates all 30 from test set
- Section: Clinical context (age, pregnancy, prior imaging, prior biopsy — optional)
- Section: Layer 1 priority (dropdown: P0/P1/P2/P3 or **"Not provided"** — no Layer 1 mode per Phase 3.4)
- "Load from sample" button — populates from test set
- "Get recommendation" button
- Placeholder for result

**Deliverable:** `pages/4_Recommend.py`

**Verify:** `uv run streamlit run app.py` — Recommend page appears in sidebar; all inputs render.

**Revert:** Delete the page.

---

### 5.2 Wire morphology and Layer 2

On "Get recommendation":
1. Collect 6 feature values (or full 30 if loaded from sample)
2. Call `get_morphology_inference` to get probability and top drivers
3. Display malignancy probability and top drivers

**Verify:** Entering values and clicking yields probability and drivers.

**Revert:** Remove wiring; keep placeholder.

---

### 5.3 Wire recommendation engine

On "Get recommendation":
1. Get `malignancy_probability` and `top_morphology_features` from step 5.2
2. Get `priority_bucket` from dropdown (or None if "Not provided")
3. Get clinical context from inputs
4. Call `recommend(...)`
5. Display: recommendation label, reasoning bullets, disclaimer

**Verify:** Full flow works; P0 shows "not applicable" message.

**Revert:** Remove recommendation display.

---

### 5.4 Add explanation and disclaimer

Ensure the page displays:
- Recommendation label (e.g. "Targeted Breast Ultrasound")
- Reasoning bullets
- Disclaimer in a visible caption or info box

**Verify:** User sees clear reasoning and disclaimer.

**Revert:** Remove disclaimer display.

---

### 5.5 Update app navigation

Update `app.py` (or sidebar) to include "Recommend (Layer 3)" in the navigation.

**Verify:** All four layers (Intake, Explore, Predict, Simulate, Recommend) are accessible.

**Revert:** Remove Recommend from navigation.

---

## Phase 6 — Evaluation

### 6.1 Create scenario test script

Create `scripts/verify_layer3.py` that tests the recommendation mapper with fixed inputs:

1. P0 → not applicable
2. P1 + prob 0.85 → R1 or R4
3. P1 + prob 0.60 → R2 or R3
4. P3 + prob 0.20 → R6
5. P3 + prob 0.85 → R1 (morphology overrides low priority)
6. Missing priority (None) + prob 0.50 → valid recommendation (no Layer 1 mode; mapper handles explicitly)

**Deliverable:** `scripts/verify_layer3.py`

**Verify:** `uv run python scripts/verify_layer3.py` — all scenarios pass; no crashes.

**Revert:** Delete script.

---

### 6.2 Evaluate scenario matrix

Run manual or scripted checks for:
- high morphology + high priority
- high morphology + low priority
- low morphology + high priority
- low morphology + low priority
- incomplete context (all optional fields None)

**Add context-sensitive scenarios** (same morphology, vary one context field):
- same morphology + different age (e.g. age 25 vs 45) — recommendations should differ where age affects pathway
- same morphology + pregnancy/lactation flipped (none vs pregnant) — should favor ultrasound when pregnant
- same morphology + prior imaging flipped (none vs mammography_completed) — should shift toward R5 or next step when prior imaging exists

**Deliverable:** `docs/findings_layer3_evaluation.md` with notes on plausibility and context sensitivity.

**Verify:** Recommendations remain medically plausible across scenarios; context fields actually change the output where expected.

**Revert:** Edit or delete findings doc.

---

## Quick Reference — Verification Commands

| Phase | One-liner verification |
|-------|-------------------------|
| 0.1 | Contract doc exists; purpose is one sentence |
| 1.1 | Spec has R1–R6 with trigger conditions |
| 2.1 | `uv run python -c "from src.diagnostic_recommendation.recommendation_mapper import recommend; recommend('P0_not_applicable', 0.9)"` |
| 4.1 | `uv run python -c "from src.diagnostic_recommendation.morphology_bridge import get_morphology_inference; get_morphology_inference({'radius_mean': 15})"` |
| 5.1 | `uv run streamlit run app.py` — Recommend page visible |
| 6.1 | `uv run python scripts/verify_layer3.py` — no failures |

---

## Rollback Cheat Sheet

| What to undo | How |
|--------------|-----|
| Contract / spec docs | `git checkout docs/cvision_layer3_*.md` |
| diagnostic_recommendation module | `rm -rf src/diagnostic_recommendation/` |
| Recommend page | `rm pages/4_Recommend.py` (or equivalent) |
| Verification script | `rm scripts/verify_layer3.py` |

---

## Layer 3 Feature Set (UI)

The roadmap specifies 6 morphology features for manual entry:

| Feature | Description |
|---------|-------------|
| radius_mean | Mean radius of nuclei |
| texture_mean | Mean texture (gray-scale std) |
| area_mean | Mean area of nuclei |
| concavity_mean | Mean concavity of contour |
| concave_points_mean | Mean concave portions |
| symmetry_mean | Mean symmetry |

**Bounds:** Use min/max from training data (same as Simulator). Remaining 24 features filled with median.

---

*Reference: [cvision_layer3_recommendation_roadmap_v3.md](cvision_layer3_recommendation_roadmap_v3.md)*
