# Breast Tumor Morphology Explorer — Step-by-Step Implementation Guide

**Purpose:** A granular, reversible implementation checklist. Use alongside [breast_tumor_morphology_explorer_roadmap_updated.md](breast_tumor_morphology_explorer_roadmap_updated.md) for goals and scope.

**Principles:**
- Each step is **small** and **atomic**
- Each step has a **verification** command
- Each step is **reversible** (or notes when it isn’t)

**Story-first:** The primary deliverable is a **story from the data** — clear demarcation between benign and malignant, SHAP-based narrative (not just numbers), and actionable insights for prevention/risk mitigation. See the roadmap’s "Story-First Principles" section.

---

## Before You Start

**Prerequisites:**
- Python 3.9+
- Project root: `datathon/breast+cancer+wisconsin+diagnostic/`

**Reversibility baseline:** If you use git, commit after each phase. To revert a phase: `git checkout -- <files>` or `git reset --hard HEAD~1` (use with care).

---

## Phase 0 — Project Setup

### 0.1 Create project structure

Create directories and placeholder files:

```bash
mkdir -p src pages models notebooks assets/plots
touch src/__init__.py
touch src/data_loader.py src/train_model.py src/explain.py src/utils.py
touch app.py
touch pages/1_Explore.py pages/2_Predict.py pages/3_Simulate.py
touch requirements.txt
```

**Verify:** `ls -la src/ pages/ models/` — all paths exist.

**Revert:** `rm -rf src pages models notebooks assets app.py requirements.txt` (only if you haven’t added real code yet).

---

### 0.2 Create requirements.txt

Add:

```
streamlit>=1.28.0
scikit-learn>=1.3.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.18.0
shap>=0.44.0
```

**Verify:** `pip install -r requirements.txt` — no errors.

**Revert:** Delete or edit `requirements.txt`.

---

### 0.3 Create minimal README

Create `README.md` with project title and one-sentence description.

**Verify:** File exists and is readable.

**Revert:** Delete or edit `README.md`.

---

## Phase 1 — Data Loading & Validation

### 1.1 Load raw CSV

In `src/data_loader.py`, implement a function that:
- Reads `data/wdbc.data` (no header row)
- Returns a pandas DataFrame

**Column names** (use exactly; order matters):

```
id, diagnosis, radius_mean, texture_mean, perimeter_mean, area_mean, smoothness_mean,
compactness_mean, concavity_mean, concave_points_mean, symmetry_mean, fractal_dimension_mean,
radius_se, texture_se, perimeter_se, area_se, smoothness_se, compactness_se, concavity_se,
concave_points_se, symmetry_se, fractal_dimension_se, radius_worst, texture_worst,
perimeter_worst, area_worst, smoothness_worst, compactness_worst, concavity_worst,
concave_points_worst, symmetry_worst, fractal_dimension_worst
```

**Verify:**
```bash
cd datathon/breast+cancer+wisconsin+diagnostic
python -c "
from src.data_loader import load_data
df = load_data()
assert df.shape == (569, 32), f'Expected (569, 32), got {df.shape}'
print('OK: shape correct')
"
```

**Revert:** Restore previous `data_loader.py` or remove the load logic.

---

### 1.2 Check for missing values

In `data_loader.py` (or a validation function), add a check that no values are null/NaN.

**Verify:**
```bash
python -c "
from src.data_loader import load_data
df = load_data()
assert df.isnull().sum().sum() == 0, 'Found missing values'
print('OK: no missing values')
"
```

**Revert:** Remove or comment out the check.

---

### 1.3 Encode diagnosis labels

Add logic: `M` → 1, `B` → 0. Either in `load_data()` or a separate `prepare_for_model()` that returns (X, y) or a DataFrame with numeric diagnosis.

**Verify:**
```bash
python -c "
from src.data_loader import load_data
df = load_data()
# Ensure diagnosis is encoded M->1, B->0 (or already numeric)
diag = df['diagnosis']
if diag.dtype == object or diag.dtype.name == 'str':
    encoded = diag.map({'M': 1, 'B': 0})
else:
    encoded = diag
assert encoded.value_counts().get(0) == 357, 'Benign count wrong'
assert encoded.value_counts().get(1) == 212, 'Malignant count wrong'
print('OK: label encoding correct')
"
```

**Revert:** Revert the encoding logic; raw data is unchanged.

---

### 1.4 Detect anomalies (ID 855133)

Add a check that detects the known duplicate row (ID 855133) where mean features repeat in the worst fields. Log a warning; do not modify data unless you explicitly decide to.

**Verify:**
```bash
python -c "
from src.data_loader import load_data
df = load_data()
# Known anomaly: ID 855133 has mean values duplicated in worst fields
row = df[df['id'] == 855133].iloc[0]
assert row['radius_mean'] == row['radius_worst'], 'Anomaly: mean==worst for radius'
print('OK: anomaly (ID 855133) confirmed in data')
"
```

**Revert:** Remove anomaly check; data is unchanged.

---

### 1.5 Return modeling-ready DataFrame

Ensure `load_data()` or a wrapper returns a DataFrame with:
- ID dropped (or optional)
- Diagnosis encoded as 0/1
- Shape (569, 31) for modeling

**Verify:**
```bash
python -c "
from src.data_loader import load_data
df = load_data()
# Modeling-ready: 569 rows, 31 cols (diagnosis + 30 features) if ID dropped
assert df.shape[0] == 569
assert df.shape[1] in (31, 32)  # 31 if ID dropped, 32 if kept
print('OK: modeling-ready shape')
"
```

**Revert:** Adjust return value; no persistent changes.

---

## Phase 2 — Exploratory Analysis

### 2.1 Create notebook for EDA

Create `notebooks/01_data_check.ipynb`. In the first cell, load data and print shape, dtypes, and `diagnosis.value_counts()`.

**Verify:** Run all cells; no errors.

**Revert:** Delete notebook or reset cells.

---

### 2.2 Class distribution chart

Add a bar chart or pie chart of benign vs malignant counts. Save to `assets/plots/class_distribution.png` (or similar).

**Verify:** File exists and chart looks correct.

**Revert:** Delete the plot file; re-run notebook without saving.

---

### 2.3 Feature summary statistics

Add a table of mean, std, min, max for key features (e.g. `radius_mean`, `concavity_worst`). Print or display in notebook.

**Verify:** Numbers look reasonable (no NaNs, no extreme outliers except known anomaly).

**Revert:** Remove cells; no side effects.

---

### 2.4 Correlation heatmap

Plot correlation matrix for the 30 features (or a subset). Save to `assets/plots/correlation_heatmap.png`.

**Verify:** Heatmap renders; high correlations (e.g. radius–perimeter–area) are visible.

**Revert:** Delete plot; remove notebook cells.

---

### 2.5 Demarcation charts — benign vs malignant separation

Create **side-by-side or overlaid distributions** (box plots or histograms) for key features, split by diagnosis. Goal: show where benign and malignant cases clearly differ in feature values.

Features to prioritize: `radius_worst`, `concavity_worst`, `concave_points_worst`, `area_worst`.

Save to `assets/plots/demarcation_*.png`.

**Verify:** You can state in 1–2 sentences: *"What feature values differ between benign and malignant cases?"*

**Revert:** Delete plots; remove notebook cells.

---

## Phase 3 — Model Training

### 3.1 Train/test split

In `src/train_model.py`, implement stratified train/test split (e.g. 80/20, `random_state=42`).

**Verify:**
```bash
python -c "
from src.train_model import get_train_test_split
X_train, X_test, y_train, y_test = get_train_test_split()
assert len(X_train) + len(X_test) == 569
assert y_train.value_counts().min() >= 1  # both classes in train
print('OK: split done')
"
```

**Revert:** Change split logic; no saved artifacts yet.

---

### 3.2 Add StandardScaler

Fit `StandardScaler` on `X_train`, transform both train and test.

**Verify:**
```bash
python -c "
from src.train_model import get_scaled_data
X_train_s, X_test_s, scaler = get_scaled_data()
assert X_train_s.shape[1] == 30
print('OK: scaling done')
"
```

**Revert:** Remove scaling step.

---

### 3.3 Train LogisticRegression

Fit `LogisticRegression` on scaled training data. Use `max_iter=1000` to avoid convergence warnings.

**Verify:**
```bash
python -c "
from src.train_model import train_model
model, scaler = train_model()
assert model is not None
print('OK: model trained')
"
```

**Revert:** Don’t save model; retrain with different params.

---

### 3.4 Evaluate metrics

Compute accuracy, precision, recall, F1, ROC-AUC, and confusion matrix on test set.

**Verify:**
```bash
python -c "
from src.train_model import evaluate_model
metrics = evaluate_model()
assert 'accuracy' in metrics
assert 0 <= metrics['accuracy'] <= 1
print('OK: metrics computed')
"
```

**Revert:** No persistent changes.

---

### 3.5 Save model and scaler

Save `model` and `scaler` to `models/logreg.pkl` (or separate files). Use `pickle` or `joblib`.

**Verify:**
```bash
python -c "
import joblib
m = joblib.load('models/logreg.pkl')
assert m is not None
print('OK: model loads')
"
```

**Revert:** Delete `models/logreg.pkl`; retrain to regenerate.

---

## Phase 4 — Explanation Layer (SHAP + Storytelling)

### 4.1 Global SHAP feature importance

In `src/explain.py`, compute SHAP values for the training set and return global feature importance (mean absolute SHAP per feature).

**Verify:**
```bash
python -c "
from src.explain import get_shap_importance
imp = get_shap_importance()
assert len(imp) == 30
print('OK: SHAP importance extracted')
"
```

**Revert:** Remove or comment out the function.

---

### 4.2 Local SHAP explanation for one sample

Add a function that, given a sample and the model, returns SHAP values for that sample (top N features driving the prediction).

**Verify:**
```bash
python -c "
from src.explain import explain_prediction_shap
from src.data_loader import load_data
from src.train_model import train_model
model, scaler = train_model()
df = load_data()
sample = df.drop(columns=['diagnosis']).iloc[0]
exp = explain_prediction_shap(sample, model, scaler)
assert len(exp) > 0
print('OK: local SHAP explanation works')
"
```

**Revert:** Remove the function.

---

### 4.3 Story text — translate SHAP to narrative

Add a mapping or helper that converts SHAP output into plain-language sentences. Example:

- `concavity_worst` (positive) → *"Irregular nucleus shape pushed toward malignancy."*
- `radius_worst` (positive) → *"Larger nucleus size increased risk."*

Store in `src/explain.py` or a config. Use in the app so every SHAP output is accompanied by 1–2 sentence interpretation.

**Verify:** For a sample, you can output both SHAP values and a short narrative explanation.

**Revert:** Remove story mapping; keep raw SHAP.

---

## Phase 5 — Streamlit App

### 5.1 Minimal app skeleton

Create `app.py` with:
- Streamlit config
- Title and short intro (Home content)
- Navigation to pages via `st.page_link` or Streamlit’s default sidebar

**Verify:** `streamlit run app.py` — app launches, home content visible.

**Revert:** Restore previous `app.py`.

---

### 5.2 Explore page

In `pages/1_Explore.py`, add:
- Class distribution chart
- **Demarcation charts** — feature distributions by diagnosis (benign vs malignant)
- SHAP global feature importance bar chart
- One or two feature distribution plots

**Story checkpoint:** Viewers should see where benign and malignant cases differ.

**Verify:** Navigate to Explore; all charts render.

**Revert:** Simplify or remove page content.

---

### 5.3 Predict page

In `pages/2_Predict.py`, add:
- Dropdown or selector to pick a sample by index/ID
- Display prediction and probability
- **SHAP-based explanation with story** — top features + plain-language interpretation (e.g. *"High concavity pushed this toward malignancy"*)

**Story checkpoint:** A non-technical viewer could understand why the model predicted malignant/benign.

**Verify:** Select a sample; prediction and narrative explanation appear.

**Revert:** Simplify page.

---

### 5.4 Simulator page

In `pages/3_Simulate.py`, add:
- Sliders for the 5 key features (radius_worst, perimeter_worst, area_worst, concavity_worst, concave_points_worst)
- Slider bounds: min/max from training data (or 5th–95th percentile)
- Live malignancy probability as sliders change

**Verify:** Move sliders; probability updates.

**Revert:** Simplify or remove sliders.

---

### 5.5 Add medical disclaimer

Add a disclaimer to Home or a footer: *"This is an educational decision-support prototype and not a clinical diagnostic tool."*

**Verify:** Disclaimer is visible in the app.

**Revert:** Remove disclaimer text.

---

## Phase 6 — Demo Prep

### 6.1 Rehearse demo flow

Run through: Home → Explore → Predict → Simulator. Time it (target 2–3 min).

**Verify:** Flow is smooth; no errors.

---

### 6.2 Rehearse the story

Practice the narrative:

1. **Demarcation** — *"Here’s where benign and malignant cases differ in the data."*
2. **SHAP narrative** — *"For this case, these features drove the prediction…"* (plain language, not just numbers)
3. **Actionable close** — *"What the data tells us about breast cancer morphology and how it could inform screening or risk mitigation."*

**Verify:** The demo feels like a story, not a technical walkthrough.

---

### 6.3 Polish README

Update README with setup instructions, how to run, limitations, and a short "What the data tells us" summary.

**Verify:** Someone else could follow the README to run the app.

---

## Quick Reference — Verification Commands

| Phase | One-liner verification |
|-------|-------------------------|
| 1.1 | `python -c "from src.data_loader import load_data; assert load_data().shape == (569, 32)"` |
| 1.5 | `python -c "from src.data_loader import load_data; df=load_data(); assert df.shape[0]==569"` |
| 3.3 | `python -c "from src.train_model import train_model; m,_=train_model(); assert m"` |
| 3.5 | `python -c "import joblib; assert joblib.load('models/logreg.pkl')"` |
| 5.1 | `streamlit run app.py` |

---

## Rollback Cheat Sheet

| What to undo | How |
|--------------|-----|
| Data loader changes | `git checkout src/data_loader.py` |
| Model changes | Delete `models/`; retrain |
| App changes | `git checkout app.py pages/` |
| Full phase | `git reset --hard HEAD~1` (if you committed) |

---

*Reference: [breast_tumor_morphology_explorer_roadmap_updated.md](breast_tumor_morphology_explorer_roadmap_updated.md)*
