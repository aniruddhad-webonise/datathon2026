"""Predict page — sample prediction with SHAP-based story."""

import streamlit as st
import pandas as pd

from src.data_loader import load_data
from src.train_model import load_saved_model, FEATURE_COLUMNS
from src.explain import explain_prediction_shap, shap_to_story

st.set_page_config(page_title="Predict | Breast Tumor Explorer", layout="wide")
st.title("Predict & Explain")

@st.cache_resource
def get_model():
    return load_saved_model()


@st.cache_data
def get_data():
    return load_data(drop_id=True)


df = get_data()
model, scaler = get_model()

# Sample selector
st.subheader("Select a sample")
idx = st.selectbox(
    "Choose a sample to predict",
    range(len(df)),
    format_func=lambda i: f"Sample {i} — Diagnosis: {'Malignant' if df.iloc[i]['diagnosis'] == 1 else 'Benign'}",
)

sample = df.iloc[idx]
X = sample[FEATURE_COLUMNS].values.reshape(1, -1)
X_s = scaler.transform(pd.DataFrame(X, columns=FEATURE_COLUMNS))

pred = model.predict(X_s)[0]
proba = model.predict_proba(X_s)[0, 1]

# Prediction
st.subheader("Prediction")
col1, col2 = st.columns(2)
with col1:
    st.metric("Predicted", "Malignant" if pred == 1 else "Benign")
with col2:
    st.metric("Malignancy probability", f"{proba:.1%}")

# SHAP explanation with story
st.subheader("Why this prediction?")
exp = explain_prediction_shap(sample, model, scaler, top_n=5)
stories = shap_to_story(exp)

for (feat, val), story in zip(exp, stories):
    direction = "↑" if val > 0 else "↓"
    st.markdown(f"**{feat}** ({direction} {val:.2f}) — {story}")
