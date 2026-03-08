"""Recommend page — Layer 3 diagnostic recommendation."""

import streamlit as st

from src.data_loader import load_data
from src.diagnostic_recommendation import (
    get_morphology_inference,
    get_sample_features,
    get_test_sample_options,
    recommend,
)

LAYER3_FEATURES = [
    "radius_mean",
    "texture_mean",
    "area_mean",
    "concavity_mean",
    "concave_points_mean",
    "symmetry_mean",
]

PRIORITY_OPTIONS = [
    ("Not provided", None),
    ("P0 — Not applicable", "P0_not_applicable"),
    ("P1 — Highest review priority", "P1_highest_review_priority"),
    ("P2 — Expedited review priority", "P2_expedited_review_priority"),
    ("P3 — Routine review priority", "P3_routine_review_priority"),
]

st.set_page_config(page_title="Recommend | Layer 3", layout="wide")
st.title("Diagnostic Recommendation (Layer 3)")
st.caption(
    "Enter morphology features and optional context. Layer 3 recommends the next diagnostic step. "
    "**Layer 3 does not diagnose** — it provides decision-support only."
)


@st.cache_data
def get_bounds_and_defaults():
    df = load_data(drop_id=True)
    bounds = {}
    defaults = {}
    for f in LAYER3_FEATURES:
        bounds[f] = (float(df[f].min()), float(df[f].max()))
        defaults[f] = float(df[f].median())
    return bounds, defaults


bounds, defaults = get_bounds_and_defaults()

# Morphology inputs
st.subheader("Morphology features")
st.caption("Adjust values or use «Load from sample» to pre-fill from a test-set case.")

col1, col2 = st.columns([2, 1])
with col2:
    test_options = get_test_sample_options()
    sample_labels = ["—"] + [f"ID {oid} ({d})" for _, oid, d in test_options]
    sample_ids = [None] + [oid for _, oid, _ in test_options]
    sample_indices = [-1] + [idx for idx, _, _ in test_options]
    load_choice = st.selectbox(
        "Load from sample",
        options=range(len(sample_labels)),
        format_func=lambda i: sample_labels[i],
        key="load_sample",
    )

# Initialize session state for feature values
if "feature_values" not in st.session_state:
    st.session_state.feature_values = {f: defaults[f] for f in LAYER3_FEATURES}

# Load from sample (when user selects a sample, we need to update on next run - use session state)
if load_choice > 0:
    idx = sample_indices[load_choice]
    sample_feats = get_sample_features(sample_index=idx)
    st.session_state.feature_values = sample_feats
    st.info(f"Loaded sample ID {sample_ids[load_choice]}")

# Sliders for 6 features
feature_values = {}
for i, feat in enumerate(LAYER3_FEATURES):
    lo, hi = bounds[feat]
    val = st.session_state.feature_values.get(feat, defaults[feat])
    feature_values[feat] = st.slider(
        feat,
        min_value=lo,
        max_value=hi,
        value=float(val),
        step=0.01 if lo < 1 else 1.0,
        key=f"feat_{feat}",
    )

# Clinical context (optional)
st.subheader("Clinical context (optional)")
c1, c2, c3, c4 = st.columns(4)
with c1:
    age = st.number_input("Age (years)", min_value=0, max_value=120, value=None, placeholder="Unknown")
with c2:
    pregnancy_status = st.selectbox(
        "Pregnancy / lactation",
        ["Unknown", "None", "Pregnant", "Lactating"],
        key="pregnancy",
    )
with c3:
    prior_imaging = st.selectbox(
        "Prior imaging",
        ["None", "Ultrasound completed", "Mammography completed", "Unknown"],
        key="prior_imaging",
    )
with c4:
    prior_biopsy = st.selectbox(
        "Prior biopsy / FNA",
        ["None", "FNA performed", "Core biopsy performed", "Unknown"],
        key="prior_biopsy",
    )

# Map UI values to API values
_pregnancy_map = {"Unknown": None, "None": "none", "Pregnant": "pregnant", "Lactating": "lactating"}
_imaging_map = {
    "None": "none",
    "Ultrasound completed": "ultrasound_completed",
    "Mammography completed": "mammography_completed",
    "Unknown": "unknown",
}
_biopsy_map = {
    "None": "none",
    "FNA performed": "fna_performed",
    "Core biopsy performed": "core_biopsy_performed",
    "Unknown": "unknown",
}

# Layer 1 priority
st.subheader("Layer 1 priority (optional)")
priority_selection = st.selectbox(
    "Priority bucket",
    options=PRIORITY_OPTIONS,
    format_func=lambda x: x[0],
    key="priority",
)
priority_bucket = priority_selection[1] if priority_selection else None

# Get recommendation button
get_rec = st.button("Get recommendation")

if get_rec:
    with st.spinner("Computing morphology inference and recommendation…"):
        try:
            prob, top_features = get_morphology_inference(feature_values)
            result = recommend(
                priority_bucket=priority_bucket,
                malignancy_probability=prob,
                top_morphology_features=top_features,
                age=age,
                pregnancy_status=_pregnancy_map.get(pregnancy_status),
                prior_imaging_status=_imaging_map.get(prior_imaging),
                prior_biopsy_status=_biopsy_map.get(prior_biopsy),
            )

            st.subheader("Result")

            if result["not_applicable"]:
                st.warning(result["reasoning"][0])
            else:
                st.metric("Malignancy probability", f"{prob:.1%}")
                st.metric("Recommended next step", result["recommendation_label"])
                st.markdown("**Reasoning**")
                for bullet in result["reasoning"]:
                    st.markdown(f"- {bullet}")
                st.info(result["disclaimer"])

            with st.expander("Top morphology drivers", expanded=False):
                for feat, val in top_features:
                    st.text(f"{feat}: {val:+.3f}")

        except Exception as e:
            st.error(f"Error: {e}")

st.caption(
    "This is an educational decision-support prototype. Layer 3 recommends diagnostic pathways only; "
    "it does not diagnose cancer or recommend treatment."
)
