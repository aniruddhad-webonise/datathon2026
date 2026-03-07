"""Generate EDA plots and save to assets/plots/."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from src.data_loader import load_data

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "plots"
DEMARCATION_FEATURES = ["radius_worst", "concavity_worst", "concave_points_worst", "area_worst"]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = load_data(drop_id=True)

    # Class distribution
    counts = df["diagnosis"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(["Benign", "Malignant"], [counts.get(0, 0), counts.get(1, 0)], color=["#2ecc71", "#e74c3c"])
    ax.set_ylabel("Count")
    ax.set_title("Class Distribution")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "class_distribution.png", dpi=150)
    plt.close()
    print(f"Saved class_distribution.png")

    # Correlation heatmap
    corr = df.drop(columns=["diagnosis"]).corr()
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(corr, cmap="RdBu_r", center=0, ax=ax, square=True)
    ax.set_title("Feature Correlation Heatmap")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "correlation_heatmap.png", dpi=150)
    plt.close()
    print(f"Saved correlation_heatmap.png")

    # Demarcation charts
    df_plot = df.copy()
    df_plot["Diagnosis"] = df_plot["diagnosis"].map({0: "Benign", 1: "Malignant"})

    for feat in DEMARCATION_FEATURES:
        fig, ax = plt.subplots(figsize=(6, 4))
        df_plot.boxplot(column=feat, by="Diagnosis", ax=ax)
        ax.set_title(f"{feat} by diagnosis")
        ax.set_xlabel("Diagnosis")
        plt.suptitle("")
        fig.tight_layout()
        safe_name = feat.replace("_", "-")
        fig.savefig(OUTPUT_DIR / f"demarcation_{safe_name}.png", dpi=150)
        plt.close()
        print(f"Saved demarcation_{safe_name}.png")

    print(f"\nAll plots saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
