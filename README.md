# India FinTech Benchmarking, CDD & Market-Entry Strategy Case

[![CI](https://github.com/Vedantk910/india-fintech-benchmarking-case/actions/workflows/tests.yml/badge.svg)](https://github.com/Vedantk910/india-fintech-benchmarking-case/actions/workflows/tests.yml)

<p align="center">
  <a href="https://github.com/Vedantk910/india-fintech-benchmarking-case/blob/main/deliverables/BCN_Strategy_Case_Deck.pdf"><img src="https://img.shields.io/static/v1?label=artifact&message=10-slide%2016%3A9%20deck%20%7C%20PDF&color=c98a4b&labelColor=1a1610&style=flat-square" alt="Case deck" /></a>
  <a href="https://github.com/Vedantk910/india-fintech-benchmarking-case/blob/main/deliverables/India_FinTech_Benchmarking_And_Market_Sizing.xlsx"><img src="https://img.shields.io/static/v1?label=model&message=222-formula%20%C2%B7%204-tab%20Excel&color=217346&labelColor=1a1610&style=flat-square&logo=excel&logoColor=white" alt="Excel model" /></a>
  <img src="https://img.shields.io/static/v1?label=SOM&message=%E2%82%B96%2C237%20Cr%20disbursement%20%C2%B7%20%E2%82%B928.1%20Cr%20risk-adj&color=0f766e&labelColor=1a1610&style=flat-square" alt="SOM" />
  <img src="https://img.shields.io/static/v1?label=spreads&message=745%20%C2%B7%20580%20%C2%B7%20215%20bps&color=4c8da5&labelColor=1a1610&style=flat-square" alt="Risk-adjusted spreads" />
  <img src="https://img.shields.io/static/v1?label=tests&message=20%20pytest%20assertions%20%C2%B7%20passing&color=green&labelColor=1a1610&style=flat-square" alt="Tests" />
</p>

**Author:** Vedant Konde — [github.com/Vedantk910](https://github.com/Vedantk910)

A Bain Capability Network (BCN)-style commercial due-diligence, financial
normalization and market-entry strategy case across three Indian digital-finance
archetypes (FY24–FY26). Every figure in the deck, Excel, charts, dashboard and
this README is computed by one deterministic pipeline into
[`outputs/benchmark_metrics.json`](outputs/benchmark_metrics.json) — the single
source of truth. No number anywhere in the repo is hand-typed.

---

## Verified key outcomes (from `outputs/benchmark_metrics.json`)

| Metric | Value | Where computed |
| --- | --- | --- |
| FY29E **base-case** platform EBITDA | **₹ 610 Cr** | `scenarios.base.fy29_ebitda_cr` |
| FY29E bear / bull EBITDA | ₹ 241 Cr / ₹ 1,077 Cr | `scenarios.{bear,bull}.fy29_ebitda_cr` |
| Blended contribution-margin bridge | **38% → 54%** | `margin_bridge` |
| MSME digital-credit TAM | ₹ 7,12,800 Cr (disbursement) | `msme_credit_funnel.tam_disbursement_pool_cr` |
| SAM (serviceable) | ₹ 62,370 Cr | `msme_credit_funnel.sam_disbursement_pool_cr` |
| 3-year SOM (10% share of SAM) | ₹ 6,237 Cr | `msme_credit_funnel.som_disbursement_pool_cr` |
| 3-year SOM revenue pool | ₹ 93.6 Cr (150 bps take) | `msme_credit_funnel.som_revenue_pool_cr` |
| SOM risk-adjusted net contribution | **₹ 28.1 Cr** | `msme_credit_funnel.som_risk_adjusted_net_contribution_cr` |
| Peak LTV/CAC across archetypes | **7.5x** (Payments) | `unit_economics.*.ltv_to_cac` |
| Risk-adjusted net spread (FY26) | A 745 · B 580 · C 215 bps | `unit_economics.*.risk_adjusted_net_spread_bps` |

FY26 normalized contribution margin: A **84.8%**, B **65.0%**, C **67.0%**
(`pl.*.contribution_margin_pct[2]`).

---

## Why India, why this shape

- **Zero-MDR UPI economics.** Merchant discount rates on UPI have been
  driven to ~zero by policy and competition; the payments layer is now a
  low-margin, volume-bound utility. The profit pool migrates to what a
  payments ecosystem sells *on top of* its reach: merchant credit, SaaS/
  hardware subscriptions, and wealth/insurance cross-sell.
- **MSME credit is the biggest pool.** Udyam-registered MSMEs are
  substantially under-banked; GST and repayment data now support
  cash-flow underwriting. That is the "resolution" of this case: a
  digital platform with distribution should monetize that data via
  bank co-lending, staying off its own balance sheet.
- **RBI digital-lending framework (FLDG / FLDG-2025).** The framework
  caps platform exposure and mandates bank co-lending for asset-light
  credit distribution. The roadmap below is structured to remain inside
  those caps: the platform earns an origination + servicing take-rate,
  the bank holds the credit risk.
- **Three archetypes, one truth.** A (payments-led), B (diversified NBFC)
  and C (digital marketplace) are documented, realistic Indian BFSI
  benchmarks — **not** any listed company's BSE/NSE filings. Each carries
  a `[VERIFY_BSE_FILING]` override slot in
  [`data/filings_inputs.json`](data/filings_inputs.json) where live
  audited numbers can be dropped in later.

---

## Architecture

```
data/filings_inputs.json            archetype + driver inputs (seed 42)
        |
        v
src/model_engine.py                 deterministic metric engine
        |                           -> outputs/benchmark_metrics.json
        v
src/build_benchmarking_model.py     4-tab live-formula Excel
        |                           -> deliverables/India_FinTech_..._Sizing.xlsx
        v
src/generate_charts.py              6 publication-grade 300-DPI charts
        |                           -> outputs/charts/*.png
        v
src/build_case_deck.py              10-slide 16:9 deck + 8-slide 4:5 carousel
        |                           -> deliverables/*.pdf, outputs/slides/*.png
        v
src/export_site_data.py            React dashboard data
        |                           -> site-react/public/data.json
        v
src/hash_chain.py                   SHA-256 tamper-evident manifest
                                    -> outputs/hash_chain.json
```

Every stage reads only `benchmark_metrics.json` (or the raw inputs) — none
re-derives a number by hand, so the deck, Excel, charts, site and README can
never disagree.

---

## Quickstart

```powershell
pip install -r requirements.txt
```

Run the pipeline in order:

```powershell
python src/model_engine.py
python src/build_benchmarking_model.py
python src/generate_charts.py
python src/build_case_deck.py
python src/export_site_data.py
python src/hash_chain.py
```

Then gate it:

```powershell
python -m pytest tests/test_pipeline.py -v
```

All tests must pass (100%). The suite asserts byte-stable recompute, schema
completeness, funnel/scenario/bridge/sensitivity math, ≥40 live Excel formula
cells, exact PDF page counts (deck = 10, carousel = 8), chart presence, a
verifying SHA-256 manifest, single-authorship, and — critically — that no
AI-attribution string appears anywhere in the repository.

### React dashboard

```powershell
cd site-react
npm install
npm run build
```

The dashboard loads `public/data.json` (produced above) and renders the KPI
strip, archetype tabs, scenario switcher and the six embedded charts. Do not
commit `node_modules` or build output.

---

## Chart previews

| | |
|---|---|
| ![margin bridge](outputs/charts/margin_bridge_waterfall.png) | ![funnel](outputs/charts/tam_sam_som_funnel.png) |
| ![matrix](outputs/charts/competitive_2x2_matrix.png) | ![unit economics](outputs/charts/unit_economics_comparison.png) |
| ![scenario fan](outputs/charts/scenario_ebitda_fan.png) | ![roadmap](outputs/charts/horizon_roadmap.png) |

## Decks

- [BCN strategy case deck (10 slides, 16:9)](deliverables/BCN_Strategy_Case_Deck.pdf)
  — [markdown twin](deliverables/BCN_Strategy_Case_Deck.md)
- [LinkedIn carousel (8 slides, 4:5)](deliverables/LinkedIn_Carousel_4x5.pdf)
- [Portfolio case study](deliverables/PORTFOLIO_CASE_STUDY.md)

## Documentation

- [Case walkthrough script (3-min, MECE)](docs/CASE_WALKTHROUGH_SCRIPT.md)
- [Interview defense (formula plain-English + Partner/Case Q&A)](docs/INTERVIEW_DEFENSE.md)

## Exercises (interview practice)

Three deliberately-broken standalone scripts + answer key. They do **not**
touch `src/`; you fix the logic in place.

- [01 broken take-rate bps](exercises/01_broken_take_rate_bps.py)
- [02 broken CAC payback](exercises/02_broken_cac_payback.py)
- [03 broken TAM double-count](exercises/03_broken_tam_double_count.py)
- [Answer key](exercises/ANSWER_KEY.md)

---

## Limitations & honest caveats

- **Archetypes are synthetic benchmarks.** They are calibrated to be
  representative of Indian digital-finance business models, not any one
  company. Replace with live filings via the `[VERIFY_BSE_FILING]` slots
  before any real investment decision.
- **SOM is a planning assumption** (10% 3-year share of serviceable), not a
  forecast; the `sensitivity_grid` shows the contribution surface across
  take-rate × credit-loss so the assumption can be stress-tested directly.
- **Credit cost of revenue** (B ≈ 2,300 bps; A ≈ 323 bps) is the dominant
  cost line and the most uncertain; the bear scenario already assumes ECL
  rises and take-rate compresses.
- **No tax, no capex depreciation** in EBITDA; working-capital funding cost
  is inside the NBFC spread, not modeled separately.

---

## License

MIT — Copyright (c) Vedant Konde. See [LICENSE](LICENSE).
