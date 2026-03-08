# CVision Layer 3 — Recommendation Specification

## 1. Recommendation Categories (R1–R6)

| Code | Label | Trigger conditions |
|------|-------|--------------------|
| **R1** | Specialist Breast Clinic Review | Symptom priority high; morphology concerning; context incomplete; or priority low but morphology highly suspicious |
| **R2** | Targeted Breast Ultrasound | Lesion characterization needed; cyst vs solid differentiation; pregnancy or younger age favors ultrasound |
| **R3** | Diagnostic Mammography / Tomosynthesis | Structural imaging required; patient age supports mammography |
| **R4** | Image-Guided Core Needle Biopsy | Morphology strongly suspicious; tissue confirmation required |
| **R5** | Imaging–Pathology Correlation | Prior imaging exists and morphology remains concerning; or FNA done and evidence discordant/incomplete |
| **R6** | Lower-intensity reassessment / clinician-confirmed follow-up | Malignancy probability low; no strong structural red flags. Prototype: "short-interval follow-up" — appropriate only when used conservatively; not a universal clinical instruction |

---

## 2. Input Contract (Layer3Input)

| Field | Type | Allowed values | Missing behavior |
|-------|------|----------------|------------------|
| `priority_bucket` | str \| None | `P0_not_applicable`, `P1_highest_review_priority`, `P2_expedited_review_priority`, `P3_routine_review_priority`, `None` | "No Layer 1 mode" — handle explicitly; use morphology + context only |
| `malignancy_probability` | float | 0–1 | Required for recommendation |
| `top_morphology_features` | list | `[(feature_name, shap_value), ...]` | Optional; used for reasoning |
| `age` | int \| None | years | Do not assume; do not use age in rules |
| `pregnancy_status` | str \| None | `none`, `pregnant`, `lactating`, `unknown` | Assume `unknown`; do not favor ultrasound |
| `prior_imaging_status` | str \| None | `none`, `ultrasound_completed`, `mammography_completed`, `unknown` | Assume `none` |
| `prior_biopsy_status` | str \| None | `none`, `fna_performed`, `core_biopsy_performed`, `unknown` | Assume `none` |

---

## 3. Output Contract (Layer3Output)

| Field | Type | Description |
|-------|------|-------------|
| `recommendation_code` | str \| None | R1, R2, R3, R4, R5, R6; None when not_applicable |
| `recommendation_label` | str | Human-readable label |
| `reasoning` | list[str] | Bullet points explaining the recommendation |
| `disclaimer` | str | "This recommendation is decision-support only and must be interpreted by a qualified clinician." |
| `not_applicable` | bool | True when P0; no diagnostic recommendation produced |

---

## 4. P0 Handling

When `priority_bucket == P0_not_applicable`:

- Return `not_applicable=True`
- Return `recommendation_code=None`
- Return message: "Layer 3 recommendation not applicable — complaint not related to breast diagnostic workflow."
- Do **not** produce any R1–R6 recommendation.

---

## 5. R5 Explicit Triggers

- **If prior imaging exists and morphology remains concerning** → prefer R5 (imaging–pathology correlation needed before next step)
- **If FNA is already done and evidence is discordant or incomplete** (e.g. symptom priority high but morphology low, or vice versa) → prefer R5

---

## 6. Missing Context Defaults

- `priority_bucket is None` → "No Layer 1 mode"; use morphology + context only
- `age is None` → do not use age in rules
- `pregnancy_status is None` → assume `unknown`
- `prior_imaging_status is None` → assume `none`
- `prior_biopsy_status is None` → assume `none`
