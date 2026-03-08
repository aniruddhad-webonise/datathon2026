#!/usr/bin/env python3
"""
Verify Layer 1 on synthetic remarks: 20 malignant + 10 benign.

Runs extraction + priority on sampled remarks and outputs an HTML report.
No follow-up; single-pass only.
"""

import sys
from pathlib import Path

import pandas as pd

# Add project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.patient_ingestion import process_remark

RANDOM_STATE = 42
N_MALIGNANT = 20
N_BENIGN = 10
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "wdbc.dataAndRemarks"
OUTPUT_HTML = Path(__file__).resolve().parent.parent / "reports" / "layer1_verification.html"


def main():
    print("Loading data...")
    df = pd.read_csv(DATA_PATH)
    df_m = df[df["diagnosis"] == "M"].sample(n=N_MALIGNANT, random_state=RANDOM_STATE)
    df_b = df[df["diagnosis"] == "B"].sample(n=N_BENIGN, random_state=RANDOM_STATE)
    sample = pd.concat([df_m, df_b], ignore_index=True)
    total = len(sample)
    print(f"Sampled {N_MALIGNANT} malignant + {N_BENIGN} benign = {total} remarks")
    print("-" * 50)

    results = []
    for idx, (_, row) in enumerate(sample.iterrows(), start=1):
        remark = row["patient_remark"]
        diag = row["diagnosis"]
        print(f"[{idx}/{total}] ID {row['id']} ({diag}) ... ", end="", flush=True)
        try:
            handoff = process_remark(remark)
            print(f"→ {handoff['priority_bucket']}", flush=True)
            results.append({
                "id": row["id"],
                "diagnosis": diag,
                "remark": remark[:120] + "…" if len(remark) > 120 else remark,
                "remark_full": remark,
                "priority_bucket": handoff["priority_bucket"],
                "reasoning": " | ".join(handoff["reasoning_summary"][:3]),
                "lump_present": handoff.get("extracted_symptoms", {}).get("lump_present", "—"),
                "firmness": handoff.get("extracted_symptoms", {}).get("firmness", "—"),
                "error": None,
            })
        except Exception as e:
            print(f"ERROR: {e}", flush=True)
            results.append({
                "id": row["id"],
                "diagnosis": diag,
                "remark": remark[:120] + "…" if len(remark) > 120 else remark,
                "remark_full": remark,
                "priority_bucket": "ERROR",
                "reasoning": "",
                "lump_present": "—",
                "firmness": "—",
                "error": str(e),
            })

    print("-" * 50)
    print("Building HTML report...")
    # Build HTML report
    OUTPUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html = build_html_report(results)
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"Done. Saved {OUTPUT_HTML}")
    print(f"  Malignant: {N_MALIGNANT} | Benign: {N_BENIGN} | Total: {len(results)}")


def build_html_report(results: list[dict]) -> str:
    bucket_colors = {
        "P0_not_applicable": "#888",
        "P1_highest_review_priority": "#c0392b",
        "P2_expedited_review_priority": "#e67e22",
        "P3_routine_review_priority": "#27ae60",
        "ERROR": "#e74c3c",
    }

    rows = []
    for r in results:
        color = bucket_colors.get(r["priority_bucket"], "#333")
        diag_badge = '<span style="background:#c0392b;color:#fff;padding:2px 6px;border-radius:4px;">M</span>' if r["diagnosis"] == "M" else '<span style="background:#27ae60;color:#fff;padding:2px 6px;border-radius:4px;">B</span>'
        rows.append(f"""
        <tr>
            <td>{r['id']}</td>
            <td>{diag_badge}</td>
            <td style="max-width:280px;font-size:0.9em;">{_escape(r['remark'])}</td>
            <td style="background:{color}22;color:{color};font-weight:600;">{r['priority_bucket'].replace('_', ' ')}</td>
            <td>{r['lump_present']}</td>
            <td>{r['firmness']}</td>
            <td style="max-width:220px;font-size:0.85em;">{_escape(r['reasoning'])}</td>
            <td>{_escape(r['error']) if r['error'] else '—'}</td>
        </tr>""")

    # Summary stats
    df_r = pd.DataFrame(results)
    bucket_counts = df_r["priority_bucket"].value_counts()
    by_diag = df_r.groupby("diagnosis")["priority_bucket"].value_counts().unstack(fill_value=0)

    def safe_count(diag: str, bucket: str) -> int:
        try:
            if diag in by_diag.index and bucket in by_diag.columns:
                return int(by_diag.loc[diag, bucket])
        except Exception:
            pass
        return 0

    summary_rows = []
    for bucket in ["P1_highest_review_priority", "P2_expedited_review_priority", "P3_routine_review_priority", "P0_not_applicable", "ERROR"]:
        if bucket in bucket_counts.index:
            m_count = safe_count("M", bucket)
            b_count = safe_count("B", bucket)
            summary_rows.append(f"<tr><td>{bucket.replace('_', ' ')}</td><td>{bucket_counts[bucket]}</td><td>{m_count}</td><td>{b_count}</td></tr>")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Layer 1 Verification Report</title>
    <style>
        body {{ font-family: system-ui, sans-serif; margin: 2rem; background: #1a1a1a; color: #e0e0e0; }}
        h1 {{ color: #fff; }}
        h2 {{ color: #bdc3c7; margin-top: 2rem; }}
        table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
        th, td {{ border: 1px solid #444; padding: 8px 12px; text-align: left; }}
        th {{ background: #2c3e50; color: #ecf0f1; }}
        tr:nth-child(even) {{ background: #252525; }}
        tr:hover {{ background: #333; }}
        .summary {{ max-width: 400px; }}
        .meta {{ color: #95a5a6; font-size: 0.9em; margin-bottom: 1rem; }}
    </style>
</head>
<body>
    <h1>Layer 1 Verification Report</h1>
    <p class="meta">20 malignant + 10 benign synthetic remarks | Single-pass (no follow-up)</p>

    <h2>Summary</h2>
    <table class="summary">
        <thead><tr><th>Priority bucket</th><th>Total</th><th>Malignant (M)</th><th>Benign (B)</th></tr></thead>
        <tbody>
            {''.join(summary_rows)}
        </tbody>
    </table>

    <h2>Results</h2>
    <table>
        <thead>
            <tr>
                <th>ID</th>
                <th>Diag</th>
                <th>Remark</th>
                <th>Priority</th>
                <th>lump</th>
                <th>firmness</th>
                <th>Reasoning</th>
                <th>Error</th>
            </tr>
        </thead>
        <tbody>
            {''.join(rows)}
        </tbody>
    </table>
</body>
</html>"""


def _escape(s: str) -> str:
    if s is None or (isinstance(s, float) and pd.isna(s)):
        return "—"
    s = str(s)
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


if __name__ == "__main__":
    main()
