"""Simulate page — what-if feature sliders."""

import streamlit as st
import pandas as pd
import numpy as np

from src.data_loader import load_data
from src.train_model import load_saved_model, FEATURE_COLUMNS
from src.explain import explain_prediction_shap, shap_to_story

st.set_page_config(page_title="Simulate | Breast Tumor Explorer", layout="wide")
st.title("What-If Simulator")
st.caption("Adjust features and watch malignancy probability update.")

SIMULATOR_FEATURES = [
    "radius_worst",
    "perimeter_worst",
    "area_worst",
    "concavity_worst",
    "concave_points_worst",
]

@st.cache_resource
def get_model():
    return load_saved_model()


@st.cache_data
def get_bounds():
    df = load_data(drop_id=True)
    bounds = {}
    for f in SIMULATOR_FEATURES:
        bounds[f] = (df[f].min(), df[f].max())
    return bounds


model, scaler = get_model()
bounds = get_bounds()

# Sliders
st.subheader("Adjust feature values")
values = {}
for feat in SIMULATOR_FEATURES:
    lo, hi = bounds[feat]
    values[feat] = st.slider(
        feat,
        min_value=float(lo),
        max_value=float(hi),
        value=float((lo + hi) / 2),
        step=0.01 if lo < 1 else 1.0,
    )

# Build full feature vector (use median for non-slider features)
df = load_data(drop_id=True)
medians = df[FEATURE_COLUMNS].median()
sample = medians.copy()
for f in SIMULATOR_FEATURES:
    sample[f] = values[f]

# Predict
X = sample[FEATURE_COLUMNS].values.reshape(1, -1)
X_df = pd.DataFrame(X, columns=FEATURE_COLUMNS)
X_s = scaler.transform(X_df)
proba = model.predict_proba(X_s)[0, 1]
pred = model.predict(X_s)[0]

# Output
st.subheader("Result")
st.metric("Malignancy probability", f"{proba:.1%}")
st.caption("Predicted: **Malignant**" if pred == 1 else "Predicted: **Benign**")

# Explanation for this synthetic sample
sample_series = sample
exp = explain_prediction_shap(sample_series, model, scaler, top_n=5)
stories = shap_to_story(exp)
st.markdown("**Top drivers for this configuration:**")
for (feat, val), story in zip(exp, stories):
    st.markdown(f"- {feat}: {story}")
