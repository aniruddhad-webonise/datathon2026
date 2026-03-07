# Breast Tumor Morphology Explorer

An interactive, explainable AI prototype that helps users understand how cell nucleus features relate to breast tumor malignancy and explore diagnostic risk.

## Setup

```bash
uv sync
```

## Run the app

```bash
uv run streamlit run app.py
```

## Train the model (optional)

```bash
uv run python -m src.train_model
```

## Run EDA notebook

```bash
cd notebooks && uv run jupyter notebook 01_data_check.ipynb
```

## Generate static EDA plots (optional)

The **Explore** page generates all charts live in the app. To save static PNGs for reports:

```bash
uv run python scripts/generate_plots.py
```

Saves to `assets/plots/` (class distribution, correlation heatmap, demarcation charts).

## Data

Uses the [Wisconsin Diagnostic Breast Cancer (WDBC)](https://archive.ics.uci.edu/ml/datasets/Breast+Cancer+Wisconsin+%28Diagnostic%29) dataset — 569 samples, 30 features from FNA images of breast mass cell nuclei.

## What the data tells us

Malignant tumors tend to have **larger, more irregular cell nuclei** than benign tumors. The clearest separation comes from:

- **Size** — `radius_worst`, `area_worst`, `perimeter_worst` (malignant nuclei are larger)
- **Shape irregularity** — `concavity_worst`, `concave_points_worst` (malignant nuclei have more pronounced concave contours)

These morphology patterns could inform screening: features that differ between benign and malignant cases are candidates for monitoring in FNA-based diagnostics.

## Limitations

- **Educational prototype only** — Not a clinical diagnostic tool. Do not use for medical decisions.
- **Dataset scope** — WDBC is a research dataset (1995); real-world populations may differ.
- **Model scope** — Logistic regression on 30 features; performance depends on data quality and feature relevance.

## Project structure

```
├── app.py              # Streamlit entry point
├── pages/               # Explore, Predict, Simulate
├── src/                 # data_loader, train_model, explain
├── models/              # logreg.pkl (trained model)
├── data/                # wdbc.data
├── notebooks/           # EDA
└── docs/                # Roadmap & implementation guide
```
