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

**Use the sidebar** to navigate to Explore, Predict, or Simulate.
"""
)
st.caption(
    "This is an educational decision-support prototype and not a clinical diagnostic tool."
)
