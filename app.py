"""Breast Tumor Morphology Explorer — Streamlit app entry point."""

import streamlit as st

st.set_page_config(
    page_title="Breast Tumor Morphology Explorer",
    page_icon="🔬",
    layout="wide",
)

st.title("Breast Tumor Morphology Explorer")
st.markdown(
    """
An interactive, explainable AI prototype that helps users understand how cell nucleus 
features relate to breast tumor malignancy and interactively explore diagnostic risk.

**Use the sidebar** to navigate to Intake (Layer 1), Explore, Predict, Simulate, or Recommend (Layer 3).
"""
)

st.subheader("Dataset overview")
st.markdown(
    """
The [Wisconsin Diagnostic Breast Cancer (WDBC)](https://archive.ics.uci.edu/ml/datasets/Breast+Cancer+Wisconsin+%28Diagnostic%29) 
dataset contains **569 samples** from fine-needle aspirate (FNA) images of breast mass cell nuclei. 
Each sample has **30 real-valued features** (size, texture, shape irregularity, etc.) and a **diagnosis**: 
benign (357) or malignant (212).
"""
)

st.subheader("How the model works")
st.markdown(
    """
We use **logistic regression** on standardized features for interpretability. 
**SHAP values** explain each prediction in plain language — e.g. *"High concavity pushed this toward malignancy"* — 
so the story is not just technical, but actionable.
"""
)

st.subheader("Limitations")
st.markdown(
    """
- **Educational prototype only** — Not a clinical diagnostic tool. Do not use for medical decisions.
- **Dataset scope** — WDBC is a research dataset (1995); real-world populations may differ.
- **Model scope** — Logistic regression on 30 features; performance depends on data quality.
"""
)

st.caption(
    "This is an educational decision-support prototype and not a clinical diagnostic tool."
)
