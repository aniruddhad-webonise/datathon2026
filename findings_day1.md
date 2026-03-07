# Day 1 Findings — Morphology Story

## Dataset overview

- **569 samples** (357 benign, 212 malignant)
- **30 features** from FNA images of breast mass cell nuclei
- **No missing values**
- **Known anomaly:** ID 855133 has mean values duplicated in worst fields (logged, not modified)

---

## Morphology story: What differs between benign and malignant?

**Malignant tumors tend to have larger, more irregular cell nuclei than benign tumors.**

### Size-related features

- **radius_worst**, **area_worst**, **perimeter_worst** — Malignant cases show higher values. The "worst" (mean of three largest per image) captures the most extreme nuclei and separates classes well.
- **radius_mean**, **area_mean**, **perimeter_mean** — Same pattern; malignant nuclei are larger on average.

### Shape irregularity

- **concavity_worst**, **concave_points_worst** — Malignant nuclei have more pronounced concave portions of the contour. Concavity = severity of concave portions; concave points = number of concave portions.
- **concavity_mean**, **concave_points_mean** — Same trend; malignant nuclei are more irregular.

### Top discriminative features (from SHAP)

1. texture_worst
2. radius_se
3. concave_points_mean
4. symmetry_worst
5. radius_worst

---

## Implications for screening and risk mitigation

- **Monitor size and irregularity** — Features that capture nucleus size and contour irregularity are strong predictors.
- **"Worst" features matter** — The largest nuclei in an image carry discriminative signal; mean values alone may miss it.
- **Interpretable signals** — Morphology patterns are visible and interpretable, supporting explainable decision support.
