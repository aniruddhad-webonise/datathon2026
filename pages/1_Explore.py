"""Explore page — tumor morphology visualizations and demarcation."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.data_loader import load_data
from src.explain import get_shap_importance

st.set_page_config(page_title="Explore | Breast Tumor Explorer", layout="wide")
st.title("Explore Tumor Morphology")

# Load data (cached)
@st.cache_data
def get_data():
    return load_data(drop_id=True)


@st.cache_data
def get_shap_imp():
    return get_shap_importance()


df = get_data()
shap_imp = get_shap_imp()

# Class distribution
st.subheader("Class Distribution")
col1, col2 = st.columns(2)
with col1:
    counts = df["diagnosis"].value_counts().sort_index()
    fig_bar = px.bar(
        x=["Benign", "Malignant"],
        y=[counts.get(0, 0), counts.get(1, 0)],
        labels={"x": "Diagnosis", "y": "Count"},
        color=[0, 1],
        color_continuous_scale=["#2ecc71", "#e74c3c"],
    )
    fig_bar.update_layout(showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig_bar, use_container_width=True)

# Demarcation: feature distributions by diagnosis
st.subheader("Demarcation — Benign vs Malignant Feature Values")
st.caption("Where do benign and malignant cases differ? Key features show clear separation.")

DEMARCATION_FEATURES = ["radius_worst", "concavity_worst", "concave_points_worst", "area_worst"]
df_plot = df.copy()
df_plot["Diagnosis"] = df_plot["diagnosis"].map({0: "Benign", 1: "Malignant"})

for feat in DEMARCATION_FEATURES[:2]:  # Show 2 for brevity
    fig = px.box(
        df_plot,
        x="Diagnosis",
        y=feat,
        color="Diagnosis",
        color_discrete_map={"Benign": "#2ecc71", "Malignant": "#e74c3c"},
    )
    fig.update_layout(title=f"{feat} by diagnosis", showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# SHAP global importance
st.subheader("Top Predictive Features (SHAP)")
st.caption("Which features drive malignancy across the dataset?")
top_n = shap_imp.head(10)
fig_shap = px.bar(
    x=top_n.values,
    y=top_n.index,
    orientation="h",
    labels={"x": "Mean |SHAP|", "y": "Feature"},
)
fig_shap.update_layout(height=400)
st.plotly_chart(fig_shap, use_container_width=True)
