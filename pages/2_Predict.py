"""Predict page — sample prediction with SHAP-based story."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.data_loader import load_data
from src.train_model import (
    load_saved_model,
    FEATURE_COLUMNS,
    get_train_test_indices,
    get_train_test_metrics,
)
from src.explain import explain_prediction_shap, shap_to_story

st.set_page_config(page_title="Predict | Breast Tumor Explorer", layout="wide")
st.title("Predict & Explain")
st.caption("Only **test set** samples are shown — data the model has not seen during training.")

@st.cache_resource
def get_model():
    return load_saved_model()


@st.cache_data
def get_data():
    return load_data(drop_id=True)


@st.cache_data
def get_test_indices():
    _, test_idx = get_train_test_indices()
    return list(test_idx)  # list for Streamlit compatibility


@st.cache_data
def get_metrics(_cache_version="v2"):  # bump to invalidate cache when metrics structure changes
    model, scaler = get_model()
    return get_train_test_metrics(model, scaler)


df = get_data()
model, scaler = get_model()
test_indices = get_test_indices()
metrics = get_metrics()

# Model metrics: Train vs Test
st.subheader("Model Performance — Train vs Test")
st.markdown("Compare metrics to check for overfitting (train >> test would suggest overfitting).")
metric_cols = ["accuracy", "precision", "recall", "f1", "roc_auc"]
col_train, col_test = st.columns(2)
with col_train:
    st.markdown("**Training set**")
    for name in metric_cols:
        st.metric(name.replace("_", " ").title(), f"{metrics['train'][name]:.2%}")
with col_test:
    st.markdown("**Test set** (unseen data)")
    for name in metric_cols:
        st.metric(name.replace("_", " ").title(), f"{metrics['test'][name]:.2%}")

# Confusion matrices (compact, side by side)
with st.expander("Confusion matrices (Train vs Test)", expanded=False):
    cm_train = metrics["train"].get("confusion_matrix")
    cm_test = metrics["test"].get("confusion_matrix")
    if cm_train is None or cm_test is None:
        # Recompute if cache had old format (no confusion_matrix)
        fresh = get_train_test_metrics(model, scaler)
        cm_train = fresh["train"]["confusion_matrix"]
        cm_test = fresh["test"]["confusion_matrix"]
    labels = ["Benign", "Malignant"]
    c1, c2 = st.columns(2)
    with c1:
        fig_train = go.Figure(
            data=go.Heatmap(
                z=cm_train,
                x=labels,
                y=labels,
                text=cm_train,
                texttemplate="%{text}",
                textfont={"size": 14},
                colorscale="Blues",
            )
        )
        fig_train.update_layout(
            title="Training set",
            xaxis_title="Predicted",
            yaxis_title="Actual",
            height=220,
            margin=dict(l=60, r=20, t=40, b=40),
        )
        st.plotly_chart(fig_train, width="stretch")
    with c2:
        fig_test = go.Figure(
            data=go.Heatmap(
                z=cm_test,
                x=labels,
                y=labels,
                text=cm_test,
                texttemplate="%{text}",
                textfont={"size": 14},
                colorscale="Blues",
            )
        )
        fig_test.update_layout(
            title="Test set",
            xaxis_title="Predicted",
            yaxis_title="Actual",
            height=220,
            margin=dict(l=60, r=20, t=40, b=40),
        )
        st.plotly_chart(fig_test, width="stretch")

# Sample selector — test set only
st.subheader("Select a test sample")
idx = st.selectbox(
    "Choose a test sample to predict (model has not seen this data)",
    test_indices,
    format_func=lambda i: f"Test sample {list(test_indices).index(i) + 1} (idx {i}) — Actual: {'Malignant' if df.iloc[i]['diagnosis'] == 1 else 'Benign'}",
)

sample = df.iloc[idx]
X = sample[FEATURE_COLUMNS].values.reshape(1, -1)
X_s = scaler.transform(pd.DataFrame(X, columns=FEATURE_COLUMNS))

pred = model.predict(X_s)[0]
proba = model.predict_proba(X_s)[0, 1]
actual = int(sample["diagnosis"])

# Prediction
st.subheader("Prediction")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Predicted", "Malignant" if pred == 1 else "Benign")
with col2:
    st.metric("Actual", "Malignant" if actual == 1 else "Benign")
with col3:
    match = pred == actual
    st.metric("Match", "✓ Correct" if match else "✗ Incorrect")
with col4:
    st.metric("Malignancy probability", f"{proba:.1%}")

# SHAP explanation with story
st.subheader("Why this prediction?")
exp = explain_prediction_shap(sample, model, scaler, top_n=5)
stories = shap_to_story(exp)

for (feat, val), story in zip(exp, stories):
    direction = "↑" if val > 0 else "↓"
    st.markdown(f"**{feat}** ({direction} {val:.2f}) — {story}")
