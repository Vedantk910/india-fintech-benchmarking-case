# Portfolio Case Study - India FinTech Benchmarking, CDD & Market Entry

**Author:** Vedant Konde ([github.com/Vedantk910](https://github.com/Vedantk910))
**Scope:** Bain Capability Network (BCN) style commercial due diligence,
financial normalization and market-entry strategy across three Indian
digital-finance archetypes (Payments-Led Ecosystem, Diversified NBFC,
Digital Marketplace) over FY24-FY26.

## Verified key outcomes (all from `outputs/benchmark_metrics.json`)

| Metric | Value | Basis |
| --- | --- | --- |
| FY26 normalized revenue, Archetype A | 631.6 Cr | P&L_Comparison tab |
| FY26 contribution margin, Archetype A | 84.8% | P&L_Comparison tab |
| FY29E base-case platform EBITDA | 610 Cr | Scenario engine |
| FY29E bear / bull EBITDA | 241 Cr / 1,076 Cr | Scenario engine |
| Blended margin bridge | 38% -> 54% | margin_bridge |
| TAM / SAM / SOM disbursement | 712,800 Cr / 62,370 Cr / 6,237 Cr | MSME funnel |
| 3-yr SOM revenue pool | 93.6 Cr | 150 bps take-rate |
| SOM risk-adjusted net contribution | 28.1 Cr | after 40% ECL + 30% ops |
| Peak LTV / CAC across archetypes | 7.5x | Unit economics FY26 |

## Why this case is defensible

- **No fabricated filings.** Inputs are transparently documented BFSI
  benchmark archetypes in `data/filings_inputs.json`, each with
  `[VERIFY_BSE_FILING]` override slots; nothing asserts listed-company
  numbers.
- **No fabricated metrics.** Every figure in the deck, Excel, charts,
  site and README is computed by the deterministic pipeline (seed 42)
  into `outputs/benchmark_metrics.json`; `tests/test_pipeline.py`
  asserts 100% of them.
- **Live Excel.** The 4-tab workbook uses only formulas for computed
  cells (SUM, INDEX/MATCH, sensitivity cell references); inputs are
  blue, same-sheet formulas black, cross-sheet links green.
- **Tamper-evident.** `outputs/hash_chain.json` is a SHA-256 manifest
  across data/outputs/deliverables.

## Repository

```
india-fintech-benchmarking-case/
  data/filings_inputs.json       archetype + driver inputs
  src/model_engine.py            deterministic metric engine
  src/build_benchmarking_model.py 4-tab live-formula Excel
  src/generate_charts.py         6 publication-grade charts
  src/build_case_deck.py         10-slide deck + 8-slide carousel
  src/export_site_data.py        site-react/public/data.json
  src/hash_chain.py              SHA-256 manifest
  tests/test_pipeline.py         full assertion suite
```

## How to verify

```bash
python -m pytest tests/test_pipeline.py -v
```

## License

MIT - Copyright (c) Vedant Konde.
