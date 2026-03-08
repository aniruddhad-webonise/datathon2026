# CVision — Product Story & Hackathon Pitch Reference

**Purpose:** Reference document for the hackathon presentation. Use this to tell the story of what we built and why it matters.

---

# 1. Main Takeaway

The cancer treatment pipeline is a **long one**, with multiple diagnostic tests serving as **tree nodes in a decision tree**. The goal is first to determine, with a high degree of certainty, whether a tumour is **malignant or benign**. Only once there is strong confirmation does the actual cancer treatment process get approved.

Each diagnostic step (imaging, FNA, core biopsy, specialist review) produces information that informs the *next* step. The path is not linear — it branches based on what we learn.

---

# 2. The Problem: Time

**The time it takes** is a central challenge.

### 2.1 At the start: Patient remarks → first diagnostic step

**Problem:** Patient remarks are **variable, often inaccurate, or partly accurate**.

- Patients describe symptoms in their own words: "a firm lump," "something unusual," "mild soreness."
- The same underlying condition can be described very differently.
- Vague or incomplete descriptions make it hard to route the case correctly.
- Over-prioritizing wastes resources; under-prioritizing delays care.

**Impact:** Delays in getting from the first complaint to the right first diagnostic step.

### 2.2 After a diagnostic step: Choosing the next route

**Problem:** Deciding the **correct route of diagnostic next steps** based on information inferred from the current diagnostic analysis.

- Morphology (e.g. FNA features) gives one signal; symptom priority gives another.
- Age, pregnancy, prior imaging, and prior biopsy all affect the pathway.
- When evidence is discordant (e.g. high symptom concern but low morphology risk), correlation is needed.
- Clinicians must synthesize multiple inputs to choose: ultrasound, mammography, biopsy, specialist review, or follow-up.

**Impact:** Delays and inefficiency when the next step is not clearly guided by the combined evidence.

---

# 3. What We Built: CVision

**CVision** is an AI-assisted decision-support prototype that addresses both problems by structuring the pipeline into three layers.

```
Patient remark
→ Layer 1: Intake & priority triage
→ [Diagnostic process: imaging, FNA, etc.]
→ Layer 2: Morphology analysis (benign vs malignant probability)
→ Layer 3: Recommended next diagnostic step
```

**CVision does not diagnose cancer and does not recommend treatment.** It supports the diagnostic workflow by:
- Turning variable patient language into structured priority signals
- Interpreting morphology to estimate malignancy probability
- Recommending the next diagnostic step based on combined evidence

---

# 4. How Each Layer Addresses the Problem

### Layer 1 — Patient Intake & Priority Triage

**Addresses:** *Patient remarks are variable and often inaccurate.*

| What it does | Why it helps |
|--------------|--------------|
| Accepts free-text patient complaint | No need for structured medical terminology |
| Extracts structured symptom signals (LLM + schema) | Converts "something unusual" into lump_present, firmness, duration, etc. |
| Assigns priority bucket (P1/P2/P3 or P0) | Routes cases by urgency for downstream workup |
| One optional follow-up question | Clarifies when the answer could change the priority |
| Deterministic rules after extraction | Reproducible, auditable, medically conservative |

**Key message:** We don't force every complaint into the same bucket. We extract what the patient said, then apply explicit rules. Vague complaints get routine priority; clear structural concerns get expedited review.

---

### Layer 2 — Morphology Analysis

**Addresses:** *Determining malignancy probability from diagnostic data.*

| What it does | Why it helps |
|--------------|--------------|
| Uses 30 FNA-derived features (WDBC dataset) | Real morphology from fine-needle aspirate |
| Logistic regression + SHAP | Interpretable: "High concavity pushed toward malignancy" |
| Demarcation charts | Shows how features separate benign vs malignant |
| Test-set-only evaluation | Proper validation on unseen data |
| What-if simulator | Explores how feature changes affect risk |

**Key message:** Morphology gives a probability, not a verdict. SHAP tells the story of *why* — so clinicians and patients can understand the drivers.

---

### Layer 3 — Diagnostic Recommendation

**Addresses:** *Choosing the correct next diagnostic step.*

| What it does | Why it helps |
|--------------|--------------|
| Combines priority + malignancy probability + clinical context | Single recommendation from multiple signals |
| Uses age, pregnancy, prior imaging, prior biopsy | Pathway adapts to patient context (e.g. ultrasound for younger/pregnant) |
| R5 when prior work exists and correlation needed | Handles discordant or incomplete evidence |
| Deterministic rules (R1–R6) | Specialist review, ultrasound, mammography, biopsy, correlation, follow-up |
| Context-specific reasoning | Explains *why* age or prior imaging influenced the choice |

**Key message:** We don't just output a probability. We recommend the next step — ultrasound vs mammography vs biopsy vs specialist review — based on the full picture.

---

# 5. The Full Pipeline (Demo Flow)

For the hackathon pitch, walk through:

1. **Intake (Layer 1)** — Enter a patient complaint (e.g. "I noticed a firm lump in my right breast that hasn't gone away for a few weeks"). Show priority (P1/P2/P3), reasoning, and optional follow-up.
2. **Explore (Layer 2)** — Show how morphology features separate benign vs malignant. Highlight demarcation and SHAP.
3. **Predict (Layer 2)** — Pick a test-set sample. Show malignancy probability, SHAP drivers, predicted vs actual.
4. **Recommend (Layer 3)** — Enter morphology (or load from sample), age, pregnancy, prior imaging. Show how the recommendation changes with context (e.g. age 25 → ultrasound; age 45 → mammography).
5. **Simulate (Layer 2)** — Adjust sliders; watch probability update. Reinforce the story from the data.

---

# 6. Key Pitch Points

- **Problem:** Time lost at the start (variable remarks) and at each branch (choosing next step).
- **Solution:** A 3-layer system that structures intake, interprets morphology, and recommends next steps.
- **Differentiator:** We combine patient language + morphology + clinical context. We don't diagnose — we triage and recommend.
- **Explainability:** SHAP and reasoning at every layer. Transparent, auditable.
- **Safety:** Decision-support only. No treatment recommendations. Clinician in the loop.

---

# 7. Technical Summary (For Q&A)

| Component | Tech |
|------------|------|
| Layer 1 extraction | Google Gemini 2.5 Pro, Pydantic schema |
| Layer 1 priority | Deterministic Python rules |
| Layer 2 model | Logistic regression, StandardScaler, 80/20 stratified split |
| Layer 2 explainability | SHAP LinearExplainer |
| Layer 3 recommendation | Deterministic rules (R1–R6), clinical context |
| UI | Streamlit |
| Data | Wisconsin Diagnostic Breast Cancer (WDBC), 569 samples, 30 features |

---

# 8. References

- [PROJECT_SUMMARY1.md](PROJECT_SUMMARY1.md) — Layer 2 (Explore, Predict, Simulate)
- [PROJECT_SUMMARY2.md](PROJECT_SUMMARY2.md) — Layer 1 (Patient Ingestion)
- [cvision_patient_ingestion_layer_roadmap.md](cvision_patient_ingestion_layer_roadmap.md) — Layer 1 goals
- [cvision_layer3_recommendation_roadmap_v3.md](cvision_layer3_recommendation_roadmap_v3.md) — Layer 3 goals
