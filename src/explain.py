"""SHAP-based explanations and story generation."""

import pandas as pd
import shap
from sklearn.linear_model import LogisticRegression

from .data_loader import load_data
from .train_model import FEATURE_COLUMNS, get_train_test_split, load_saved_model

# Plain-language interpretations for top features (positive = toward malignancy)
FEATURE_STORY = {
    "concavity_worst": "Irregular nucleus shape (concavity) pushed toward malignancy.",
    "concave_points_worst": "More concave portions of the nucleus contour increased risk.",
    "radius_worst": "Larger nucleus size increased risk.",
    "perimeter_worst": "Larger nucleus perimeter pushed toward malignancy.",
    "area_worst": "Larger nucleus area increased risk.",
    "texture_worst": "Higher texture variation (gray-scale) increased risk.",
    "compactness_worst": "Higher compactness (perimeter²/area) pushed toward malignancy.",
    "smoothness_worst": "Smoothness affected the prediction.",
    "symmetry_worst": "Symmetry of the nucleus influenced the result.",
    "fractal_dimension_worst": "Fractal dimension (contour irregularity) affected risk.",
    "concavity_mean": "Mean concavity pushed toward malignancy.",
    "concave_points_mean": "Mean concave points increased risk.",
    "radius_mean": "Mean nucleus radius influenced risk.",
    "perimeter_mean": "Mean perimeter pushed toward malignancy.",
    "area_mean": "Mean area increased risk.",
    "texture_mean": "Mean texture affected the prediction.",
    "compactness_mean": "Mean compactness influenced risk.",
    "smoothness_mean": "Mean smoothness affected the result.",
    "symmetry_mean": "Mean symmetry influenced risk.",
    "fractal_dimension_mean": "Mean fractal dimension affected risk.",
    "radius_se": "Radius standard error influenced risk.",
    "texture_se": "Texture standard error affected the prediction.",
    "perimeter_se": "Perimeter standard error influenced risk.",
    "area_se": "Area standard error affected risk.",
    "smoothness_se": "Smoothness standard error influenced risk.",
    "compactness_se": "Compactness standard error affected risk.",
    "concavity_se": "Concavity standard error pushed toward malignancy.",
    "concave_points_se": "Concave points standard error increased risk.",
    "symmetry_se": "Symmetry standard error influenced risk.",
    "fractal_dimension_se": "Fractal dimension standard error affected risk.",
}


def get_shap_importance(model=None, scaler=None):
    """
    Compute global SHAP feature importance (mean absolute SHAP per feature).

    Returns:
        pd.Series with feature names as index, mean |SHAP| as values, sorted descending.
    """
    if model is None or scaler is None:
        model, scaler = load_saved_model()

    X_train, X_test, y_train, y_test = get_train_test_split()
    X_train_s = scaler.transform(X_train)

    explainer = shap.LinearExplainer(model, X_train_s)
    shap_values = explainer.shap_values(X_train_s)

    mean_abs = pd.Series(
        abs(shap_values).mean(axis=0),
        index=FEATURE_COLUMNS,
    ).sort_values(ascending=False)

    return mean_abs


def explain_prediction_shap(sample: pd.Series | pd.DataFrame, model=None, scaler=None, top_n: int = 5):
    """
    Return SHAP values for one sample, top N features.

    Args:
        sample: One row of features (30 values). Can include id/diagnosis; they are dropped.
        model, scaler: Trained model and scaler. Load from disk if None.
        top_n: Number of top features to return.

    Returns:
        List of (feature_name, shap_value) tuples, sorted by |shap_value| descending.
    """
    if model is None or scaler is None:
        model, scaler = load_saved_model()

    # Extract feature values in correct order (DataFrame for scaler compatibility)
    if isinstance(sample, pd.DataFrame):
        sample = sample.iloc[0]
    X_df = pd.DataFrame(sample[FEATURE_COLUMNS].values.reshape(1, -1), columns=FEATURE_COLUMNS)
    X_s = scaler.transform(X_df)

    X_train, _, _, _ = get_train_test_split()
    X_train_s = scaler.transform(X_train)

    explainer = shap.LinearExplainer(model, X_train_s)
    shap_values = explainer.shap_values(X_s)

    # shap_values is (1, 30) for one sample
    vals = shap_values[0] if hasattr(shap_values, "__len__") and len(shap_values) > 1 else shap_values
    if hasattr(vals, "shape") and len(vals.shape) > 1:
        vals = vals[0]

    ranked = sorted(
        zip(FEATURE_COLUMNS, vals),
        key=lambda x: abs(x[1]),
        reverse=True,
    )
    return ranked[:top_n]


def shap_to_story(shap_results: list[tuple[str, float]]) -> list[str]:
    """
    Convert SHAP output to plain-language narrative.

    Args:
        shap_results: List of (feature_name, shap_value) from explain_prediction_shap.

    Returns:
        List of story sentences, one per feature.
    """
    stories = []
    for feat, val in shap_results:
        direction = "pushed toward malignancy" if val > 0 else "pushed toward benign"
        custom = FEATURE_STORY.get(feat, f"Feature {feat} {direction}.")
        stories.append(custom)
    return stories
