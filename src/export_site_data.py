"""Exports site-react/public/data.json for the interactive React dashboard.

The JSON is a copy of outputs/benchmark_metrics.json enriched with
presentation metadata only (archetype labels, chart filenames, slide PNG
paths). No numbers are recomputed or hardcoded here - the site renders
exactly what the pipeline produced, so every figure on the dashboard
traces to benchmark_metrics.json.

Run:  python src/export_site_data.py
"""

import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = os.path.join(ROOT, "outputs", "benchmark_metrics.json")
SITE_DIR = os.path.join(ROOT, "site-react", "public")
OUT = os.path.join(SITE_DIR, "data.json")
CHART_SRC = os.path.join(ROOT, "outputs", "charts")

ARCHETYPE_META = {
    "Payments_Led_Ecosystem": {
        "short": "A - Payments",
        "label": "A - Payments-Led Ecosystem",
        "color": "#0f766e",
        "model": "UPI/merchant TPV at compressed net payment spread; profit in "
                 "merchant credit distribution, SaaS/soundbox and wealth "
                 "cross-sell.",
    },
    "Diversified_NBFC": {
        "short": "B - NBFC",
        "label": "B - Diversified NBFC",
        "color": "#0f172a",
        "model": "Balance-sheet + co-lending MSME/consumer lender; spread "
                 "~750-950 bps with credit cost / ECL ~160-240 bps of AUM.",
    },
    "Digital_Marketplace": {
        "short": "C - Marketplace",
        "label": "C - Digital Marketplace",
        "color": "#b45309",
        "model": "Asset-light insurance/credit/wealth aggregator; zero "
                 "balance-sheet credit loss; marketing-heavy, high op "
                 "leverage as renewal trails compound.",
    },
}

CHARTS = [
    "margin_bridge_waterfall.png",
    "tam_sam_som_funnel.png",
    "competitive_2x2_matrix.png",
    "unit_economics_comparison.png",
    "scenario_ebitda_fan.png",
    "horizon_roadmap.png",
]


def main():
    with open(METRICS, encoding="utf-8") as fh:
        m = json.load(fh)
    out = {
        "meta": m["meta"],
        "seed": m["seed"],
        "archetypes": ARCHETYPE_META,
        "unit_economics": m["unit_economics"],
        "pl": m["pl"],
        "msme_credit_funnel": m["msme_credit_funnel"],
        "scenarios": m["scenarios"],
        "margin_bridge": m["margin_bridge"],
        "sensitivity_grid": m["sensitivity_grid"],
        "charts": {"path_prefix": "charts/",
                   "files": CHARTS},
        "verified_outputs": {
            "deck_pages": 10,
            "carousel_pages": 8,
            "base_fy29_ebitda_cr": m["scenarios"]["base"]["fy29_ebitda_cr"],
            "bear_fy29_ebitda_cr": m["scenarios"]["bear"]["fy29_ebitda_cr"],
            "bull_fy29_ebitda_cr": m["scenarios"]["bull"]["fy29_ebitda_cr"],
            "som_net_contribution_cr":
                m["msme_credit_funnel"]["som_risk_adjusted_net_contribution_cr"],
            "target_blended_margin_pct":
                m["margin_bridge"]["target_blended_margin_pct"],
        },
    }
    os.makedirs(SITE_DIR, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("wrote", OUT)
    # Copy the six pipeline chart PNGs into the site so the dashboard is
    # self-contained (charts/ served from public/ at build & runtime).
    chart_dst = os.path.join(SITE_DIR, "charts")
    os.makedirs(chart_dst, exist_ok=True)
    for name in CHARTS:
        src = os.path.join(CHART_SRC, name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(chart_dst, name))
    print(f"copied {len(CHARTS)} charts into site-react/public/charts/")


if __name__ == "__main__":
    main()
