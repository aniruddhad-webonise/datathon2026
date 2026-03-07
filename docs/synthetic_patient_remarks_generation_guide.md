# Synthetic Patient Remarks Generation Guide
## Breast Tumor Morphology Explorer

## Purpose
This document defines a **safe, structured, and reproducible** process for generating a synthetic `patient_remarks` column for the WDBC-based prototype.

The synthetic remarks are used to support a **two-stage workflow**:

1. **Patient remark / intake layer**  
   A chatbot or intake interface reads the patient's free-text description and, using clinical guidance, decides whether the person should receive further evaluation.

2. **Downstream morphology layer**  
   If further evaluation is warranted, the system uses numeric feature values (produced by some separate diagnostic process not modeled here) to generate a more statistically grounded benign/malignant inference.

This guide is intentionally designed so that **patient remarks do not directly generate WDBC feature values**. Instead, the synthetic remarks are created to be **broadly compatible** with latent morphology patterns in the dataset.

---

## Why this approach
The roadmap and implementation guide define the project as a **story-first, explainable decision-support prototype** with:
- demarcation between benign and malignant morphology
- SHAP-based explanation
- an “alive” interactive layer
- careful medical framing and disclaimers

This synthetic-remarks layer extends that idea by adding an earlier **triage/intake stage** before the existing morphology model.

---

## Important guardrails

### 1. Synthetic remarks are not real patient data
The generated remarks are fictional. They are only used to prototype an intake/chatbot layer.

### 2. Remarks must not be treated as ground-truth clinical labels
Do not claim that the text is clinically validated, diagnostic, or suitable for training a real symptom-to-cancer classifier.

### 3. Remarks must not determine exact morphology values
The WDBC numeric features come from downstream diagnostic analysis. The text layer should only be **compatible with** the feature profile, not used to invent precise values.

### 4. The chatbot and morphology model solve different problems
- **Chatbot / triage layer:** should the patient be further examined?
- **Morphology model:** given downstream numeric features, what is the benign/malignant risk?

These are related, but not the same task.

### 5. Keep the medical framing conservative
The final product should continue to say that it is an **educational decision-support prototype** and not a clinical diagnostic tool.

---

## Clinical symptom grounding to preserve realism
The synthetic remarks should reflect recognized breast-change presentations without being overly deterministic.

Common concerning breast symptoms described in patient-facing guidance include:
- a new lump or swelling in the breast, chest, or armpit
- skin dimpling or puckering
- nipple inversion or retraction
- nipple discharge, especially if not breastfeeding
- change in breast size or shape
- redness, thickening, or rash-like skin changes
- swollen lymph nodes under the arm or near the collar bone
- pain or tenderness can occur, but pain alone is not a strong malignancy cue

This means the synthetic text should:
- include overlap between benign-like and malignant-like cases
- avoid simplistic shortcuts like “pain = malignant” or “no pain = malignant”
- use natural uncertainty and realistic symptom language

---

## High-level design
Use this pipeline:

```text
WDBC row
→ derive latent morphology buckets
→ choose symptom template family
→ fill language slots
→ add controlled noise / overlap
→ output synthetic patient remark
```

This keeps the text **loosely grounded** in the data while still sounding human.

---

## Target data schema

### Existing columns
- `id`
- `diagnosis`
- 30 numeric WDBC features

### New synthetic columns
Recommended additions:

- `patient_remark` — final synthetic free-text complaint
- `remark_family` — benign_leaning / malignant_leaning / ambiguous
- `size_bucket` — low / medium / high
- `irregularity_bucket` — low / medium / high
- `texture_bucket` — low / medium / high
- `warning_sign_count` — integer
- `triage_hint` — self_monitor / clinical_exam / urgent_eval (prototype only)

These extra columns make the generation process transparent and auditable.

---

## Latent feature buckets

### 1. Size bucket
Use a small set of size-related features, for example:
- `radius_worst`
- `area_worst`
- `perimeter_worst`

Create a normalized or percentile-based score and assign:
- **low**
- **medium**
- **high**

### 2. Irregularity bucket
Use irregularity-related features, for example:
- `concavity_worst`
- `concave_points_worst`
- optionally `fractal_dimension_worst`

Assign:
- **low**
- **medium**
- **high**

### 3. Texture / uncertainty bucket
Use a softer bucket for variation/complexity, for example:
- `texture_mean`
- `compactness_worst`
- `symmetry_worst`

Assign:
- **low**
- **medium**
- **high**

### Recommended implementation rule
Use quantiles:
- bottom third = low
- middle third = medium
- top third = high

This is easier to explain and implement than trying to hand-pick thresholds.

---

## Remark families

### 1. Malignant-leaning family
Use more often when:
- diagnosis is malignant, or
- size bucket is high, or
- irregularity bucket is high

Language tendencies:
- firm / hard
- irregular / uneven / different from surrounding tissue
- persistent / not gone away
- skin pulling / dimpling
- nipple inversion / unusual nipple change
- swelling under the arm occasionally

Example tone:
- concerning but still realistic
- not alarmist
- usually one primary symptom plus one modifier

### 2. Benign-leaning family
Use more often when:
- diagnosis is benign, or
- size bucket is low/medium and irregularity is low

Language tendencies:
- tenderness / soreness
- rounded / smooth-feeling lump-like area
- mild fullness
- uncertain wording
- fluctuating or vague discomfort

Example tone:
- lower concern
- somewhat uncertain
- still worth checking

### 3. Ambiguous family
Use intentionally for overlap.

Language tendencies:
- patient is unsure
- one suspicious trait but one reassuring trait
- subtle or mixed presentation

This family is important so the synthetic data does not become cartoonishly separable.

---

## Recommended alignment strategy
Do **not** force perfect alignment between label and text.

Recommended target:
- about **70–80%** of rows: remarks broadly consistent with the latent feature profile / diagnosis
- about **20–30%** of rows: ambiguous or partially mismatched remarks

This overlap makes the synthetic remarks more realistic and prevents label leakage.

---

## Symptom slot library

### Core symptom nouns
- lump
- thickening
- swelling
- firm area
- lump-like area
- sore spot
- unusual spot

### Texture / feel descriptors
- soft
- smooth
- rounded
- firm
- hard
- uneven
- irregular
- different from the surrounding tissue

### Duration / persistence
- recently
- for a few weeks
- has not gone away
- seems to have stayed the same
- I only noticed it lately

### Laterality / location
- right breast
- left breast
- upper outer part of my breast
- near my nipple
- near my armpit
- outer side of my breast

### Secondary warning signs
- skin pulling
- dimpling
- nipple turning inward
- unusual discharge
- swelling under my arm
- redness / skin irritation

### Low-concern modifiers
- tenderness
- soreness
- mild discomfort
- not sure if it is significant
- seems to come and go
- feels rounded

---

## Template families

### A. High size + high irregularity
Example templates:
- “I noticed a firm lump in my {side} breast that feels uneven and has not gone away for a few weeks.”
- “There is a hard area near the {location} of my {side} breast that feels irregular compared with the surrounding tissue.”
- “I found a lump in my {side} breast that feels firm and different from before, and the skin around it seems slightly pulled.”

### B. High size + low irregularity
- “I noticed a larger lump in my {side} breast that feels rounded but unusual.”
- “There is a noticeable firm swelling in my {side} breast that feels smooth but different from before.”

### C. Low size + high irregularity
- “I felt a small area in my {side} breast that seems uneven and different from the tissue around it.”
- “There is a small spot near the {location} of my {side} breast that feels unusual and a bit irregular.”

### D. Low size + low irregularity
- “I have some tenderness in my {side} breast and noticed a small rounded lump-like area.”
- “My {side} breast has felt a little sore, and I noticed a subtle smooth area that feels different.”

### E. Ambiguous
- “I found a small lump in my {side} breast that feels a bit firm, but I’m not sure if it has changed.”
- “There has been some mild soreness and a small area that feels unusual in my {side} breast.”
- “I noticed a firm area near my {location}, but it is hard to tell whether it is different from before.”

---

## Recommended generation algorithm

### Step 1 — Load the WDBC dataset
Use the existing loader and validated data pipeline.

### Step 2 — Compute latent scores
For each row:
- compute `size_score`
- compute `irregularity_score`
- compute `texture_score`

These can be z-score averages or percentile averages from selected features.

### Step 3 — Convert scores to buckets
Assign low / medium / high using quantiles.

### Step 4 — Assign a remark family
Use a probabilistic rule.

Suggested baseline:
- If `diagnosis == malignant`:
  - 60% malignant-leaning
  - 25% ambiguous
  - 15% benign-leaning
- If `diagnosis == benign`:
  - 60% benign-leaning
  - 25% ambiguous
  - 15% malignant-leaning

Then optionally nudge the family using:
- high irregularity → more likely malignant-leaning
- low irregularity + low size → more likely benign-leaning

### Step 5 — Select template subgroup
Choose the subgroup based on size and irregularity buckets:
- HH
- HL
- LH
- LL
- ambiguous

### Step 6 — Fill language slots
Randomly choose:
- side
- location
- descriptor
- duration
- optional modifier

### Step 7 — Add warning signs sparingly
Only add a secondary warning sign to a minority of rows.

Suggested rule:
- for malignant-leaning rows: 20–35% chance of one extra warning sign
- for ambiguous rows: 10–20%
- for benign-leaning rows: 5–10%

Avoid stacking many warning signs into one remark.

### Step 8 — Apply natural-language smoothing
Lightly vary sentence openings:
- “I noticed…”
- “I found…”
- “There is…”
- “I’ve had…”
- “Recently I felt…”

Keep remarks short: about 1–2 sentences maximum.

### Step 9 — Save audit columns
Store:
- chosen family
- bucket values
- optional warning sign flag

This makes debugging much easier.

### Step 10 — Manual review sample
Randomly inspect at least 25–50 generated rows to ensure:
- language sounds human
- distribution is not too obvious
- no embarrassing or medically absurd text is produced

---

## Quality rules

### Do
- keep remarks short and natural
- use one main complaint
- use overlap between benign-like and malignant-like remarks
- keep wording uncertain when appropriate
- include realistic breast-related changes
- preserve diversity in language

### Do not
- directly state or imply exact diagnosis
- generate exact numeric features from text
- make all malignant rows painless and all benign rows painful
- put too many symptoms in one remark
- use extreme dramatic language
- imply clinical certainty from synthetic text

---

## Example output pairs

### More malignant-leaning
- “I noticed a firm lump in the outer part of my right breast that feels uneven and has not gone away.”
- “There is a hard area near my left nipple that feels different from the surrounding tissue.”
- “I found a lump in my right breast that feels firm, and the skin around it looks slightly pulled.”

### More benign-leaning
- “I have had some tenderness in my left breast and noticed a small rounded lump-like area.”
- “There is a smooth-feeling lump in my right breast that seems mild but unusual.”
- “My breast has felt sore for a little while, and I noticed a small soft area.”

### Ambiguous
- “I found a small firm area in my left breast, but I’m not sure whether it has changed.”
- “There has been some soreness and a small unusual spot near the outer side of my right breast.”
- “I noticed a lump-like area that feels a little different, though it is hard to describe.”

---

## Optional structured extraction schema for chatbot use
If you want the chatbot layer to turn remarks into structured fields, use something like:

```json
{
  "lump_present": true,
  "pain_present": false,
  "firmness": "firm",
  "shape_feel": "irregular",
  "skin_change": true,
  "nipple_change": false,
  "discharge": false,
  "underarm_swelling": false,
  "duration": "few_weeks",
  "laterality": "right",
  "triage_recommendation": "further_evaluation"
}
```

This schema is useful because it separates:
- **text generation**
- **chatbot extraction**
- **triage reasoning**
- **downstream morphology model**

---

## Suggested triage framing for the chatbot
The chatbot should **not diagnose cancer** from the remark.

It should only output something like:
- **self_monitor / low concern**
- **clinical_exam recommended**
- **urgent evaluation recommended**

The morphology model can then be used later **if downstream feature values become available**.

---

## Prototype disclaimer text
Use language like:

> Synthetic patient remarks were generated to simulate intake-style symptom descriptions broadly compatible with morphology risk patterns in the WDBC dataset. These remarks are fictional, not clinically validated, and are used only for prototyping the intake/triage layer of this educational decision-support system.

---

## Step-by-step implementation checklist

### Phase 1 — Design
- [ ] Define latent buckets: size, irregularity, texture
- [ ] Define remark families: malignant-leaning, benign-leaning, ambiguous
- [ ] Build slot libraries and templates
- [ ] Define alignment probabilities and overlap rate

### Phase 2 — Generate
- [ ] Compute feature scores for each row
- [ ] Convert scores to buckets
- [ ] Assign family probabilistically
- [ ] Select template and fill slots
- [ ] Add optional warning sign
- [ ] Save `patient_remark` and audit columns

### Phase 3 — Validate
- [ ] Review a random sample manually
- [ ] Check that text does not directly leak label too strongly
- [ ] Check that syntax sounds natural
- [ ] Check that warning signs are not overused
- [ ] Confirm overlap exists between benign-like and malignant-like remarks

### Phase 4 — Integrate
- [ ] Add `patient_remark` to the working dataset
- [ ] Build chatbot intake flow on top of remark text
- [ ] Extract structured symptom fields
- [ ] Use guideline-based triage logic
- [ ] Pass only escalated cases to the downstream morphology stage

---

## Minimal pseudocode

```python
for row in dataset:
    size_bucket = bucketize(size_score(row))
    irregularity_bucket = bucketize(irregularity_score(row))
    texture_bucket = bucketize(texture_score(row))

    family = choose_family(
        diagnosis=row["diagnosis"],
        size_bucket=size_bucket,
        irregularity_bucket=irregularity_bucket
    )

    template_group = choose_template_group(
        family=family,
        size_bucket=size_bucket,
        irregularity_bucket=irregularity_bucket
    )

    remark = render_template(template_group, slot_library)

    if should_add_warning_sign(family):
        remark = add_warning_modifier(remark)

    save remark and audit fields
```

---

## Recommended first implementation version
For version 1, keep it simple:
- 3 latent buckets
- 3 remark families
- 12–20 templates total
- 1 optional warning sign
- 1 sentence per remark

Once that works, expand variation carefully.

---

## Final recommendation
The best way to generate synthetic patient remarks is **not** to ask an LLM to hallucinate free-form notes from the diagnosis label alone.

The better method is:

```text
feature profile
→ latent morphology buckets
→ controlled template family
→ synthetic patient remark
```

That gives you:
- better consistency
- easier debugging
- reduced label leakage
- more credible medical framing
- easier integration into the chatbot + triage + morphology pipeline
