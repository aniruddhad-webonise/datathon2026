"""
Bridge from morphology feature values to Layer 2 inference (probability + drivers).

Accepts partial feature dict (e.g. 6 UI features); fills missing with median.
"""

from typing import Any

import pandas as pd

from ..data_loader import load_data
from ..explain import explain_prediction_shap
from ..train_model import FEATURE_COLUMNS, load_saved_model


LAYER3_UI_FEATURES = [
    "radius_mean",
    "texture_mean",
    "area_mean",
    "concavity_mean",
    "concave_points_mean",
    "symmetry_mean",
]


def get_morphology_inference(feature_values: dict[str, float]) -> tuple[float, list[tuple[str, float]]]:
    """
    Compute malignancy probability and top morphology drivers from feature values.

    Args:
        feature_values: Dict of feature name → value. Can be 6 (UI) or all 30.
                        Missing features are filled with median from training data.

    Returns:
        (malignancy_probability, top_morphology_features)
        top_morphology_features: list of (feature_name, shap_value) for top 5
    """
    model, scaler = load_saved_model()
    df = load_data(drop_id=True)
    medians = df[FEATURE_COLUMNS].median()

    # Build full feature vector
    sample = medians.copy()
    for feat, val in feature_values.items():
        if feat in FEATURE_COLUMNS:
            sample[feat] = val

    # Predict
    X_df = pd.DataFrame(sample[FEATURE_COLUMNS].values.reshape(1, -1), columns=FEATURE_COLUMNS)
    X_s = scaler.transform(X_df)
    proba = float(model.predict_proba(X_s)[0, 1])

    # SHAP drivers
    exp = explain_prediction_shap(sample, model, scaler, top_n=5)
    top_features = [(feat, float(val)) for feat, val in exp]

    return proba, top_features


def get_sample_features(sample_index: int | None = None, sample_id: str | int | None = None) -> dict[str, float]:
    """
    Get full 30-feature dict from a dataset sample (for "Load from sample").

    Args:
        sample_index: Row index (0-based) into the dataframe
        sample_id: WDBC id (e.g. 842302 or "842302"). If provided, sample_index is ignored.

    Returns:
        Dict of feature_name → value for all 30 features.
    """
    df = load_data(drop_id=False)
    if sample_id is not None:
        row = df[df["id"].astype(str) == str(sample_id)].iloc[0]
    elif sample_index is not None:
        row = df.iloc[sample_index]
    else:
        raise ValueError("Provide sample_index or sample_id")

    return {c: float(row[c]) for c in FEATURE_COLUMNS}


def get_test_sample_options() -> list[tuple[int, str, str]]:
    """
    Get (index, id, diagnosis) for test-set samples, for "Load from sample" dropdown.

    Returns:
        List of (index, id_str, diagnosis_str) for test set rows.
    """
    from ..train_model import get_train_test_indices

    df = load_data(drop_id=False, encode_diagnosis=False)
    _, test_idx = get_train_test_indices()
    options = []
    for idx in test_idx:
        row = df.iloc[idx]
        diag = "M" if row["diagnosis"] == "M" else "B"
        options.append((idx, str(row["id"]), diag))
    return options
