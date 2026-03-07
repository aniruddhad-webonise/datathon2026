"""Explore page — tumor morphology visualizations and demarcation."""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.data_loader import load_data
from src.explain import get_shap_importance

st.set_page_config(page_title="Explore | Breast Tumor Explorer", layout="wide")
st.title("Explore Tumor Morphology")
st.caption("All charts are generated live from the data. No external plot files needed.")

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
counts = df["diagnosis"].value_counts().sort_index()
fig_bar = px.bar(
    x=["Benign", "Malignant"],
    y=[counts.get(0, 0), counts.get(1, 0)],
    labels={"x": "Diagnosis", "y": "Count"},
    color=[0, 1],
    color_continuous_scale=["#2ecc71", "#e74c3c"],
)
fig_bar.update_layout(showlegend=False, coloraxis_showscale=False)
st.plotly_chart(fig_bar, width="stretch")

# Correlation heatmap
st.subheader("Feature Correlation Heatmap")
st.markdown(
    """
**What this heatmap shows:** Each cell shows the **correlation** between two features (−1 to +1). 
- **Blue** = positive correlation (features tend to increase together; diagonal is +1, so same feature vs itself is blue)
- **Red** = negative correlation (one increases as the other decreases)
- **White** = no linear relationship

**What the data tells us:**
- **Strong blocks** — Radius, perimeter, and area are highly correlated (they measure related aspects of nucleus size). 
  This is expected: perimeter ∝ radius, area ∝ radius².
- **Mean / SE / worst clusters** — Each base feature (e.g. radius) has three variants (mean, standard error, worst). 
  These often correlate within their group.
- **Multicollinearity** — Some features carry redundant information. The model can still use them, but SHAP helps 
  identify which features drive predictions most.
"""
)
corr = df.drop(columns=["diagnosis"]).corr()
fig_corr = go.Figure(
    data=go.Heatmap(
        z=corr.values,
        x=corr.columns,
        y=corr.columns,
        colorscale="RdBu",
        zmid=0,
    )
)
fig_corr.update_layout(height=700)
st.plotly_chart(fig_corr, width="stretch")

# Demarcation: feature distributions by diagnosis
st.subheader("Demarcation — Benign vs Malignant Feature Values")
st.caption("Where do benign and malignant cases differ? Key features show clear separation.")

DEMARCATION_FEATURES = ["radius_worst", "concavity_worst", "concave_points_worst", "area_worst"]
df_plot = df.copy()
df_plot["Diagnosis"] = df_plot["diagnosis"].map({0: "Benign", 1: "Malignant"})

# Show all 4 demarcation charts in 2x2 grid
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)
demarcation_cols = [row1_col1, row1_col2, row2_col1, row2_col2]
for i, feat in enumerate(DEMARCATION_FEATURES):
    fig = px.box(
        df_plot,
        x="Diagnosis",
        y=feat,
        color="Diagnosis",
        color_discrete_map={"Benign": "#2ecc71", "Malignant": "#e74c3c"},
    )
    fig.update_layout(title=f"{feat} by diagnosis", showlegend=False)
    demarcation_cols[i].plotly_chart(fig, width="stretch")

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
st.plotly_chart(fig_shap, width="stretch")
