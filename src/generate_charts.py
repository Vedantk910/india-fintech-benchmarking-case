"""Renders the six publication-grade charts (300 DPI PNG) from
outputs/benchmark_metrics.json. Editorial finance palette: warm paper
#f7f6f2, slate #0f172a, teal #0f766e, amber #b45309, muted neutrals.
Direct value labels, exact-basis subtitles, no overlapping labels.

Run:  python src/generate_charts.py
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METRICS = os.path.join(ROOT, "outputs", "benchmark_metrics.json")
CHARTS = os.path.join(ROOT, "outputs", "charts")

PAPER = "#f7f6f2"
SLATE = "#0f172a"
TEAL = "#0f766e"
AMBER = "#b45309"
GRAY = "#8a94a6"
LIGHT = "#e7e5df"
FONT = "DejaVu Sans"


def style_ax(ax, title, subtitle):
    ax.set_facecolor(PAPER)
    fig = ax.get_figure()
    fig.patch.set_facecolor(PAPER)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(LIGHT)
    ax.spines["bottom"].set_color(LIGHT)
    ax.tick_params(colors=GRAY, labelsize=8)
    ax.yaxis.label.set_color(GRAY)
    ax.xaxis.label.set_color(GRAY)
    ax.grid(axis="y", color=LIGHT, linewidth=0.8)
    ax.set_axisbelow(True)
    fig.text(0.09, 0.945, title, fontsize=13, fontweight="bold",
             color=SLATE, family=FONT, ha="left")
    fig.text(0.09, 0.90, subtitle, fontsize=8, color=GRAY,
             family=FONT, ha="left", style="italic")
    ax.set_position([0.09, 0.12, 0.84, 0.72])


def save(fig, name):
    path = os.path.join(CHARTS, name)
    fig.savefig(path, dpi=300, facecolor=PAPER)
    plt.close(fig)
    print("wrote", path)


def waterfall(m):
    bridge = m["margin_bridge"]
    labels = ["Payments\nbaseline", "+ SaaS &\nsoundbox", "+ MSME\nco-lending",
              "+ Wealth\ntrail", "- Provisions\n& collection ops"]
    series = bridge["series_pct"]
    fig, ax = plt.subplots(figsize=(7, 4.4))
    for i in range(1, len(labels)):
        base = series[i - 1]
        lift = series[i] - base
        color = TEAL if lift >= 0 else AMBER
        ax.bar(i, lift, 0.5, bottom=base, color=color, edgecolor="none")
        ax.text(i, series[i] + 0.9, f"{lift:+.0f}pt",
                ha="center", fontsize=8, color=SLATE, fontweight="bold")
        ax.plot([i - 0.3, i - 0.5], [base] * 2, color=GRAY,
                linewidth=0.8, linestyle="--")
    ax.bar(0, series[0], 0.6, color=SLATE)
    ax.text(0, series[0] + 0.9, f"{series[0]:.0f}%", ha="center",
            fontsize=9, color=SLATE, fontweight="bold")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=7.5, color=SLATE, linespacing=1.1)
    ax.set_ylim(30, bridge["target_blended_margin_pct"] + 8)
    ax.set_ylabel("Blended contribution margin %")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.axhline(bridge["target_blended_margin_pct"], color=TEAL,
               linewidth=1, linestyle=":")
    ax.text(0.15, bridge["target_blended_margin_pct"] - 0.9,
            f"Target {bridge['target_blended_margin_pct']:.0f}%",
            fontsize=8, color=TEAL, fontweight="bold", ha="left")
    style_ax(ax, "Cross-Sell Margin Bridge - Payments Baseline to Target",
             "Contribution margin % of blended revenue; steps are point lifts. "
             "Source: benchmark_metrics.json margin_bridge.")
    save(fig, "margin_bridge_waterfall.png")


def funnel(m):
    f = m["msme_credit_funnel"]
    fig, ax = plt.subplots(figsize=(7, 4.4))
    ax.set_facecolor(PAPER)
    ax.axis("off")
    items = [
        ("TAM", "TAM - digitally reachable MSMEs", f["tam_disbursement_pool_cr"]),
        ("SAM", "SAM - serviceable & credit-eligible",
         f["sam_disbursement_pool_cr"]),
        ("SOM", "3-yr SOM - target share of serviceable",
         f["som_disbursement_pool_cr"]),
    ]
    ymax = items[0][2]
    tops = [1.82, 0.94, 0.06]
    bar_h = 0.78
    colors = [SLATE, TEAL, AMBER]
    for i, (tag, lab, v) in enumerate(items):
        w = max(v / ymax, 0.52)
        left = (1 - w) / 2
        ax.add_patch(FancyBboxPatch((left, tops[i]), w, bar_h,
                                    boxstyle="round,pad=0.015",
                                    facecolor=colors[i], edgecolor="none",
                                    alpha=0.95))
        ax.text(0.5, tops[i] + bar_h * 0.62, f"{v:,.0f} Cr", ha="center",
                fontsize=13, color="white", fontweight="bold")
        ax.text(0.5, tops[i] + bar_h * 0.28, lab, ha="center", fontsize=8.5,
                color="white")
        if i < 2:
            ax.text(0.99, tops[i] + bar_h / 2,
                    f"{items[i + 1][2] / v * 100:.1f}%",
                    ha="right", fontsize=10, color=AMBER, fontweight="bold",
                    va="center")
    ax.set_xlim(0, 1.15)
    ax.set_ylim(-0.05, 2.98)
    ax.text(0.0, 2.90, "TAM - SAM - SOM Disbursement Pools (INR Cr, annual)",
            fontsize=12, fontweight="bold", color=SLATE)
    ax.text(0.0, 2.72,
            f"150 bps take -> 3-yr SOM revenue pool {f['som_revenue_pool_cr']:,.1f} Cr; "
            f"net {f['som_risk_adjusted_net_contribution_cr']:,.1f} Cr "
            f"after {f['expected_credit_loss_share_pct']:.0f}% ECL & "
            f"{f['ops_cost_share_pct']:.0f}% ops.",
            fontsize=8, color=GRAY, style="italic")
    save(fig, "tam_sam_som_funnel.png")


def matrix(m):
    ue = m["unit_economics"]
    fig, ax = plt.subplots(figsize=(7, 4.6))
    style_ax(ax, "Distribution Moat vs Risk-Adjusted Yield",
             "x = blended CAC per customer (INR, log; left = stronger low-CAC "
             "moat); y = risk-adjusted net spread (bps); FY26.")
    colors = {"Payments_Led_Ecosystem": TEAL,
              "Diversified_NBFC": SLATE,
              "Digital_Marketplace": AMBER}
    short = {"Payments_Led_Ecosystem": "A - Payments\nEcosystem",
             "Diversified_NBFC": "B - Diversified\nNBFC",
             "Digital_Marketplace": "C - Digital\nMarketplace"}
    for key in short:
        d = ue[key]
        x, y = d["blended_cac_inr"], d["risk_adjusted_net_spread_bps"]
        ax.scatter(x, y, s=300, color=colors[key], zorder=3,
                   edgecolor="white", linewidth=1.5)
        ax.text(x, y + 62, short[key], ha="center", va="bottom",
                fontsize=8, color=SLATE, fontweight="bold")
        ax.text(x, y - 62, f"{y:.0f} bps", ha="center", va="top",
                fontsize=8, color=colors[key], fontweight="bold")
    ax.set_xscale("log")
    ax.set_xlabel("Blended CAC per customer (INR, log) - low-CAC moat to the left")
    ax.set_ylabel("Risk-adjusted net spread (bps)")
    ax.set_xlim(80, 12000)
    ax.set_ylim(-30, 920)
    ax.axhline(0, color=LIGHT)
    save(fig, "competitive_2x2_matrix.png")


def unit_econ(m):
    ue = m["unit_economics"]
    import numpy as np
    # Explicit order (metrics JSON is sorted alphabetically by key)
    cats = ["Payments_Led_Ecosystem", "Diversified_NBFC", "Digital_Marketplace"]
    short = ["A - Payments", "B - NBFC", "C - Marketplace"]
    x = np.arange(3)
    w = 0.26
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.6))
    colors = [TEAL, SLATE, AMBER]
    # 1: contribution margin FY26
    ax = axes[0]
    vals = [m["pl"][c]["contribution_margin_pct"][2] for c in cats]
    b = ax.bar(x, vals, w * 3, color=colors)
    for i, v in enumerate(vals):
        ax.text(i, v + max(vals) * 0.02, f"{v:.1f}%", ha="center",
                fontsize=9, fontweight="bold", color=SLATE)
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=8)
    ax.set_ylabel("FY26 contribution margin %")
    ax.set_title("Contribution margin (FY26)", fontsize=9, color=SLATE)
    ax.set_ylim(0, max(vals) * 1.25)
    # 2: LTV/CAC
    ax = axes[1]
    vals = [ue[c]["ltv_to_cac"] for c in cats]
    b = ax.bar(x, vals, w * 3, color=colors)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.15, f"{v:.1f}x", ha="center", fontsize=9,
                fontweight="bold", color=SLATE)
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=8)
    ax.set_ylabel("3-yr LTV / CAC multiple")
    ax.set_title("LTV : CAC (3-year)", fontsize=9, color=SLATE)
    ax.set_ylim(0, max(vals) * 1.25)
    # 3: payback
    ax = axes[2]
    vals = [ue[c]["cac_payback_months"] for c in cats]
    b = ax.bar(x, vals, w * 3, color=colors)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.25, f"{v:.1f} mo", ha="center", fontsize=9,
                fontweight="bold", color=SLATE)
    ax.set_xticks(x)
    ax.set_xticklabels(short, fontsize=8)
    ax.set_ylabel("CAC payback (months)")
    ax.set_title("CAC payback period", fontsize=9, color=SLATE)
    ax.set_ylim(0, max(vals) * 1.25)
    for a in axes:
        a.spines["top"].set_visible(False)
        a.spines["right"].set_visible(False)
        a.spines["left"].set_color(LIGHT)
        a.spines["bottom"].set_color(LIGHT)
        a.grid(axis="y", color=LIGHT, linewidth=0.8)
        a.set_axisbelow(True)
        a.tick_params(labelsize=8, colors=GRAY)
    fig.patch.set_facecolor(PAPER)
    for a in axes:
        a.set_facecolor(PAPER)
    fig.suptitle("Normalized FY26 Unit Economics Across the Three Archetypes",
                 fontsize=12, fontweight="bold", color=SLATE, x=0.09,
                 ha="left", y=0.99)
    fig.text(0.09, 0.93,
             "Basis: blended per-customer economics, FY26; LTV is 3-year; "
             "source benchmark_metrics.json unit_economics.",
             fontsize=7.5, color=GRAY, style="italic")
    fig.tight_layout(rect=[0, 0.02, 1, 0.90])
    save(fig, "unit_economics_comparison.png")


def fan(m):
    s = m["scenarios"]
    fig, ax = plt.subplots(figsize=(7, 4.4))
    years = s["base"]["years"]
    x = [0, 1, 2]
    for name, color, ls in (("bear", GRAY, "--"), ("base", TEAL, "-"),
                             ("bull", AMBER, "-")):
        e = s[name]["ebitda_cr"]
        ax.plot(x, e, color=color, linewidth=2 if name == "base" else 1.4,
                linestyle=ls, label=name)
        ax.text(2.18, e[2], f"{e[2]:,.0f} Cr", color=color, fontsize=10,
                fontweight="bold", ha="left", va="center")
    ax.fill_between(x, s["bear"]["ebitda_cr"], s["bull"]["ebitda_cr"],
                    color=TEAL, alpha=0.06)
    ax.set_xticks(x)
    ax.set_xticklabels(years, fontsize=9, color=SLATE)
    ax.set_xlim(-0.05, 2.9)
    ax.set_ylim(0, 1180)
    ax.set_ylabel("Platform EBITDA (INR Cr)")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    style_ax(ax, "Bear / Base / Bull FY27E-FY29E EBITDA Fan",
             "Payments platform scaling MSME co-lending + wealth cross-sell. "
             "INR Cr; source: benchmark_metrics.json scenarios.")
    save(fig, "scenario_ebitda_fan.png")


def roadmap(m):
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.set_facecolor(PAPER)
    fig.patch.set_facecolor(PAPER)
    ax.axis("off")
    fig.text(0.05, 0.95, "3-Horizon Implementation Roadmap",
             fontsize=14, fontweight="bold", color=SLATE)
    fig.text(0.05, 0.895,
             "Retention first → cash-flow underwriting → asset-light "
             "co-lending + wealth. Numbers trace to benchmark_metrics.json.",
             fontsize=8, color=GRAY, style="italic")
    ecl = m["msme_credit_funnel"]["expected_credit_loss_share_pct"]
    tgt = m["margin_bridge"]["target_blended_margin_pct"]
    base = m["margin_bridge"]["baseline_pct"]
    horizons = [
        ("H1  0-6m", "Retention & data depth",
         ["SaaS / soundbox retention",
          "Deepen GST + repay data",
          "Gate: retention + repeats"], SLATE),
        ("H2  6-18m", "MSME cash-flow credit",
         ["WC credit, top merchants",
          "Cash-flow underwriting",
          f"ECL cap {ecl:.0f}% of contrib."], TEAL),
        ("H3  18-36m", "Co-lending + wealth",
         ["Bank co-lending, cap-light",
          "Wealth trail compounds",
          f"Margin {tgt:.0f}% vs {base:.0f}%"], AMBER),
    ]
    xs, w, gap = [0.045, 0.355, 0.665], 0.275, 0.035
    for i, (tag, head, bullets, color) in enumerate(horizons):
        left = xs[i]
        ax.add_patch(FancyBboxPatch((left, 0.10), w, 0.68,
                                    transform=ax.transAxes,
                                    boxstyle="round,pad=0.01",
                                    facecolor=color, edgecolor="none",
                                    alpha=0.95))
        ax.text(left + 0.02, 0.70, tag, color="white", fontsize=12,
                fontweight="bold", family=FONT, transform=ax.transAxes)
        ax.text(left + 0.02, 0.615, head, color="#e7e5df", fontsize=9,
                fontweight="bold", transform=ax.transAxes)
        for j, b in enumerate(bullets):
            ax.text(left + 0.02, 0.505 - j * 0.115, "-  " + b,
                    color="#dfe5ec", fontsize=7, transform=ax.transAxes,
                    family=FONT)
    for i in range(2):
        ax.annotate("", xy=(xs[i + 1] - 0.004, 0.44),
                    xytext=(xs[i] + w + 0.004, 0.44),
                    arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.6),
                    transform=ax.transAxes, annotation_clip=False)
    save(fig, "horizon_roadmap.png")


import numpy as np  # noqa: E402  (used by fan chart)


def main():
    with open(METRICS, encoding="utf-8") as fh:
        m = json.load(fh)
    # add convenience FY26 CM for the unit-economics chart
    for key in m["unit_economics"]:
        m["unit_economics"][key]["contribution_margin_pct_fy26"] = m["pl"][key]["contribution_margin_pct"][2]
    os.makedirs(CHARTS, exist_ok=True)
    waterfall(m)
    funnel(m)
    matrix(m)
    unit_econ(m)
    fan(m)
    roadmap(m)
    print("done: 6 charts")


if __name__ == "__main__":
    main()
