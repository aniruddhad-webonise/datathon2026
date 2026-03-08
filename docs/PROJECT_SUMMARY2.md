# CVision Layer 1 — Patient Ingestion Implementation Summary

A concise overview of what we built for Layer 1 (Patient Ingestion) and why. See [cvision_patient_ingestion_layer_roadmap.md](cvision_patient_ingestion_layer_roadmap.md), [cvision_layer1_patient_ingestion_schema.md](cvision_layer1_patient_ingestion_schema.md), [cvision_layer1_priority_mapping_spec.md](cvision_layer1_priority_mapping_spec.md), and [LAYER1_IMPLEMENTATION_GUIDE.md](LAYER1_IMPLEMENTATION_GUIDE.md) for full details.

---

## What We Built

An **LLM-powered patient ingestion and priority triage layer** that:

1. **Accepts** a free-text patient complaint via a Streamlit chatbot interface
2. **Extracts** structured symptom signals via Google Gemini API (Gemini 2.5 Pro)
3. **Assigns** a review-priority bucket (P0/P1/P2/P3) using deterministic Python rules
4. **Produces** a handoff payload for downstream layers (Layer 2 morphology model)
5. **Logs** all extractions for auditability
6. **Supports** one optional follow-up question per complaint

---

## Why We Did What We Did

### 1. Layer 1 does not diagnose

**What:** Layer 1 outputs a **priority bucket** (P1 / P2 / P3 or P0_not_applicable), not a diagnosis.

**Why:** The roadmap and schema state: *"Layer 1 does not diagnose cancer."* It answers: *"How urgently should this case be prioritized for downstream diagnostic workup?"* The actual benign/malignant inference happens in Layer 2 (morphology model). This keeps the layer medically safer and avoids overclaiming from symptom text alone.

---

### 2. LLM extraction + deterministic priority mapping

**What:** The LLM extracts a structured schema (Pydantic-validated); a **deterministic Python rules engine** assigns the priority bucket.

**Why:** The implementation guide and priority mapping spec emphasize:
- **Reproducibility** — Same extracted schema → same priority
- **Auditability** — Decisions are traceable to rules
- **Debugging** — Easier to fix logic when extraction and rules are separate
- **Medical safety** — LLM outputs are validated; priority logic is explicit and reviewable

---

### 3. Schema design principles

**What:** Schema fields include `breast_related_complaint`, `lump_present`, `firmness`, `shape_feel`, `duration`, `laterality`, `location_detail`, `uncertainty_flag`, `extraction_completeness`, and `followup_needed` / `followup_question`.

**Why:** The schema doc defines:
- **Controlled values** — Enums and booleans to avoid free-text chaos
- **Uncertainty preservation** — `unknown`, `unclear` where text does not support confident extraction
- **Separation of concerns** — Schema stores *what was said or implied*, not the final priority
- **Non-breast path** — `breast_related_complaint` supports P0_not_applicable for irrelevant complaints (e.g., chest pain, shoulder bump)

---

### 4. Conservative lump extraction and vague-case handling

**What:** The extraction prompt instructs the LLM to set `lump_present = "unknown"` for vague phrases like "unusual area," "something different," "feels odd" unless the patient uses lump/mass/firm/swelling language. The priority mapper assigns **P3** (routine) when a lump is described but firmness/shape are unknown and no other warning signs exist.

**Why:** User feedback showed benign-leaning, vague complaints were over-prioritized (P2). We refined both:
- **Extraction** — Be conservative; do not infer "lump" from vague language
- **Priority rules** — Vague lump without structural detail → routine priority; "ambiguous but concerning" rule now requires at least one explicit concerning signal before assigning P2

---

### 5. One follow-up per complaint

**What:** The UI allows at most one follow-up question. After the user submits an answer, the combined remark is re-processed and the result is updated. A caption explains: *"One follow-up per complaint."*

**Why:** The implementation guide’s formal follow-up rule: *"Ask a follow-up only if the answer could change the bucket; otherwise proceed with conservative assignment."* Limiting to one follow-up prevents annoying loops and keeps the prototype simple.

---

### 6. Handoff boundary with Layer 2

**What:** Layer 1 outputs a structured handoff with `priority_bucket`, `reasoning_summary`, `extracted_symptoms`, `handoff_ready`, `schema_version`, and placeholders for Layer 3. `handoff_ready = False` for P0 cases.

**Why:** The roadmap states that Layer 2 expects **numeric feature values from a separate downstream diagnostic process**, not patient text. Remarks are not a substitute for morphology features. The handoff contract makes this boundary explicit.

---

### 7. Audit logging

**What:** Every extraction is logged to `logs/layer1_audit.jsonl` with `original_remark`, `extracted_symptoms`, `assigned_bucket`, `reasoning_summary`, `followup_used`, `timestamp`, `model_version`, `prompt_version`.

**Why:** The implementation guide recommends logging for auditability and governance. This supports debugging, evaluation, and future review.

---

### 8. Synthetic remarks for evaluation

**What:** `scripts/generate_remarks.py` produces `wdbc.dataAndRemarks` (569 rows) with a `patient_remark` column. Remarks are generated from WDBC morphology features via latent scores (size, irregularity, texture) and template libraries.

**Why:** The WDBC dataset has no patient text. Synthetic remarks let us evaluate Layer 1 on a dataset aligned with the morphology model. The guide follows `docs/synthetic_patient_remarks_generation_guide.md`.

---

### 9. Verification script and HTML report

**What:** `scripts/verify_layer1.py` samples 20 malignant + 10 benign remarks, runs the full pipeline, and writes `reports/layer1_verification.html` with a summary table (counts by priority and diagnosis) and a detailed results table. Console logs track progress during the run.

**Why:** Enables quick visual verification of Layer 1 behavior without running the full app. Useful for regression checks and demos.

---

### 10. Google Gemini API integration

**What:** Uses `google-generativeai` with `GOOGLE_API_KEY` or `GOOGLE_AI_API_KEY` from `.env`. Model: `gemini-2.5-pro`. Safety settings set to `BLOCK_NONE` for medical terms.

**Why:** Tier 1 pricing; one remark = one API call at runtime. Batch verification samples 30 remarks to control cost. API usage aligned with the `essay_rag` project pattern.

---

## Tech choices

| Choice | Why |
|--------|-----|
| **Pydantic** | Schema validation; structured extraction contract |
| **Google Gemini 2.5 Pro** | Strong extraction; same API pattern as essay_rag |
| **Deterministic priority mapper** | Reproducibility, auditability, medical safety |
| **Streamlit** | Quick chatbot UI; session state for follow-up flow |
| **JSONL audit log** | Append-only; easy to parse and analyze |
| **HTML verification report** | Shareable; no app required |

---

## Project structure (Layer 1)

```
├── pages/0_Intake.py           # Patient complaint UI; follow-up flow; result display
├── src/patient_ingestion/
│   ├── schema.py               # ExtractedSymptoms Pydantic model
│   ├── extractor.py            # LLM extraction via Gemini
│   ├── priority_mapper.py      # Deterministic P0/P1/P2/P3 rules
│   ├── handoff.py              # Build handoff payload
│   ├── audit.py                # Log to layer1_audit.jsonl
│   ├── pipeline.py             # process_remark orchestration
│   └── __init__.py             # Exports
├── prompts/
│   └── patient_ingestion_extract.txt   # LLM extraction prompt
├── scripts/
│   ├── generate_remarks.py     # Synthetic remarks → wdbc.dataAndRemarks
│   └── verify_layer1.py        # 30-sample verification → HTML report
├── data/
│   └── wdbc.dataAndRemarks    # 569 rows with patient_remark column
├── logs/
│   └── layer1_audit.jsonl     # Audit trail
├── reports/
│   └── layer1_verification.html
└── docs/
    ├── cvision_layer1_patient_ingestion_schema.md
    ├── cvision_layer1_priority_mapping_spec.md
    ├── cvision_patient_ingestion_layer_roadmap.md
    └── LAYER1_IMPLEMENTATION_GUIDE.md
```

---

## Priority buckets (operational queue priorities)

| Bucket | Label | Typical triggers |
|--------|-------|------------------|
| **P0** | Not applicable / redirect | Non-breast complaint; unclear with no breast signals |
| **P1** | Highest review priority | Structural warning signs; firm/hard lump + persistence; multi-signal concern |
| **P2** | Expedited review priority | Basic lump; persistent focal change; one warning feature; ambiguous but concerning (with at least one concerning signal) |
| **P3** | Routine review priority | Pain only; vague lump without firmness/shape; no structural concern |

---

## References

- [cvision_patient_ingestion_layer_roadmap.md](cvision_patient_ingestion_layer_roadmap.md) — Goals, scope, story-first principles
- [cvision_layer1_patient_ingestion_schema.md](cvision_layer1_patient_ingestion_schema.md) — Extraction fields and allowed values
- [cvision_layer1_priority_mapping_spec.md](cvision_layer1_priority_mapping_spec.md) — Priority mapping rules and medical guidance
- [LAYER1_IMPLEMENTATION_GUIDE.md](LAYER1_IMPLEMENTATION_GUIDE.md) — Step-by-step implementation checklist
