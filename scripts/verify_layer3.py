#!/usr/bin/env python3
"""
Verify Layer 3 recommendation mapper with fixed inputs.

Runs scenario tests from LAYER3_IMPLEMENTATION_GUIDE Phase 6.1.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.diagnostic_recommendation import recommend


def main():
    errors = []

    # 1. P0 → not applicable
    r = recommend("P0_not_applicable", 0.9)
    if not r.get("not_applicable"):
        errors.append("P0 should return not_applicable=True")
    else:
        print("1. P0 → not applicable ✓")

    # 2. P1 + prob 0.85 → R1 or R4
    r = recommend("P1_highest_review_priority", 0.85)
    if r["recommendation_code"] not in ("R1", "R4"):
        errors.append(f"P1+0.85 expected R1 or R4, got {r['recommendation_code']}")
    else:
        print("2. P1 + prob 0.85 → R1 or R4 ✓")

    # 3. P1 + prob 0.60 → R2 or R3
    r = recommend("P1_highest_review_priority", 0.60)
    if r["recommendation_code"] not in ("R2", "R3"):
        errors.append(f"P1+0.60 expected R2 or R3, got {r['recommendation_code']}")
    else:
        print("3. P1 + prob 0.60 → R2 or R3 ✓")

    # 4. P3 + prob 0.20 → R6
    r = recommend("P3_routine_review_priority", 0.20)
    if r["recommendation_code"] != "R6":
        errors.append(f"P3+0.20 expected R6, got {r['recommendation_code']}")
    else:
        print("4. P3 + prob 0.20 → R6 ✓")

    # 5. P3 + prob 0.85 → R1 (morphology overrides low priority)
    r = recommend("P3_routine_review_priority", 0.85)
    if r["recommendation_code"] != "R1":
        errors.append(f"P3+0.85 expected R1, got {r['recommendation_code']}")
    else:
        print("5. P3 + prob 0.85 → R1 ✓")

    # 6. Missing priority (None) + prob 0.50 → valid recommendation
    r = recommend(None, 0.50)
    if r.get("not_applicable") or r["recommendation_code"] is None:
        errors.append("None+0.50 should return valid recommendation")
    else:
        print("6. No Layer 1 mode + prob 0.50 → valid recommendation ✓")

    # 7. Age affects R2 vs R3: P1 + prob 0.60, age 25 → R2; age 45 → R3
    r_young = recommend("P1_highest_review_priority", 0.60, age=25)
    r_older = recommend("P1_highest_review_priority", 0.60, age=45)
    if r_young["recommendation_code"] != "R2":
        errors.append(f"P1+0.60+age25 expected R2, got {r_young['recommendation_code']}")
    elif r_older["recommendation_code"] != "R3":
        errors.append(f"P1+0.60+age45 expected R3, got {r_older['recommendation_code']}")
    else:
        print("7. Age affects R2 vs R3 ✓")

    # 8. Prior imaging + concerning morphology → R5
    r = recommend("P1_highest_review_priority", 0.65, prior_imaging_status="mammography_completed")
    if r["recommendation_code"] != "R5":
        errors.append(f"Prior mammography + prob 0.65 expected R5, got {r['recommendation_code']}")
    else:
        print("8. Prior imaging + concerning morphology → R5 ✓")

    # 9. FNA + discordant (P1 + low prob) → R5
    r = recommend("P1_highest_review_priority", 0.30, prior_biopsy_status="fna_performed")
    if r["recommendation_code"] != "R5":
        errors.append(f"FNA + P1+0.30 (discordant) expected R5, got {r['recommendation_code']}")
    else:
        print("9. FNA + discordant evidence → R5 ✓")

    if errors:
        print("\nFAILED:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    print("\nAll scenarios passed.")


if __name__ == "__main__":
    main()
