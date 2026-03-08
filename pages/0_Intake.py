"""Intake page — Layer 1 patient complaint triage."""

import streamlit as st

from src.patient_ingestion import process_remark

st.set_page_config(page_title="Intake | CVision Layer 1", layout="wide")
st.title("Patient Intake")
st.caption(
    "Enter a patient complaint. The system extracts symptom signals and assigns a review-priority bucket. "
    "**Layer 1 does not diagnose** — it prioritizes cases for downstream diagnostic workup."
)

# Text input
remark = st.text_area(
    "Patient complaint",
    placeholder="e.g. I noticed a firm lump near the outer side of my right breast that has not gone away for a few weeks.",
    height=120,
)

submit = st.button("Submit")

# Cache result per input to avoid duplicate API calls on rerun
if "last_remark" not in st.session_state:
    st.session_state.last_remark = None
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "followup_used" not in st.session_state:
    st.session_state.followup_used = False  # Only allow one follow-up per complaint

if submit and remark and remark.strip():
    with st.spinner("Extracting symptoms and assigning priority…"):
        try:
            result = process_remark(remark.strip())
            st.session_state.last_remark = remark.strip()
            st.session_state.last_result = result
            st.session_state.followup_used = False  # Reset for new complaint
        except Exception as e:
            st.error(f"Error: {e}")
            st.session_state.last_result = None

# Show result if we have one
if st.session_state.last_result is not None:
    result = st.session_state.last_result

    # Show banner when result was updated after follow-up answer
    if st.session_state.followup_used:
        st.success("**Updated result** — Refreshed based on your follow-up answer.")

    # Priority result card
    bucket = result["priority_bucket"]
    bucket_label = {
        "P0_not_applicable": "P0 — Not applicable / redirect",
        "P1_highest_review_priority": "P1 — Highest review priority",
        "P2_expedited_review_priority": "P2 — Expedited review priority",
        "P3_routine_review_priority": "P3 — Routine review priority",
    }.get(bucket, bucket)

    st.subheader("Result")
    col_priority, col_ready = st.columns([2, 1])
    with col_priority:
        st.metric("Priority bucket", bucket_label)
    with col_ready:
        st.metric("Handoff ready", "Yes" if result["handoff_ready"] else "No")

    # Reasoning bullets
    st.markdown("**Reasoning**")
    for bullet in result["reasoning_summary"]:
        st.markdown(f"- {bullet}")

    # Missing information (follow-up questions) — at most one follow-up per complaint
    if result.get("missing_information"):
        st.markdown("**Suggested follow-up**")
        for q in result["missing_information"]:
            st.info(q)

        # Only show input if we haven't already used our one follow-up
        if not st.session_state.followup_used:
            st.markdown("**Your answer** (optional — add details to refine the priority)")
            followup_answer = st.text_input(
                "Answer the follow-up question above",
                placeholder="e.g. Near the outer side of my right breast",
                key="followup_answer",
            )
            submit_answer = st.button("Submit answer")

            if submit_answer and followup_answer and followup_answer.strip():
                # Combine original remark + answer and re-run pipeline (one follow-up only)
                combined_remark = f"{st.session_state.last_remark} {followup_answer.strip()}"
                with st.spinner("Re-processing with your answer…"):
                    try:
                        new_result = process_remark(combined_remark)
                        st.session_state.last_remark = combined_remark
                        st.session_state.last_result = new_result
                        st.session_state.followup_used = True  # No further follow-ups
                        st.rerun()  # Refresh to show updated result
                    except Exception as e:
                        st.error(f"Error: {e}")
        else:
            st.caption("_One follow-up per complaint. Click «Start over» to begin a new complaint._")

    # Extracted fields expander
    with st.expander("Extracted symptom fields", expanded=False):
        symptoms = result.get("extracted_symptoms", {})
        for k, v in symptoms.items():
            st.text(f"{k}: {v}")

    # Handoff output panel
    with st.expander("Handoff payload (for Layer 2)", expanded=False):
        # Show a clean subset for readability
        handoff_preview = {
            "priority_bucket": result["priority_bucket"],
            "handoff_ready": result["handoff_ready"],
            "schema_version": result.get("schema_version"),
            "timestamp": result.get("timestamp"),
        }
        st.json(handoff_preview)
        st.caption("Full payload includes extracted_symptoms, reasoning_summary, missing_information.")

    st.divider()
    if st.button("Start over", type="secondary"):
        st.session_state.last_remark = None
        st.session_state.last_result = None
        st.session_state.followup_used = False
        st.rerun()

st.caption(
    "This is an educational decision-support prototype and not a clinical diagnostic tool. "
    "Layer 1 prioritizes review only; it does not diagnose cancer."
)
