"""EXERCISE 02 — Broken CAC payback (months) calculation.

Context: CAC payback = how many months of customer contribution it takes
to earn back the customer-acquisition cost. It is a *time* unit, so the
division must be scaled from annual contribution to monthly.

Inputs (from data/filings_inputs.json, FY26 payments archetype):
    blended CAC                        = 180 INR
    annual contribution per customer   = 540 INR / year

The pipeline's correct value for this archetype is 4.0 months.

The function below is buggy. Fix it so it returns months of payback.
Run it and match 4.0. Do not hardcode — fix the formula.
"""


def cac_payback_months(cac_inr: float, annual_contribution_inr: float) -> float:
    """Return CAC payback in months."""
    # BUG: something is wrong here (check your units!)
    return cac_inr / annual_contribution_inr


def main():
    months = cac_payback_months(180, 540)
    print(f"CAC payback = {months:.3f} months")
    print("Expected: 4.0 months")
    assert abs(months - 4.0) < 1e-6, "payback is wrong"
    print("PASS")


if __name__ == "__main__":
    main()
