
# CVision Hackathon Presentation Construction Guide

This guide helps you construct a **6‑minute hackathon presentation** for the CVision system based on the
product story, roadmap documents, and datathon presentation guidelines.

The goal is to translate the **technical system you built** into a **clear, compelling story** that judges
from both clinical and technical backgrounds can understand.

---

# 1. Presentation Strategy

Your presentation should answer **three questions** clearly:

1. What problem are we solving?
2. What did we build?
3. Why does it matter for clinical decision-making?

Your system already answers these well:

**CVision**
- Structures the diagnostic workflow
- Combines patient language, morphology data, and clinical context
- Recommends the next diagnostic step

The presentation should **tell the story of the diagnostic decision tree**.

---

# 2. Timing Plan (6 Minutes)

| Section | Time |
|------|------|
Opening Problem | 45 sec |
Dataset | 45 sec |
Methods (Architecture) | 1 min |
Results + Demo Video | 2 min |
Discussion | 1 min |
Conclusion | 30 sec |

Total ≈ **6 minutes**

---

# 3. Slide Outline

You should create **7 slides maximum**.

1. Title
2. Problem
3. Dataset
4. Methods
5. Results (Demo)
6. Discussion
7. Conclusion

Keep slides **minimal text + visual diagrams**.

---

# 4. Slide‑by‑Slide Guide

## Slide 1 — Title

Title:
**CVision: AI‑Assisted Diagnostic Decision Support**

Subtitle:
Structuring the cancer diagnostic pathway using patient language and morphology analysis.

Include:

- Team name
- Team members
- Emails

Tip: Keep it visually clean.

---

## Slide 2 — Problem

Explain the diagnostic challenge.

Core message:

Cancer diagnosis is not a single test — it is a **decision tree**.

Problems:

Patient descriptions vary:
- “firm lump”
- “something unusual”
- “mild soreness”

Diagnostic pathways require combining:
- symptoms
- morphology evidence
- age
- pregnancy
- prior imaging
- biopsy status

Impact:

Delays in choosing the **correct diagnostic step**.

Key takeaway:

> Time is lost both at intake and at each branch of the diagnostic pathway.

---

## Slide 3 — Dataset

Dataset used:

**Wisconsin Diagnostic Breast Cancer (WDBC)**

Key facts:

- 569 samples
- 30 nuclear morphology features
- Derived from fine‑needle aspirate images

Examples of features:

- radius
- concavity
- concave points
- symmetry
- texture

Preprocessing:

- feature scaling
- train/test split
- median imputation for missing UI inputs

Purpose:

Use morphology features to estimate **malignancy probability**.

---

## Slide 4 — Methods (CVision Architecture)

Show the pipeline diagram:

Patient remark
→ Layer 1: Intake & Priority
→ Layer 2: Morphology Analysis
→ Layer 3: Diagnostic Recommendation

Explain each layer briefly.

### Layer 1 — Patient Intake

- Accepts free‑text complaints
- Extracts structured symptom signals
- Assigns priority bucket (P1/P2/P3)

### Layer 2 — Morphology Analysis

- Logistic regression model
- Predicts malignancy probability
- SHAP explanations show feature influence

### Layer 3 — Diagnostic Recommendation

Combines:

- symptom priority
- malignancy probability
- patient context

Outputs recommended next diagnostic step.

Important:

CVision **does not diagnose cancer**.

It is **decision support only**.

---

## Slide 5 — Results (Demo)

Embed a **20–30 second video** showing the system.

Suggested sequence:

1. Patient remark → priority result
2. Morphology prediction → malignancy probability
3. SHAP explanation
4. Diagnostic recommendation

Key message:

CVision converts **unstructured patient input + diagnostic data**
into **structured clinical decision support**.

---

## Slide 6 — Discussion

Explain the value.

### Explainability

SHAP shows why predictions occur.

### Context Awareness

Recommendations adapt to:

- age
- pregnancy
- prior imaging
- prior biopsy

### Structured Decision Pipeline

CVision turns a complex workflow into a **transparent system**.

### Limitations

- prototype system
- synthetic patient remarks
- limited dataset size

---

## Slide 7 — Conclusion

Three takeaways.

1. Cancer diagnosis follows a branching **decision tree**.

2. CVision structures the process into:

   intake → morphology inference → diagnostic recommendation

3. AI can assist clinicians in navigating diagnostic pathways faster.

Future work:

- clinical validation
- integration with imaging datasets
- hospital workflow integration

---

# 5. Demo Video Tips

Your video should be **short and smooth**.

Length:
20–30 seconds.

Record:

Layer 1 → Layer 2 → Layer 3 flow.

Do not show every detail — only the key transitions.

Use zoom or highlighting if possible.

---

# 6. Judge Scoring Alignment

Your presentation should clearly demonstrate:

Problem relevance  
Clinical value  

Data understanding  

Appropriate modeling  

Clear visual explanation  

Practical limitations  

Strong communication.

---

# 7. Presentation Delivery Tips

Speak **clearly and calmly**.

Avoid heavy technical language.

Explain concepts simply:

Example:

Instead of:
“Logistic regression classification model with SHAP explanation.”

Say:

“Our model estimates the probability that a tumor is malignant,
and explains which features drove that decision.”

---

# 8. Final Checklist

Before presenting:

- Slides ≤ 7
- Demo video embedded
- Fonts readable
- Visual diagrams clear
- Presentation under 6 minutes

---

# 9. Suggested Opening Script

Opening line:

"Cancer diagnosis is not a single test — it's a decision tree.
Each diagnostic step reveals information that determines the next branch.
But navigating this process takes time and careful interpretation of many signals."

Then introduce CVision.

---

---

# 10. Regenerating the Presentation

A Python script generates the slides:

```bash
uv run python scripts/generate_presentation.py
```

Output: `presentations/cvision_hackathon.pptx`

**Customize:** Edit the generated `.pptx` in PowerPoint/Keynote/Google Slides to add your team name, member names, and emails on Slide 1. Replace the "Embed a 20–30 second video" placeholder on Slide 5 with your actual demo video.

---

End of guide.
