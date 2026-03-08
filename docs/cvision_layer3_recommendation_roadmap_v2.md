
# CVision — Layer 3 Diagnostic Recommendation Roadmap (Updated)
### Interactive Diagnostic Recommendation Layer
Version 1.1

This document extends the previous Layer 3 roadmap by explicitly defining an **interactive diagnostic recommendation interface** that allows manual entry of diagnostic features and patient context to demonstrate the decision-support pipeline.

The design continues to follow established medical guidance and maintains the safety principle that **CVision does not diagnose cancer and does not recommend treatment**. It provides **decision-support recommendations for next diagnostic steps only**.

---

# 1. Updated Layer Architecture

CVision now consists of three logical layers.

Patient Remark  
→ **Layer 1: Patient Intake & Priority Triage**  
→ **Layer 2: Morphology Analysis (Benign vs Malignant probability)**  
→ **Layer 3: Diagnostic Recommendation Engine**

Layer 3 answers the question:

> Given the patient context and morphology evidence available, what diagnostic step should most appropriately occur next?

---

# 2. Layer 3 Demonstration Interface

For demonstration purposes, Layer 3 will include a **manual input page** where a user can enter:

• selected morphological feature values  
• clinical context fields  
• optional Layer 1 priority signals  

The system then:

1. Computes malignancy probability using Layer 2 logic.
2. Extracts key morphology characteristics.
3. Uses clinical context and morphology signals to recommend the next diagnostic step.

This allows the system to simulate a clinical decision-support environment.

---

# 3. Input Fields for Interactive Layer 3 UI

## 3.1 Morphological Feature Inputs

Users may enter selected numerical features from the WDBC morphology dataset.

Examples:

• radius_mean  
• texture_mean  
• perimeter_mean  
• area_mean  
• smoothness_mean  
• compactness_mean  
• concavity_mean  
• concave_points_mean  
• symmetry_mean  
• fractal_dimension_mean  

Worst-case features can also optionally be included.

These features originate from **fine needle aspirate cytology image analysis**.

Reference:

Street WN, Wolberg WH, Mangasarian OL.  
*Nuclear feature extraction for breast tumor diagnosis*.  
IS&T/SPIE 1993.

---

## 3.2 Clinical Context Inputs

The following context fields are recommended.

### Age
Age influences breast imaging pathway selection.

Reference:
American College of Radiology (ACR) Appropriateness Criteria — Palpable Breast Masses.

General guidance:

• <30 years: ultrasound commonly used first  
• ≥40 years: diagnostic mammography typically used first

Source:
ACR Appropriateness Criteria – Palpable Breast Masses

---

### Pregnancy / Lactation Status

Breast imaging selection differs for pregnant or lactating patients.

Ultrasound is typically the preferred initial modality.

Source:
ACR Appropriateness Criteria – Breast Imaging of Pregnant and Lactating Women

---

### Prior Imaging Status

Indicates whether imaging has already been performed.

Examples:

• none
• ultrasound completed
• mammography completed

This helps determine whether further imaging or biopsy is appropriate.

---

### Prior Biopsy / FNA Status

Indicates whether cytology or biopsy has already been performed.

Possible values:

• none
• FNA performed
• core biopsy performed

This determines whether recommendations should focus on imaging correlation or further tissue confirmation.

---

### Optional Layer 1 Priority

If available, Layer 1 priority buckets may be passed into Layer 3.

Buckets:

P1 — highest review priority  
P2 — expedited review  
P3 — routine review

---

# 4. Layer 2 Morphology Inference

Using the entered feature values, Layer 2 computes:

• probability of malignancy  
• key morphological drivers  
• uncertainty estimate

This mirrors the behavior of the logistic regression morphology model used earlier in the project.

The WDBC dataset contains 569 observations with 30 morphology features extracted from digitized images of fine needle aspirate samples.

Reference:

UCI Machine Learning Repository — Breast Cancer Wisconsin (Diagnostic) Dataset.

---

# 5. Diagnostic Recommendation Categories

Layer 3 maps combined signals to a limited recommendation set.

### R1 — Specialist Breast Clinic Review

Recommended when:

• symptom priority is high  
• morphology evidence is concerning  
• context is incomplete

Rationale: cases with higher concern should be reviewed by a specialist diagnostic team.

Source:

NICE NG12 Suspected Cancer Referral Guidance

---

### R2 — Targeted Breast Ultrasound

Recommended when:

• palpable abnormality requires structural clarification  
• cyst vs solid mass differentiation is required  
• patient age or pregnancy status favors ultrasound

Source:

ACR Appropriateness Criteria – Palpable Breast Masses

---

### R3 — Diagnostic Mammography / Tomosynthesis

Recommended when:

• patient age suggests mammographic imaging is appropriate  
• structural evaluation of breast tissue is needed

Source:

ACR Appropriateness Criteria – Breast Imaging

---

### R4 — Image-Guided Core Needle Biopsy

Recommended when:

• morphology signals strongly suggest malignancy  
• imaging findings would likely be suspicious  
• tissue confirmation is needed

Source:

American Cancer Society — Breast Biopsy Guidance

---

### R5 — Imaging–Pathology Correlation

Recommended when:

• morphology evidence already exists (FNA features available)  
• imaging confirmation is required  
• discordant evidence exists between symptom signals and morphology analysis

---

### R6 — Short Interval Follow-Up

Recommended when:

• malignancy probability is low  
• no strong structural signals exist  
• routine reassessment is reasonable

---

# 6. Example Rule Logic

Example simplified deterministic rules:

If:

priority = P1  
and malignancy_probability ≥ 0.80  

→ recommend core needle biopsy or specialist review

If:

priority in {P1, P2}  
and 0.50 ≤ malignancy_probability < 0.80  

→ recommend ultrasound or mammography

If:

priority = P3  
and malignancy_probability < 0.50  

→ recommend routine review or short interval follow-up

If:

priority low but morphology highly suspicious

→ recommend specialist review

---

# 7. Explanation Template

Layer 3 should always return structured reasoning.

Example:

Recommended Next Step: Targeted Breast Ultrasound

Reasoning:
• The entered morphology features produce an intermediate malignancy probability.
• Ultrasound imaging can help determine whether the lesion is fluid-filled or solid.
• Further imaging helps guide whether biopsy may be necessary.

Disclaimer:
This recommendation is decision-support only and must be interpreted by a qualified clinician.

---

# 8. Safety Constraints

Layer 3 must never:

• diagnose cancer
• recommend treatment
• recommend surgery or chemotherapy
• override clinical judgement

Recommendations must always include a **clinical confirmation disclaimer**.

---

# 9. Evaluation Strategy

Test Layer 3 using scenario groups:

1. high morphology + high priority
2. high morphology + low priority
3. low morphology + high priority
4. low morphology + low priority
5. incomplete context scenarios

Verify recommendations remain medically plausible.

---

# 10. Key Medical Sources

NICE NG12 – Suspected Cancer: Recognition and Referral  
https://www.nice.org.uk/guidance/ng12

American College of Radiology – Appropriateness Criteria: Palpable Breast Masses  
https://acsearch.acr.org/docs/69495/Narrative/

American Cancer Society – Breast Cancer Signs and Symptoms  
https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/breast-cancer-signs-and-symptoms.html

American Cancer Society – Breast Biopsy  
https://www.cancer.org/cancer/breast-cancer/screening-tests-and-early-detection/breast-biopsy.html

UCI Machine Learning Repository – Breast Cancer Wisconsin Diagnostic Dataset  
https://archive.ics.uci.edu/ml/datasets/Breast+Cancer+Wisconsin+(Diagnostic)

---

# 11. Summary

The updated Layer 3 roadmap introduces:

• an interactive diagnostic recommendation interface  
• manual morphology feature entry  
• patient clinical context fields  
• morphology-based malignancy inference  
• guideline-informed recommendation of next diagnostic steps

The design maintains clear boundaries between:

Layer 1 — triage priority  
Layer 2 — morphology-based malignancy inference  
Layer 3 — diagnostic pathway recommendation
