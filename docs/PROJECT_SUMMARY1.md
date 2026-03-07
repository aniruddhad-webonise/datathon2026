# Breast Tumor Morphology Explorer — Project Summary

A concise overview of what we built and why. See [breast_tumor_morphology_explorer_roadmap_updated.md](breast_tumor_morphology_explorer_roadmap_updated.md) and [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) for full details.

---

## What We Built

An **interactive, explainable breast tumor decision-support prototype** using the Wisconsin Diagnostic Breast Cancer (WDBC) dataset. The tool lets users:

1. **Explore** — Class distribution; correlation heatmap with interpretation (blue = positive, red = negative); 4 demarcation charts (radius_worst, concavity_worst, concave_points_worst, area_worst) in a 2×2 grid; top predictive features (SHAP). All charts generated live in the app.
2. **Predict** — Select from **test set only** (114 samples the model has not seen); view train vs test metrics (accuracy, precision, recall, F1, ROC-AUC); expandable confusion matrices; prediction with SHAP-based explanation; compare predicted vs actual label.
3. **Simulate** — Adjust feature sliders and watch malignancy probability update in real time.

---

## Why We Did What We Did

### 1. Story-first approach

**What:** The primary deliverable is a **story from the data**, not just a working model.

**Why:** Technical outputs alone don’t drive action. The roadmap’s Story-First Principles say: *"The story from the data is the primary deliverable."* We focus on clear demarcation, SHAP-based narrative, and insights that could inform prevention or risk mitigation.

---

### 2. Demarcation charts — why `radius_worst`, `concavity_worst`, `concave_points_worst`, `area_worst`?

**What:** Box plots showing feature distributions by diagnosis (benign vs malignant) for a small set of features.

**Why these features:**

- **“Worst” features** — Each feature has mean, standard error, and “worst” (mean of the three largest values per image). The WDBC documentation notes that *"best predictive accuracy obtained using one separating plane in the 3-D space of Worst Area, Worst Smoothness and Mean Texture"* — the “worst” variants capture the most extreme nuclei and tend to separate classes better.
- **`radius_worst`, `area_worst`, `perimeter_worst`** — Size-related. Malignant nuclei are typically larger; these show clear separation.
- **`concavity_worst`, `concave_points_worst`** — Shape irregularity. Concavity is *"severity of concave portions of the contour"*; concave points are *"number of concave portions of the contour"*. Malignant nuclei tend to be more irregular, so these are strong discriminators.
- **Scope** — The roadmap’s “Recommended Feature Subset” suggests 5–6 features for *"easier UI, faster debugging, clearer story."* We use these for demarcation and the simulator.

---

### 3. Logistic regression + StandardScaler

**What:** `StandardScaler` followed by `LogisticRegression` (stratified 80/20 split).

**Why:**

- **Interpretability** — Coefficients are easy to interpret; the roadmap avoids deep learning and favors interpretable models.
- **Scaling** — Logistic regression benefits from standardized features for stable coefficients and convergence.
- **Stratified split** — Keeps class balance in train and test (357 benign, 212 malignant).

---

### 4. SHAP for explainability (not just coefficients)

**What:** SHAP values for global importance and local explanations, plus plain-language story text.

**Why:**

- **Storytelling** — The roadmap says: *"Do not stop at the technical output. Translate SHAP into narrative."* SHAP gives both global and per-sample explanations.
- **Trust** — Users see *why* a case was predicted malignant (e.g., *"High concavity pushed this toward malignancy"*), not only the prediction.
- **Actionable** — Framed for screening and risk mitigation: which features matter and how they relate to risk.

---

### 5. Simulator with bounded sliders

**What:** Sliders for the 5 key features, with bounds from training data min/max.

**Why:**

- **What-if exploration** — Answers *"How do changes in morphology affect risk?"* — the roadmap’s “alive” component.
- **Bounds** — Sliders are limited to the training range to avoid extrapolation and unreliable predictions.
- **Educational** — Helps users understand how feature values relate to malignancy risk.

---

### 6. Test-set-only evaluation on the Predict page

**What:** Only **test set** samples (114 of 569) are available for prediction. The model was trained on 455 samples; test samples were never seen during training.

**Why:** Proper evaluation requires unseen data. Showing predictions on training data would overstate performance.

---

### 7. Train vs test metrics and confusion matrices

**What:** The Predict page shows metrics for both training and test sets (accuracy, precision, recall, F1, ROC-AUC). An expandable section displays confusion matrices side by side for train and test.

**Why:** Comparing train vs test helps detect overfitting (train >> test). Confusion matrices show where the model errs (false positives, false negatives).

---

### 8. Actual vs predicted on the Predict page

**What:** For each sample, we show Predicted, Actual, Match (✓/✗), and Malignancy probability.

**Why:** Lets users verify model behavior, find misclassified cases, and build trust by comparing predictions to ground truth.

---

### 9. Correlation heatmap interpretation

**What:** The Explore page explains the heatmap: blue = positive correlation, red = negative, white = none. It also describes strong blocks (radius/perimeter/area), mean/SE/worst clusters, and multicollinearity.

**Why:** Users can interpret the heatmap without guessing. The diagonal (same feature vs itself = +1) correctly appears blue.

---

### 10. Data validation (including ID 855133)

**What:** Check for missing values, duplicates, and the known anomaly (ID 855133, where mean values are duplicated in worst fields).

**Why:** The roadmap requires validation and says to *"log findings but do not modify dataset unless critical."* We detect and log anomalies without changing the data.

---

### 11. Documentation and polish

**What:** README with "What the data tells us" and limitations; Home page with dataset overview, model explanation, and limitations; `findings_day1.md` with morphology story; optional `scripts/generate_plots.py` for static PNGs; cache versioning for metrics; `width="stretch"` for Plotly charts (replacing deprecated `use_container_width`).

**Why:** Clear documentation supports reproducibility and demo readiness. Cache versioning avoids stale metrics when the metrics structure changes.

---

## Tech choices

| Choice | Why |
|--------|-----|
| **uv** | Fast, reproducible Python environment and dependency management |
| **Streamlit** | Quick to build interactive apps with minimal code |
| **Plotly** | Interactive charts for exploration; `width="stretch"` (replaces deprecated `use_container_width`) |
| **SHAP LinearExplainer** | Exact explanations for logistic regression, no sampling |
| **5–6 features in UI** | Simpler interface, clearer story, easier debugging |
| **Live charts in app** | All Explore charts generated in-app; optional `scripts/generate_plots.py` for static PNGs |

---

## Project structure

```
├── app.py              # Home + disclaimer, dataset overview, model explanation, limitations
├── pages/               # 1_Explore, 2_Predict, 3_Simulate
├── src/                 # data_loader, train_model, explain
│   ├── train_model.py  # get_train_test_indices, get_train_test_metrics (train + test)
│   └── ...
├── models/              # logreg.pkl
├── data/                # wdbc.data, wdbc.names
├── notebooks/           # 01_data_check.ipynb (EDA)
├── scripts/             # generate_plots.py (optional static PNGs)
├── assets/plots/        # Optional: class_distribution, correlation_heatmap, demarcation_*.png
├── findings_day1.md     # Morphology story, top features, implications
└── docs/                # Roadmap, implementation guide, NEXT_STEPS, this summary
```

---

## References

- [breast_tumor_morphology_explorer_roadmap_updated.md](breast_tumor_morphology_explorer_roadmap_updated.md) — Goals, scope, story-first principles
- [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) — Step-by-step implementation checklist
- [wdbc.names](../data/wdbc.names) — WDBC dataset documentation
