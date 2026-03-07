
# Breast Tumor Morphology Explorer — Hackathon Roadmap (Updated)

## Project Goal
Build an **interactive, explainable breast tumor decision-support prototype** using the Wisconsin Diagnostic Breast Cancer (WDBC) dataset.

The dataset contains:
- **569 samples**
- **30 real-valued features**
- **2 classes**: malignant (212) and benign (357)

These features are derived from **fine needle aspirate (FNA) images of breast mass cell nuclei**, describing characteristics such as size, boundary irregularity, and texture.

The goal is to create a tool that allows users to:

- Explore tumor morphology patterns
- Understand which features influence malignancy
- Predict tumor diagnosis
- See explanations behind predictions
- Interactively simulate feature changes and observe risk updates

---

# Product Vision

**Breast Tumor Morphology Explorer**

An interactive tool where users can:

1. Explore tumor feature distributions
2. Understand morphology patterns linked to malignancy
3. Predict tumor classification
4. See explainable AI insights
5. Modify tumor features and observe changes in malignancy risk

---

# Story-First Principles

**The story from the data is the primary deliverable.** Technical outputs (models, SHAP values, charts) exist to support a narrative that could inform prevention or risk mitigation for breast cancer.

## 1. Demarcation — Show the separation

Demonstrate a **consistent trend** where benign and malignant cases can be confidently distinguished by feature values. Use visualizations (box plots, distributions by diagnosis) to show where the data separates and where it overlaps. The goal: viewers should see that morphology patterns *do* differ between classes, not just that the model is accurate.

## 2. SHAP for storytelling — Not just numbers

Use **SHAP values** for explainability, but **do not stop at the technical output**. Translate SHAP into narrative:

- *"Irregular nucleus shape (concavity) is one of the strongest signals of malignancy."*
- *"For this case, larger size and higher concavity pushed the prediction toward malignant."*

Every SHAP chart or value should be accompanied by a plain-language interpretation that tells the story.

## 3. Actionable story — Prevention and risk mitigation

Frame findings so they could inform **preventive efforts or risk mitigation**:

- Which morphological features are most predictive → what could be monitored in screening?
- How do feature combinations relate to risk → what patterns should clinicians look for?
- The simulator answers: *"How do changes in morphology affect risk?"* — educational for understanding risk factors.

End the demo with: *"Here’s what the data tells us about breast cancer morphology and risk, and how that could inform screening or early detection."*

---

# Recommended Tech Stack

**Data & ML**
- Python
- pandas
- scikit-learn

**Visualization**
- Plotly / matplotlib

**Interactive App**
- Streamlit

**Explainability**
- **SHAP values** (primary — used to tell the story)
- Logistic regression coefficients (supporting)

---

# Success Criteria

The project is successful if the demo can:

1. Load and validate the dataset
2. Train a reliable baseline model
3. **Show clear demarcation** — feature value differences between benign and malignant cases are visible and interpretable
4. Identify key features linked to malignancy
5. Predict a case with **SHAP-based explanation** that tells a story (not just technical output)
6. Allow interactive exploration of tumor features
7. **Deliver an actionable story** — findings framed for prevention or risk mitigation

---

# Scope Control

## Must Have
- Dataset ingestion
- One interpretable model
- **SHAP-based explanation** that tells a story (not just raw SHAP output)
- Interactive app with 3–4 pages
- **Story from the data** — clear demarcation, narrative, and actionable insights for prevention/risk mitigation

## Nice To Have
- Second model comparison
- Clustering / PCA visualization
- Downloadable case report
- Tumor sample gallery

## Avoid
- Deep learning
- Too many models
- Excessive statistics
- Overclaiming medical conclusions

---

# Dataset Structure Clarification

Raw dataset shape:

```
(569, 32)
ID + diagnosis + 30 features
```

Modeling dataset shape (after dropping ID):

```
(569, 31)
diagnosis + 30 features
```

Diagnosis mapping:

```
M → 1
B → 0
```

Benign tumors: 357  
Malignant tumors: 212

Use **stratified splits** when creating training/test data.

---

# 2-Day Execution Plan

---

# Day 1 — Build the Core Engine

## Step 1 — Define the Project Story

Example pitch:

> Breast Tumor Morphology Explorer is an explainable AI prototype that helps users understand how cell nucleus features relate to breast tumor malignancy and interactively explore diagnostic risk.

Verification:

- Team can explain the project in <20 seconds

Deliverable:

- README introduction
- Hackathon pitch summary

---

## Step 2 — Load and Validate the Dataset

Tasks:

- Load `wdbc.data`
- Assign column names
- Confirm dataset shape
- Check missing values
- Convert labels

Add validation checks:

- Detect duplicate rows
- Detect anomalous rows (example: ID **855133** known duplication issue)
- Log findings but **do not modify dataset unless critical**

Expected checks:

- Shape ≈ `(569, 32)` before removing ID
- No missing values
- Class distribution printed

Deliverable:

```
src/data_loader.py
```

---

## Step 3 — Initial Exploratory Analysis

Tasks:

- Class distribution
- Feature summary statistics
- Histograms / boxplots by diagnosis (benign vs malignant)
- Correlation heatmap

Focus features:

- radius_mean
- perimeter_mean
- area_mean
- concavity_mean
- concave_points_mean
- radius_worst
- concavity_worst
- concave_points_worst

Goal:

**Identify and visualize demarcation** — morphology patterns that clearly separate benign vs malignant tumors. Show where benign and malignant distributions differ; note where they overlap.

Deliverables:

- Saved visualizations (especially **demarcation charts** — side-by-side or overlaid distributions by diagnosis)
- `findings_day1.md` notes with a short "Morphology story" summary

**Story checkpoint:** Can you state in 1–2 sentences: *"What feature values differ between benign and malignant cases?"*

---

## Step 4 — Train Baseline Model

Pipeline:

```
StandardScaler → LogisticRegression
```

Why scaling:

Logistic regression performs better and produces more stable coefficients when features are standardized.

Model pipeline steps:

1. Train/test split (stratified)
2. Feature scaling
3. Logistic regression

Metrics to track:

- Accuracy
- Precision
- Recall
- F1 score
- ROC-AUC
- Confusion matrix

Optional improvement:

```
5-fold cross validation
```

Deliverables:

```
src/train_model.py
models/logreg.pkl
```

---

## Step 5 — Add Explanation Layer (SHAP + Storytelling)

**Primary:** SHAP values for explainability.

**Critical:** Do not stop at technical output. Translate SHAP into narrative:

- *Global:* "Which features drive malignancy across the dataset?" → *"Irregular nucleus shape (concavity) and larger size are the strongest signals."*
- *Local:* "Why did this case get predicted malignant?" → *"For this sample, high concavity and worst concave points pushed the prediction toward malignancy."*

Outputs:

- Global feature importance (SHAP summary)
- Local explanation for one sample (SHAP + plain-language interpretation)
- **Story text** — 1–2 sentences per top feature explaining what it means

Deliverable:

```
src/explain.py
```

Verification:

You can explain **why** the model predicts malignancy for a given case **in plain language**, not just SHAP values.

---

## Step 6 — Define App Layout

### Page 0 — Home (in `app.py`)
- project summary
- dataset overview
- problem motivation

### Page 1 — Explore
- class distribution
- feature importance
- tumor morphology charts

### Page 2 — Predict
- select sample or input values
- model prediction
- explanation

### Page 3 — Simulator
- adjust feature sliders
- watch malignancy probability update

Deliverable:

```
docs/app_wireframe.md
```

---

# Day 2 — Build the Interactive Product

---

## Step 7 — Streamlit App Skeleton

Files:

```
app.py
pages/1_Explore.py
pages/2_Predict.py
pages/3_Simulate.py
```

Verification:

App launches locally and navigation works.

---

## Step 8 — Build Explore Page

Features:

- Dataset overview
- Class balance chart
- **Demarcation charts** — feature distributions by diagnosis (benign vs malignant) showing clear separation
- Top predictive features (SHAP global importance)

Goal:

**Tell the morphology story visually** — viewers should see where benign and malignant cases differ in feature values.

---

## Step 9 — Build Prediction Page

User options:

- Select dataset sample
- Manually input values

Outputs:

- Predicted diagnosis
- Malignancy probability
- **SHAP-based explanation with story** — top features + plain-language interpretation (e.g. *"High concavity pushed this toward malignancy"*)

Demo examples:

- Clear benign case
- Clear malignant case
- Borderline case

**Story checkpoint:** For each demo case, explain the prediction in 1–2 sentences that a non-technical viewer could understand.

---

## Step 10 — Build What‑If Simulator

Interactive sliders for key features:

- radius_worst
- perimeter_worst
- area_worst
- concavity_worst
- concave_points_worst

Slider bounds:

```
min = feature min from training data
max = feature max from training data
```

Alternative safer option:

```
5th percentile → 95th percentile
```

Output updates:

- Malignancy probability
- Explanation text

This is the **"alive" component of the project**.

---

## Step 11 — Medical Framing & Disclaimer

Add explanations:

- what the dataset represents
- how the model works
- project limitations

Important disclaimer:

> This is an educational decision-support prototype and not a clinical diagnostic tool.

---

## Step 12 — Demo Preparation

Demo flow:

1. Show project introduction
2. **Explore tumor morphology** — point out demarcation (where benign vs malignant differ)
3. Predict a sample case
4. **Explain prediction with SHAP story** — not just numbers, but *"Here’s what drove this prediction"*
5. Adjust features in simulator
6. Observe risk change
7. **Close with actionable story** — *"What the data tells us about breast cancer morphology and how it could inform screening or risk mitigation"*

Target demo time:

**2–3 minutes**

**Story rehearsal:** Practice the narrative. The demo should feel like a story, not a technical walkthrough.

---

## Step 13 — Buffer / Polish Time

Reserve time for:

- Debugging issues
- UI polishing
- Chart readability improvements
- Final demo rehearsal
- Cleaning README

Hackathons often require time for unexpected issues.

---

# Recommended Project Structure

```
project/
├── app.py
├── data/
│   ├── wdbc.data
│   └── wdbc.names
├── models/
│   └── logreg.pkl
├── notebooks/
│   └── 01_data_check.ipynb
├── pages/
│   ├── 1_Explore.py
│   ├── 2_Predict.py
│   └── 3_Simulate.py
├── src/
│   ├── data_loader.py
│   ├── train_model.py
│   ├── explain.py
│   └── utils.py
├── assets/
│   └── plots/
├── README.md
└── requirements.txt
```

---

# requirements.txt (recommended)

Pinning versions improves reproducibility.

Example:

```
streamlit>=1.28.0
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.18.0
shap>=0.44.0
```

---

# Incremental Checklist

## Phase 1 — Data
- [ ] Dataset loads
- [ ] Columns named correctly
- [ ] Missing value check passes
- [ ] Labels encoded
- [ ] Anomaly detection logged

## Phase 2 — Model
- [ ] Top features identified
- [ ] Baseline model trained
- [ ] Confusion matrix generated
- [ ] Feature importance extracted

## Phase 3 — App
- [ ] Streamlit app launches
- [ ] Explore page works
- [ ] Prediction page works
- [ ] Simulator works

## Phase 4 — Demo
- [ ] Demo flow rehearsed
- [ ] **Story rehearsed** — demarcation, SHAP narrative, actionable close
- [ ] README polished
- [ ] Limitations added
- [ ] Project pitch finalized

---

# Recommended Feature Subset (for UI)

Start with only 5–6 features:

- worst_radius
- worst_perimeter
- worst_area
- worst_concavity
- worst_concave_points
- mean_texture

Reason:

- easier UI
- faster debugging
- clearer story

---

# Risk Management

## Risk: Scope Creep
Solution: limit to one model and one simulator.

## Risk: Weak Story
Focus message:

> Cell morphology contains interpretable signals of malignancy.

Ensure: demarcation is visible, SHAP is translated to narrative, and the close is actionable for prevention/risk mitigation.

## Risk: Overclaiming Medical Value
Frame as **educational decision-support prototype**.

---

# Hackathon Pitch

> We built an interactive breast tumor morphology explorer that uses explainable machine learning to tell a story from the data: how cell nucleus features relate to malignancy, and what that could mean for screening and risk mitigation. The system shows clear demarcation between benign and malignant cases, uses SHAP to explain predictions in plain language, and lets users simulate how morphological changes influence cancer risk — so the story is not just technical, but actionable.

---

# Recommended First Steps

Before building the UI:

1. Load and verify dataset
2. Identify top 5 discriminative features
3. Train baseline model

Once those are stable, the interactive app can be built quickly.
