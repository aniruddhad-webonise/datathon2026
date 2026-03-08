"""
Generate synthetic patient remarks for the WDBC dataset.

Follows docs/synthetic_patient_remarks_generation_guide.md.
Output: wdbc.dataAndRemarks (original data + patient_remark column)
        wdbc.remarks_audit.csv (audit columns for debugging)
"""

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Add project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_loader import load_data, COLUMNS

RANDOM_STATE = 42
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Feature groups for latent scores
SIZE_FEATURES = ["radius_worst", "area_worst", "perimeter_worst"]
IRREGULARITY_FEATURES = ["concavity_worst", "concave_points_worst", "fractal_dimension_worst"]
TEXTURE_FEATURES = ["texture_mean", "compactness_worst", "symmetry_worst"]

# Slot libraries
SIDES = ["left", "right"]
# Used in "near the {location}" templates - avoid "near my X" to prevent "near the near my X"
LOCATIONS = [
    "upper outer part",
    "nipple",
    "armpit",
    "outer side",
]

# Warning sign modifiers (added sparingly)
WARNING_SIGNS = [
    " The skin around it seems slightly pulled.",
    " I noticed some dimpling.",
    " There is slight swelling under my arm.",
]

# Templates by (size_bucket, irregularity_bucket) - H=high, L=low, M=medium
# Map (size, irreg) to template group; "amb" = ambiguous
TEMPLATES = {
    ("high", "high"): [
        "I noticed a firm lump in my {side} breast that feels uneven and has not gone away for a few weeks.",
        "There is a hard area near the {location} of my {side} breast that feels irregular compared with the surrounding tissue.",
        "I found a lump in my {side} breast that feels firm and different from before.",
    ],
    ("high", "medium"): [
        "I noticed a larger lump in my {side} breast that feels rounded but unusual.",
        "There is a noticeable firm swelling in my {side} breast that feels smooth but different from before.",
    ],
    ("high", "low"): [
        "I noticed a larger lump in my {side} breast that feels rounded but unusual.",
        "There is a noticeable swelling in my {side} breast that feels smooth.",
    ],
    ("medium", "high"): [
        "I felt an area in my {side} breast that seems uneven and different from the tissue around it.",
        "There is a spot near the {location} of my {side} breast that feels unusual and a bit irregular.",
    ],
    ("medium", "medium"): [
        "I found a lump-like area in my {side} breast that feels a bit firm.",
        "There has been some mild discomfort and an unusual area in my {side} breast.",
    ],
    ("medium", "low"): [
        "I have some tenderness in my {side} breast and noticed a rounded lump-like area.",
        "My {side} breast has felt a little sore, and I noticed a subtle smooth area.",
    ],
    ("low", "high"): [
        "I felt a small area in my {side} breast that seems uneven and different from the tissue around it.",
        "There is a small spot near the {location} of my {side} breast that feels unusual and a bit irregular.",
    ],
    ("low", "medium"): [
        "I found a small lump in my {side} breast that feels a bit firm.",
        "There is a small unusual area in my {side} breast that I noticed recently.",
    ],
    ("low", "low"): [
        "I have some tenderness in my {side} breast and noticed a small rounded lump-like area.",
        "My {side} breast has felt a little sore, and I noticed a subtle smooth area that feels different.",
    ],
}

# Ambiguous templates (used when family is ambiguous)
AMBIGUOUS_TEMPLATES = [
    "I found a small lump in my {side} breast that feels a bit firm, but I'm not sure if it has changed.",
    "There has been some mild soreness and a small area that feels unusual in my {side} breast.",
    "I noticed a firm area near the {location} of my {side} breast, but it is hard to tell whether it is different from before.",
]


def compute_buckets(df: pd.DataFrame) -> pd.DataFrame:
    """Compute size, irregularity, texture scores and assign low/medium/high buckets."""
    out = df.copy()

    # Z-score average for each group, then percentile rank
    for name, feats in [
        ("size", SIZE_FEATURES),
        ("irregularity", IRREGULARITY_FEATURES),
        ("texture", TEXTURE_FEATURES),
    ]:
        score = df[feats].mean(axis=1)
        # Use quantiles: bottom 33% = low, middle 34% = medium, top 33% = high
        q33 = score.quantile(0.33)
        q67 = score.quantile(0.67)
        bucket = pd.Series("medium", index=df.index)
        bucket[score <= q33] = "low"
        bucket[score > q67] = "high"
        out[f"{name}_bucket"] = bucket

    return out


def choose_family(row: pd.Series, rng: np.random.Generator) -> str:
    """Choose remark family: malignant_leaning, benign_leaning, or ambiguous."""
    diag = row["diagnosis"]
    irreg = row["irregularity_bucket"]
    size = row["size_bucket"]

    # Base probabilities by diagnosis
    if diag == "M":
        probs = {"malignant_leaning": 0.60, "ambiguous": 0.25, "benign_leaning": 0.15}
    else:
        probs = {"benign_leaning": 0.60, "ambiguous": 0.25, "malignant_leaning": 0.15}

    # Nudge: high irregularity -> more malignant-leaning
    if irreg == "high":
        probs["malignant_leaning"] += 0.10
        probs["benign_leaning"] = max(0, probs["benign_leaning"] - 0.05)
        probs["ambiguous"] = max(0, probs["ambiguous"] - 0.05)
    elif irreg == "low" and size == "low":
        probs["benign_leaning"] += 0.05
        probs["malignant_leaning"] = max(0, probs["malignant_leaning"] - 0.05)

    # Normalize
    total = sum(probs.values())
    probs = {k: v / total for k, v in probs.items()}

    choices = list(probs.keys())
    weights = [probs[c] for c in choices]
    return rng.choice(choices, p=weights)


def get_template_group(row: pd.Series, family: str) -> list[str]:
    """Get template list for this row based on size/irregularity buckets and family."""
    if family == "ambiguous":
        return AMBIGUOUS_TEMPLATES

    key = (row["size_bucket"], row["irregularity_bucket"])
    return TEMPLATES.get(key, TEMPLATES[("medium", "medium")])


def render_template(template: str, rng: np.random.Generator) -> str:
    """Fill template slots. Only use placeholders that exist in template."""
    placeholders = re.findall(r"\{(\w+)\}", template)
    slots = {}
    if "side" in placeholders:
        slots["side"] = rng.choice(SIDES)
    if "location" in placeholders:
        slots["location"] = rng.choice(LOCATIONS)
    return template.format(**slots)


def should_add_warning_sign(family: str, rng: np.random.Generator) -> bool:
    """Decide whether to add a warning sign modifier."""
    if family == "malignant_leaning":
        return rng.random() < 0.28
    if family == "ambiguous":
        return rng.random() < 0.15
    if family == "benign_leaning":
        return rng.random() < 0.08
    return False


def generate_remark(row: pd.Series, family: str, rng: np.random.Generator) -> str:
    """Generate one synthetic patient remark."""
    templates = get_template_group(row, family)
    template = rng.choice(templates)
    remark = render_template(template, rng)

    if should_add_warning_sign(family, rng):
        remark += rng.choice(WARNING_SIGNS)

    return remark.strip()


def main():
    rng = np.random.default_rng(RANDOM_STATE)

    # Load raw data (M/B for diagnosis, needed for family assignment)
    df = load_data(encode_diagnosis=False)

    # Compute buckets
    df = compute_buckets(df)

    # Generate remarks
    remarks = []
    audit_rows = []

    for idx, row in df.iterrows():
        family = choose_family(row, rng)
        remark = generate_remark(row, family, rng)
        remarks.append(remark)
        audit_rows.append({
            "id": row["id"],
            "diagnosis": row["diagnosis"],
            "remark_family": family,
            "size_bucket": row["size_bucket"],
            "irregularity_bucket": row["irregularity_bucket"],
            "texture_bucket": row["texture_bucket"],
        })

    df["patient_remark"] = remarks

    # Drop bucket columns before saving main file (keep only original + patient_remark)
    cols_to_save = COLUMNS + ["patient_remark"]
    df_out = df[cols_to_save]

    # Save wdbc.dataAndRemarks (CSV with proper quoting for remarks)
    output_path = DATA_DIR / "wdbc.dataAndRemarks"
    df_out.to_csv(output_path, index=False, quoting=1)  # QUOTE_MINIMAL
    print(f"Saved {output_path} with {len(df_out)} rows")

    # Save audit file
    audit_path = DATA_DIR / "wdbc.remarks_audit.csv"
    pd.DataFrame(audit_rows).to_csv(audit_path, index=False)
    print(f"Saved {audit_path}")

    # Sample for manual review
    sample_idx = rng.choice(len(df), size=min(30, len(df)), replace=False)
    print("\n--- Sample for manual review (first 5) ---")
    for i in sample_idx[:5]:
        print(f"ID {df.iloc[i]['id']} ({df.iloc[i]['diagnosis']}): {remarks[i]}")


if __name__ == "__main__":
    main()
