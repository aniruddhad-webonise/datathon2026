
# Breast Tumor Morphology Explorer — Hackathon Roadmap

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
- Logistic regression coefficients
- SHAP values (optional)

---

# Success Criteria

The project is successful if the demo can:

1. Load and validate the dataset
2. Train a reliable baseline model
3. Identify key features linked to malignancy
4. Predict a case with explanation
5. Allow interactive exploration of tumor features

---

# Scope Control

## Must Have
- Dataset ingestion
- One interpretable model
- One explanation mechanism
- Interactive app with 3–4 pages
- Clear storytelling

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

# 2‑Day Execution Plan

---

# Day 1 — Build the Core Engine

## Step 1 — Define the Project Story

**Goal:** Clarify the project message.

Example pitch:

> Breast Tumor Morphology Explorer is an explainable AI prototype that helps users understand how cell nucleus features relate to breast tumor malignancy and interactively explore diagnostic risk.

**Verification**
- Can explain the project in 20 seconds

**Deliverable**
README introduction

---

## Step 2 — Load and Validate the Dataset

Tasks:

- Load `wdbc.data`
- Assign column names
- Confirm dataset shape
- Check missing values
- Convert labels

Mapping:

```
M → 1
B → 0
```

Expected checks:

- Shape ≈ (569, 32) before removing ID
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
- Histograms / boxplots
- Correlation heatmap

Focus features:

- radius_mean
- perimeter_mean
- area_mean
- concavity_mean
- concave points_mean
- radius_worst
- concavity_worst
- concave points_worst

Goal: identify morphology patterns separating benign vs malignant tumors.

Deliverables:

- saved visualizations
- quick findings notes

---

## Step 4 — Train Baseline Model

Model pipeline:

1. Train/test split
2. Feature scaling
3. Logistic Regression

Metrics to track:

- Accuracy
- Precision
- Recall
- F1 score
- ROC-AUC
- Confusion matrix

Deliverables:

```
src/train_model.py
models/logreg.pkl
```

Checkpoint question:

Is the model accurate enough for demo purposes?

---

## Step 5 — Add Explanation Layer

Approaches:

**Option A (fast):**
Logistic regression coefficients

**Option B:**
SHAP values

Outputs:

- Global feature importance
- Local explanation for one sample

Deliverable:

```
src/explain.py
```

Verification:

Can explain why the model predicts malignancy for a given sample.

---

## Step 6 — Define App Layout

App pages:

### Home
- project summary
- dataset overview

### Explore
- class distribution
- feature importance
- tumor morphology charts

### Predict
- select sample or input values
- model prediction
- explanation

### Simulator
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

App runs locally with navigation.

---

## Step 8 — Build Explore Page

Features:

- Dataset overview
- Class balance chart
- Feature distributions
- Top predictive features

Goal: tell the morphology story visually.

---

## Step 9 — Build Prediction Page

User can:

- select dataset sample
- manually input values

App shows:

- predicted diagnosis
- probability
- explanation of top drivers

Demo examples:

- clear benign case
- clear malignant case
- borderline case

---

## Step 10 — Build What‑If Simulator

Interactive sliders for:

- radius_worst
- perimeter_worst
- area_worst
- concavity_worst
- concave_points_worst

Output updates:

- malignancy probability
- explanation text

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
2. Explore tumor morphology
3. Predict a sample case
4. Explain prediction
5. Adjust features in simulator
6. Observe risk change

Target demo time:

**2–3 minutes**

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

# Incremental Checklist

## Phase 1 — Data
- [ ] Dataset loads
- [ ] Columns named correctly
- [ ] Missing value check passes
- [ ] Labels encoded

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
- [ ] README polished
- [ ] Limitations added
- [ ] Project pitch finalized

---

# Recommended Feature Subset (for UI)

Start with only 5–6 features:

- worst radius
- worst perimeter
- worst area
- worst concavity
- worst concave points
- mean texture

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

## Risk: Overclaiming Medical Value
Frame as **educational decision-support prototype**.

---

# Hackathon Pitch

> We built an interactive breast tumor morphology explorer that uses explainable machine learning to show how cell nucleus features relate to malignancy. Instead of only giving a prediction, the system helps users explore tumor data, understand feature drivers, and simulate how morphological changes influence cancer risk.

---

# Recommended First Steps

Before building the UI:

1. Load and verify dataset
2. Identify top 5 discriminative features
3. Train baseline model

Once those are stable, the interactive app can be built quickly.
