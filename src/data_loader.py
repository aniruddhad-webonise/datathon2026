"""Load and validate the Wisconsin Diagnostic Breast Cancer (WDBC) dataset."""

from pathlib import Path

import pandas as pd

COLUMNS = [
    "id",
    "diagnosis",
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


def get_data_path() -> Path:
    """Return path to wdbc.data file."""
    return Path(__file__).resolve().parent.parent / "data" / "wdbc.data"


def load_data(encode_diagnosis: bool = True, drop_id: bool = False) -> pd.DataFrame:
    """
    Load the WDBC dataset.

    Args:
        encode_diagnosis: If True, map M->1, B->0.
        drop_id: If True, drop the id column (for modeling).

    Returns:
        DataFrame with shape (569, 32) or (569, 31) if drop_id.
    """
    path = get_data_path()
    df = pd.read_csv(path, header=None, names=COLUMNS)

    if encode_diagnosis:
        df["diagnosis"] = df["diagnosis"].map({"M": 1, "B": 0})

    if drop_id:
        df = df.drop(columns=["id"])

    return df


def validate_data(df: pd.DataFrame) -> dict:
    """
    Run validation checks. Log findings, do not modify data unless critical.

    Returns:
        Dict with validation results and any anomalies found.
    """
    results = {
        "shape": df.shape,
        "missing_count": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "anomalies": [],
    }

    # Check for known anomaly: ID 855133 (mean values duplicated in worst fields)
    if "id" in df.columns:
        anomaly_row = df[df["id"] == 855133]
        if not anomaly_row.empty:
            row = anomaly_row.iloc[0]
            if row["radius_mean"] == row["radius_worst"]:
                results["anomalies"].append(
                    "ID 855133: mean values duplicated in worst fields"
                )

    return results
