# CVision Layer 3 — Diagnostic Recommendation Contract

## Layer 3 Purpose

Layer 3 receives patient context and morphology evidence, and recommends the next diagnostic step to clarify or confirm the case.

**Layer 3 does not diagnose cancer and does not recommend treatment.**

Layer 3:
- Recommends a diagnostic pathway (e.g. ultrasound, mammography, biopsy, specialist review)
- Uses priority (from Layer 1), malignancy probability (from Layer 2), and clinical context
- Returns structured reasoning and a safety disclaimer

---

## Layer 3 ↔ Layer 1/2 Boundary

### Layer 3 receives

- `priority_bucket` (P0/P1/P2/P3) — from Layer 1, optional; may be "Not provided" (no Layer 1 mode)
- `malignancy_probability` — from Layer 2
- `top_morphology_features` — from Layer 2 (SHAP drivers)
- Clinical context: `age`, `pregnancy_status`, `prior_imaging_status`, `prior_biopsy_status` — optional, may be missing

### Layer 3 does not

- Diagnose cancer
- Recommend treatment, surgery, or chemotherapy
- Override clinical judgment

### Layer 2 expects

- Numeric feature values from morphology analysis (e.g. FNA)
- Layer 3 does not replace Layer 2; it consumes Layer 2 output to recommend next steps
