# Exercise Answer Key

Each exercise ships **broken on purpose**. The fix is a one-line formula
correction, not a hardcoded number. Run `python exercises/0N_....py`;
the built-in `assert` flips to `PASS` once the formula is right.

These are standalone interview-practice scripts. They do **not** touch
`src/` or the pipeline — the pipeline's own values in
`outputs/benchmark_metrics.json` are the ground truth each exercise
converges on.

---

## 01 — Take-rate in basis points

**Bug.** `* 100` produces a **percentage**, not bps. Basis points are
`1/100` of a percent, so the scale factor is 10000, not 100.

**Fix.**
```python
return revenue_cr / txn_volume_cr * 10000
```
120 / 12,000 = 0.01 → ×10000 = **100 bps gross**. (Net after the 20 bps
partner rebate is 80 bps; the engine reports gross = 100, net = 67 bps
once rebates and other volume components are in — the 100 bps here is the
pure gross component from this single driver.)

**Teaching point.** The #1 normalization error in fintech P&L work is
unit-slippage between % and bps. A 100 bps take-rate and a "100%"
take-rate differ by 100×. Always carry the unit in the variable name.

---

## 02 — CAC payback (months)

**Bug.** `cac / annual_contribution` gives **years**, not months. 180 /
540 = 0.333… years. The exercise needs months.

**Fix.**
```python
return 12.0 * cac_inr / annual_contribution_inr
```
12 × (180 / 540) = 12 × 0.3333 = **4.0 months** — matches the pipeline.

**Teaching point.** Payback is a *time* metric; whenever the numerator is
a stock (total cost) and the denominator is a *flow* (per-year
contribution), the quotient is in years, and you must convert to the
requested unit. The NBFC archetype (4500 CAC, 9500/yr) is 12 × 4500/9500
= **5.7 months** — the same conversion.

---

## 03 — TAM double-count

**Bug.** The digital share is applied **twice**:
```python
digital_firms_millions = registered_msme_cr * digital_pct / 100
digital_firms_millions = digital_firms_millions * digital_pct / 100   # <- double
```
The second line re-applies 18% to an already-18%-reduced number,
under-sizing the pool to 128,304 Cr.

**Fix.** Apply the digital share once:
```python
digital_firms_millions = registered_msme_cr * digital_pct / 100
return digital_firms_millions * ticket_cr * 1e7
```
0.594 M × 0.12 Cr × 10⁷ = **712,800 Cr** — matches the pipeline's TAM.

**Teaching point.** Bottom-up sizing bugs are almost always *funnel*
bugs: applying a conversion rate to a value it has already been applied
to. Each driver should appear exactly once in the chain. Cross-check by
re-deriving TAM from the SAM: SAM = 62,370 Cr is TAM × 35% × 25% =
712,800 × 0.0875 ≈ 62,370. If your TAM and the pipeline's SAM don't
reconcile through the drivers, a step is double- or under-counted.

---

## How to verify against the pipeline

After fixing, the three corrected values should equal:

| Exercise | Correct value | Pipeline field |
| --- | --- | --- |
| 01 | 100 bps gross | `unit_economics.Digital_Marketplace.gross_take_rate_bps` (= 100.0) |
| 02 | 4.0 months | `unit_economics.Payments_Led_Ecosystem.cac_payback_months` |
| 03 | 712,800 Cr | `msme_credit_funnel.tam_disbursement_pool_cr` |
