"""Train and evaluate the baseline logistic regression model."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from .data_loader import load_data

FEATURE_COLUMNS = [
    "radius_mean",
    "texture_mean",
    "perimeter_mean",
    "area_mean",
    "smoothness_mean",
    "compactness_mean",
    "concavity_mean",
    "concave_points_mean",
    "symmetry_mean",
    "fractal_dimension_mean",
    "radius_se",
    "texture_se",
    "perimeter_se",
    "area_se",
    "smoothness_se",
    "compactness_se",
    "concavity_se",
    "concave_points_se",
    "symmetry_se",
    "fractal_dimension_se",
    "radius_worst",
    "texture_worst",
    "perimeter_worst",
    "area_worst",
    "smoothness_worst",
    "compactness_worst",
    "concavity_worst",
    "concave_points_worst",
    "symmetry_worst",
    "fractal_dimension_worst",
]

RANDOM_STATE = 42
TEST_SIZE = 0.2


def get_train_test_split():
    """Return stratified train/test split. X has 30 features, y is diagnosis."""
    df = load_data(drop_id=True)
    X = df[FEATURE_COLUMNS]
    y = df["diagnosis"]
    return train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE
    )


def get_train_test_indices():
    """Return (train_indices, test_indices) into the full dataframe. Same split as get_train_test_split."""
    df = load_data(drop_id=True)
    y = df["diagnosis"]
    indices = np.arange(len(df))
    train_idx, test_idx = train_test_split(
        indices, test_size=TEST_SIZE, stratify=y, random_state=RANDOM_STATE
    )
    return train_idx, test_idx


def get_scaled_data():
    """Return scaled X_train, X_test, and fitted scaler."""
    X_train, X_test, y_train, y_test = get_train_test_split()
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)
    return X_train_s, X_test_s, scaler


def train_model():
    """Train logistic regression, return (model, scaler)."""
    X_train, X_test, y_train, y_test = get_train_test_split()
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    model = LogisticRegression(max_iter=1000, random_state=RANDOM_STATE)
    model.fit(X_train_s, y_train)

    return model, scaler


def evaluate_model():
    """Compute metrics on test set. Returns dict with accuracy, precision, recall, f1, roc_auc, confusion_matrix."""
    model, scaler = train_model()
    X_train, X_test, y_train, y_test = get_train_test_split()
    X_test_s = scaler.transform(X_test)
    y_pred = model.predict(X_test_s)
    y_proba = model.predict_proba(X_test_s)[:, 1]

    return {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "f1": f1_score(y_test, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_test, y_proba),
        "confusion_matrix": confusion_matrix(y_test, y_pred),
    }


def get_train_test_metrics(model=None, scaler=None):
    """
    Return metrics for both training and test sets.
    Useful for checking overfitting (train >> test suggests overfitting).
    """
    if model is None or scaler is None:
        model, scaler = load_saved_model()

    X_train, X_test, y_train, y_test = get_train_test_split()
    X_train_s = scaler.transform(X_train)
    X_test_s = scaler.transform(X_test)

    y_pred_train = model.predict(X_train_s)
    y_pred_test = model.predict(X_test_s)
    y_proba_train = model.predict_proba(X_train_s)[:, 1]
    y_proba_test = model.predict_proba(X_test_s)[:, 1]

    def _metrics(y_true, y_pred, y_proba):
        return {
            "accuracy": accuracy_score(y_true, y_pred),
            "precision": precision_score(y_true, y_pred, zero_division=0),
            "recall": recall_score(y_true, y_pred, zero_division=0),
            "f1": f1_score(y_true, y_pred, zero_division=0),
            "roc_auc": roc_auc_score(y_true, y_proba),
            "confusion_matrix": confusion_matrix(y_true, y_pred),
        }

    return {
        "train": _metrics(y_train, y_pred_train, y_proba_train),
        "test": _metrics(y_test, y_pred_test, y_proba_test),
    }


def save_model(model, scaler, path: Path | None = None):
    """Save model and scaler to models/logreg.pkl."""
    if path is None:
        path = Path(__file__).resolve().parent.parent / "models" / "logreg.pkl"
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "scaler": scaler}, path)


def load_saved_model(path: Path | None = None):
    """Load model and scaler from models/logreg.pkl."""
    if path is None:
        path = Path(__file__).resolve().parent.parent / "models" / "logreg.pkl"
    data = joblib.load(path)
    return data["model"], data["scaler"]


if __name__ == "__main__":
    model, scaler = train_model()
    save_model(model, scaler)
    metrics = evaluate_model()
    print("Model saved to models/logreg.pkl")
    print("Metrics:", metrics)
