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

## Data

Uses the [Wisconsin Diagnostic Breast Cancer (WDBC)](https://archive.ics.uci.edu/ml/datasets/Breast+Cancer+Wisconsin+%28Diagnostic%29) dataset — 569 samples, 30 features from FNA images of breast mass cell nuclei.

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
