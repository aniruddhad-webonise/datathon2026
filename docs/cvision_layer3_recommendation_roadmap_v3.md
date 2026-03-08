
# CVision — Layer 3 Diagnostic Recommendation Roadmap (Updated)
### Interactive Diagnostic Recommendation Layer
Version 1.2

This document extends the Layer 3 roadmap by clarifying the implementation rules, input contracts, and interactive UI design for the **diagnostic recommendation layer**.

The system continues to follow the safety principle that **CVision does not diagnose cancer and does not recommend treatment**.  
It provides **decision‑support recommendations for next diagnostic steps only**.

---

# 1. Updated Layer Architecture

CVision consists of three logical layers:

Patient Remark  
→ **Layer 1: Patient Intake & Priority Triage**  
→ **Layer 2: Morphology Analysis (Benign vs Malignant probability)**  
→ **Layer 3: Diagnostic Recommendation Engine**

Layer 3 answers:

> Given patient context and morphology evidence, what diagnostic step should occur next to clarify or confirm the case?

---

# 2. Layer 3 Demonstration Interface

Layer 3 includes an **interactive manual input page** that simulates diagnostic decision support.

Users can enter:

• selected morphology feature values  
• patient clinical context  
• optional Layer 1 priority bucket

The system then:

1. Computes malignancy probability using Layer 2 logic
2. Identifies key morphology drivers
3. Uses probability + context to recommend next diagnostic step

This allows demonstration of the full pipeline without requiring clinical system integration.

---

# 3. Interactive UI Design

The WDBC dataset contains **30 morphology features**, but exposing all of them would make the UI confusing and impractical.

Instead, the UI should expose **6 high‑impact morphology features** that capture the main tumor structure signals.

### Recommended Feature Inputs

• radius_mean  
• texture_mean  
• area_mean  
• concavity_mean  
• concave_points_mean  
• symmetry_mean  

These features capture the key morphology properties related to:

• tumor size  
• irregularity  
• texture complexity  

Remaining features can remain internal to the model.

Reference:

Street WN, Wolberg WH, Mangasarian OL.  
*Nuclear feature extraction for breast tumor diagnosis*.  
IS&T/SPIE 1993.

---

# 4. Clinical Context Inputs

The UI should also allow entry of clinical context fields.

### Age

Age affects breast imaging pathway selection.

General guidance:

• **<30 years** — ultrasound commonly used first  
• **≥40 years** — diagnostic mammography commonly used first

Reference:

American College of Radiology (ACR) Appropriateness Criteria — Palpable Breast Masses  
https://acsearch.acr.org/docs/69495/Narrative/

---

### Pregnancy / Lactation Status

Pregnancy and lactation affect imaging modality choice. Ultrasound is typically preferred.

Reference:

ACR Appropriateness Criteria — Breast Imaging of Pregnant and Lactating Women

---

### Prior Imaging Status

Examples:

• none  
• ultrasound completed  
• mammography completed  

This helps determine whether additional imaging or biopsy is appropriate.

---

### Prior Biopsy / FNA Status

Possible values:

• none  
• FNA performed  
• core biopsy performed  

This affects whether recommendations should focus on imaging confirmation or further tissue sampling.

---

### Optional Layer 1 Priority Bucket

Layer 1 triage buckets may optionally be passed into Layer 3.

Possible values:

P0 — not applicable  
P1 — highest priority review  
P2 — expedited review  
P3 — routine review

---

# 5. Layer 3 Input Contract

Layer 3 should receive structured inputs.

### Layer3Input

priority_bucket  
malignancy_probability  
top_morphology_features  
age  
pregnancy_status  
prior_imaging_status  
prior_biopsy_status  

Missing fields should be allowed but handled conservatively.

---

# 6. Handling P0 (Not Applicable)

Layer 1 may output **P0**, meaning the complaint is not related to breast concerns.

Layer 3 behavior:

If priority_bucket == P0

→ return:

"Layer 3 recommendation not applicable — complaint not related to breast diagnostic workflow."

No diagnostic recommendation should be produced.

---

# 7. Diagnostic Recommendation Categories

Layer 3 maps combined signals to a small set of diagnostic pathways.

### R1 — Specialist Breast Clinic Review

Used when:

• symptom priority high  
• morphology evidence concerning  
• context incomplete

Reference:

NICE NG12 Suspected Cancer Referral Guidance  
https://www.nice.org.uk/guidance/ng12

---

### R2 — Targeted Breast Ultrasound

Used when:

• lesion characterization needed  
• cyst vs solid differentiation required  
• pregnancy or younger age suggests ultrasound

Reference:

ACR Appropriateness Criteria — Palpable Breast Masses  
https://acsearch.acr.org/docs/69495/Narrative/

---

### R3 — Diagnostic Mammography / Tomosynthesis

Used when:

• structural imaging required  
• patient age supports mammography

Reference:

ACR Breast Imaging Guidelines

---

### R4 — Image‑Guided Core Needle Biopsy

Used when:

• morphology strongly suspicious  
• tissue confirmation required

Reference:

American Cancer Society — Breast Biopsy Guidance  
https://www.cancer.org/cancer/breast-cancer/screening-tests-and-early-detection/breast-biopsy.html

---

### R5 — Imaging–Pathology Correlation

Used when:

• morphology evidence exists  
• imaging confirmation required  
• signals between layers conflict

---

### R6 — Short‑Interval Follow‑Up

Used when:

• malignancy probability low  
• no structural red flags present

Reference:

American Cancer Society — Breast Cancer Signs and Symptoms  
https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/breast-cancer-signs-and-symptoms.html

---

# 8. Deterministic Rule Logic (Prototype)

Example simplified rules:

If:

priority_bucket == P1  
and malignancy_probability ≥ 0.80  

→ recommend **core needle biopsy or specialist review**

If:

priority_bucket in {P1, P2}  
and 0.50 ≤ malignancy_probability < 0.80  

→ recommend **ultrasound or mammography**

If:

priority_bucket == P3  
and malignancy_probability < 0.50  

→ recommend **routine review or short interval follow‑up**

If:

priority low but morphology highly suspicious

→ recommend **specialist review**

---

# 9. Explanation Template

Layer 3 must always return structured reasoning.

Example:

Recommended Next Step: Targeted Breast Ultrasound

Reasoning:

• Morphology features indicate intermediate malignancy probability  
• Imaging helps determine cystic vs solid lesion structure  
• Imaging results guide whether biopsy may be needed

Disclaimer:

This recommendation is **decision‑support only** and must be interpreted by a qualified clinician.

---

# 10. Implementation Phases

### Phase 1 — Core Rule Engine

Implement mapping:

priority + malignancy probability → recommendation

---

### Phase 2 — Clinical Context Integration

Add logic for:

age  
pregnancy/lactation  
prior imaging  
prior biopsy

---

### Phase 3 — Interactive UI

Build Streamlit page allowing entry of:

• selected morphology features  
• clinical context inputs

Display:

• malignancy probability  
• tumor feature drivers  
• recommendation

---

### Phase 4 — Evaluation

Evaluate scenarios:

1. high morphology + high priority  
2. high morphology + low priority  
3. low morphology + high priority  
4. low morphology + low priority  
5. incomplete context

Ensure outputs remain medically plausible.

---

# 11. Key Medical Sources

NICE NG12 – Suspected Cancer: Recognition and Referral  
https://www.nice.org.uk/guidance/ng12

American College of Radiology – Appropriateness Criteria: Palpable Breast Masses  
https://acsearch.acr.org/docs/69495/Narrative/

American Cancer Society – Breast Cancer Signs and Symptoms  
https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/breast-cancer-signs-and-symptoms.html

American Cancer Society – Breast Biopsy Guidance  
https://www.cancer.org/cancer/breast-cancer/screening-tests-and-early-detection/breast-biopsy.html

UCI Machine Learning Repository – Breast Cancer Wisconsin Diagnostic Dataset  
https://archive.ics.uci.edu/ml/datasets/Breast+Cancer+Wisconsin+(Diagnostic)

Street WN, Wolberg WH, Mangasarian OL.  
*Nuclear feature extraction for breast tumor diagnosis*.  
IS&T/SPIE 1993.

---

# 12. Summary

This updated roadmap clarifies:

• interactive diagnostic recommendation interface  
• reduced UI feature set (6 key morphology inputs)  
• explicit Layer 3 input contract  
• handling of P0 cases  
• phased implementation strategy  
• guideline‑informed recommendation logic

The architecture maintains the clear separation:

Layer 1 — symptom triage  
Layer 2 — malignancy probability inference  
Layer 3 — diagnostic pathway recommendation
