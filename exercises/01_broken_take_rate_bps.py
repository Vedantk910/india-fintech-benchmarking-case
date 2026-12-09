"""EXERCISE 01 — Broken take-rate (bps) calculation.

Context: you're normalizing the FY26 gross take-rate of the digital
marketplace archetype, expressed in **basis points** (1% = 100 bps).

Inputs (from data/filings_inputs.json):
    FY26 transaction volume  = 12,000 INR Cr
    FY26 gross revenue       = 120 INR Cr   (120 bps gross take less
                                            20 bps partner rebate => 100 bps net)

The correct gross take-rate is:
    revenue / transaction_volume * 10000   (bps)

There is a bug in the function below. Run it, look at the answer, and fix
the bug so it returns the gross take-rate in basis points.

Do NOT hardcode the answer — fix the formula. (This exercise is
standalone; it does not touch src/ or the pipeline.)
"""


def gross_take_rate_bps(revenue_cr: float, txn_volume_cr: float) -> float:
    """Return the gross take-rate in basis points."""
    # BUG: something is wrong here
    return revenue_cr / txn_volume_cr * 100


def main():
    rate = gross_take_rate_bps(120.0, 12000.0)
    print(f"Gross take-rate FY26 = {rate} bps")
    print("Expected: 100.0 bps")
    assert abs(rate - 100.0) < 1e-6, "take-rate is wrong"
    print("PASS")


if __name__ == "__main__":
    main()
