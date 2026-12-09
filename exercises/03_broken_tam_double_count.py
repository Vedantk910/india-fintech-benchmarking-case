"""EXERCISE 03 — Broken TAM (double-count) calculation.

Context: bottom-up sizing of the digitally-reachable MSME pool (TAM) in
INR Cr of *disbursement*.

Drivers (from data/filings_inputs.json):
    registered Udyam MSMEs                 = 3.30 crore  (i.e. 33 million)
    digitally reachable (GST-active)       = 18% of registered
    average working-capital ticket          = 12 Lakh INR
                                           = 0.12 INR Cr   (1 Cr = 100 Lakh)

TAM (disbursement pool, INR Cr) = firms (in millions) * ticket (INR Cr) * 1e7
    where  firms(millions) = registered_cr * digital_pct / 100

The pipeline's correct TAM is 712,800 INR Cr. The function below double-
counts the digital share. Run it, find the bug, and fix it. Do not
hardcode — fix the formula.
"""


def tam_disbursement_pool_cr(registered_msme_cr: float,
                             digital_pct: float,
                             ticket_cr: float) -> float:
    """Return TAM disbursement pool in INR Cr."""
    # BUG: something is wrong here (check for double-counting)
    digital_firms_millions = registered_msme_cr * digital_pct / 100
    digital_firms_millions = digital_firms_millions * digital_pct / 100
    return digital_firms_millions * ticket_cr * 1e7


def main():
    tam = tam_disbursement_pool_cr(3.30, 18.0, 0.12)
    print(f"TAM disbursement pool = {tam:,.0f} INR Cr")
    print("Expected: 712,800 INR Cr")
    assert abs(tam - 712800.0) < 1.0, "TAM is double-counted / wrong"
    print("PASS")


if __name__ == "__main__":
    main()
