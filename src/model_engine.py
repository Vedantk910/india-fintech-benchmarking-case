"""Deterministic financial model for the India FinTech benchmarking case.

Reads ONLY data/filings_inputs.json (documented Indian BFSI benchmark
archetypes, no real-company filing numbers) and computes every metric that
appears in the Excel, charts, deck, dashboard and README. Writes
outputs/benchmark_metrics.json - the single source of truth for all
displayed figures. No random numbers, no hardcoded results: byte-reproducible
run after run.

Run:  python src/model_engine.py
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "filings_inputs.json")
OUT_DIR = os.path.join(ROOT, "outputs")
METRICS = os.path.join(OUT_DIR, "benchmark_metrics.json")

ARCHETYPES = ["Payments_Led_Ecosystem", "Diversified_NBFC", "Digital_Marketplace"]
SEED = 42  # pipeline determinism marker; computation is fully deterministic


def _round3(x):
    return round(x + 0.0, 3)


def compute_pl(inputs):
    """Normalized FY24-FY26 P&L per archetype (all values INR Cr)."""
    arch = inputs["archetypes"]
    out = {}
    for key in ARCHETYPES:
        a = arch[key]
        n = len(a["fy"])
        rev, spread = [], []
        if key == "Payments_Led_Ecosystem":
            for i in range(n):
                sp_rev = a["tpv_cr"][i] * a["payment_spread_bps"][i] / 10000
                rest = sum(a["revenue_components_cr"][c][i]
                           for c in a["revenue_components_cr"])
                rev.append(sp_rev + rest)
                spread.append(sp_rev / (sp_rev + rest) * 100)
        elif key == "Diversified_NBFC":
            for i in range(n):
                rev.append(a["aum_cr"][i] * a["net_spread_bps"][i] / 10000
                           + a["fee_income_cr"][i])
                spread.append(a["aum_cr"][i] * a["net_spread_bps"][i] / 10000
                              / rev[-1] * 100)
        else:
            for i in range(n):
                rev.append(a["txn_volume_cr"][i]
                           * (a["gross_take_bps"][i] - a["partner_rebate_bps"][i])
                           / 10000)
                spread.append(100.0)
        credit_cost = []
        for i in range(n):
            if key == "Payments_Led_Ecosystem":
                base = a["merchant_credit_volume_cr"][i]
                bps = a["credit_cost_bps_of_volume"][i]
            elif key == "Diversified_NBFC":
                base = a["aum_cr"][i]
                bps = a["credit_cost_bps_of_aum"][i]
            else:  # asset-light marketplace: no balance-sheet credit
                base, bps = 0.0, 0.0
            credit_cost.append(base * bps / 10000.0)
        marketing = list(a["marketing_cac_cr"])
        tec = list(a["tech_employee_cr"])
        var = list(a["other_variable_cr"])
        fix = list(a["other_fixed_cr"])
        contrib = [rev[i] - marketing[i] - credit_cost[i] for i in range(n)]
        cm = [contrib[i] / rev[i] * 100 for i in range(n)]
        ebitda = [contrib[i] - tec[i] - var[i] - fix[i] for i in range(n)]
        ebitda_m = [ebitda[i] / rev[i] * 100 for i in range(n)]
        mkt_pct = [marketing[i] / rev[i] * 100 for i in range(n)]
        cc_pct = [credit_cost[i] / rev[i] * 100 for i in range(n)]
        cc_bps = [credit_cost[i] / rev[i] * 10000 for i in range(n)]
        out[key] = {
            "fy": a["fy"],
            "revenue_cr": [_round3(x) for x in rev],
            "yoy_revenue_growth_pct": [_round3((rev[i] / rev[i - 1] - 1) * 100)
                                       for i in range(1, n)],
            "spread_or_fee_share_of_revenue_pct": [_round3(x) for x in spread],
            "contribution_profit_cr": [_round3(x) for x in contrib],
            "contribution_margin_pct": [_round3(x) for x in cm],
            "marketing_cac_cr": [_round3(x) for x in marketing],
            "marketing_pct_of_revenue": [_round3(x) for x in mkt_pct],
            "credit_cost_provisions_cr": [_round3(x) for x in credit_cost],
            "credit_cost_pct_of_revenue": [_round3(x) for x in cc_pct],
            "credit_cost_bps_of_revenue": [_round3(x) for x in cc_bps],
            "tech_employee_cr": [_round3(x) for x in tec],
            "tech_employee_pct_of_revenue": [_round3(tec[i] / rev[i] * 100) for i in range(n)],
            "ebitda_cr": [_round3(x) for x in ebitda],
            "ebitda_margin_pct": [_round3(x) for x in ebitda_m],
            "revenue_components_cr": a.get("revenue_components_cr"),
        }
    return out


def compute_unit_economics(inputs, pl):
    u = inputs["unit_economics_inputs_fy26"]
    out = {}
    for key in ARCHETYPES:
        d = u[key]
        p = pl[key]
        ltv = d["ltv_3yr_inr"]
        cac = d["blended_cac_inr"]
        spread = d["risk_adjusted_spread_inputs_bps"]
        denom = inputs["archetypes"][key]["revenue_denominator_cr"][2]
        gross = p["revenue_cr"][2] / denom * 10000
        net = p["contribution_profit_cr"][2] / denom * 10000
        out[key] = {
            "gross_take_rate_bps": _round3(gross),
            "net_take_rate_bps": _round3(net),
            "cost_to_income_ratio_pct": _round3(
                100 - p["ebitda_margin_pct"][2]),
            "blended_cac_inr": cac,
            "annual_contribution_per_customer_inr": d["annual_contribution_per_customer_inr"],
            "cac_payback_months": _round3(
                d.get("cac_payback_months", 12 * cac / d["annual_contribution_per_customer_inr"])),
            "ltv_3yr_inr": ltv,
            "ltv_to_cac": _round3(ltv / cac),
            "net_yield_bps": spread.get("net_yield", spread.get("trail_yield")),
            "credit_cost_bps": spread.get("credit_cost", spread.get("credit_loss")),
            "servicing_cost_bps": spread["servicing_cost"],
            "risk_adjusted_net_spread_bps": _round3(
                spread.get("net_yield", spread.get("trail_yield"))
                - spread.get("credit_cost", spread.get("credit_loss", 0))
                - spread["servicing_cost"]),
        }
    return out


def compute_funnel(inputs):
    """Firm counts are expressed in crore (millions); tickets in INR Cr.
    Pool (INR Cr) = firms (cr) x ticket (Cr) x 10^7.

    TAM = digitally reachable (GST-active) universe; SAM = serviceable
    (credit-eligible AND digitally penetrable); 3-year SOM = realistic
    market share of the SAM."""
    f = inputs["msme_credit_funnel"]
    registered = f["registered_udyam_msme_cr"]
    digital = registered * f["digital_gst_active_pct"] / 100
    eligible = digital * f["underwriting_pass_pct"] / 100
    serviceable = eligible * f["digital_channel_penetration_pct"] / 100
    ticket_cr = f["avg_wc_loan_ticket_inr_lakhs"] / 100.0
    pool = lambda firms: firms * ticket_cr * 1e7
    # TAM = digitally reachable (GST-active) universe; SAM = serviceable
    # (credit-eligible AND digitally penetrable); SOM = realistic share of SAM.
    tam, sam = pool(digital), pool(serviceable)
    tr = f["platform_take_rate_bps"] / 10000.0
    tam_rev = tam * tr
    sam_rev = sam * tr
    som_share = f["som_3yr_market_share_pct"] / 100.0
    som_disb = sam * som_share
    som_rev = som_disb * tr
    ecl = f["expected_credit_loss_share_of_contribution_pct"] / 100.0
    ops = f["ops_cost_share_of_contribution_pct"] / 100.0
    som_net = som_rev * (1 - ecl - ops)
    servicing = f.get("platform_attributable_servicing_bps", 15) / 10000.0
    return {
        "drivers": f,
        "registered_udyam_msme_cr": _round3(registered),
        "digital_gst_msme_cr": _round3(digital),
        "credit_eligible_msme_cr": _round3(eligible),
        "serviceable_msme_cr": _round3(serviceable),
        "avg_ticket_inr_lakhs": f["avg_wc_loan_ticket_inr_lakhs"],
        "tam_disbursement_pool_cr": _round3(tam),
        "sam_disbursement_pool_cr": _round3(sam),
        "platform_take_rate_bps": f["platform_take_rate_bps"],
        "tam_revenue_pool_cr": _round3(tam_rev),
        "sam_revenue_pool_cr": _round3(sam_rev),
        "som_3yr_market_share_pct": f["som_3yr_market_share_pct"],
        "som_disbursement_pool_cr": _round3(som_disb),
        "som_revenue_pool_cr": _round3(som_rev),
        "expected_credit_loss_share_pct": f["expected_credit_loss_share_of_contribution_pct"],
        "ops_cost_share_pct": f["ops_cost_share_of_contribution_pct"],
        "som_risk_adjusted_net_contribution_cr": _round3(som_net),
        "platform_attributable_servicing_bps": f.get("platform_attributable_servicing_bps", 15),
    }


def compute_scenarios(inputs):
    s = inputs["scenario_engine"]
    years = s["years"]
    fixed = s["fixed_ops_cr"]
    out = {}
    for name, sc in s["scenarios"].items():
        credit_net, credit_rev, ebitda = [], [], []
        for i in range(len(years)):
            d = sc["msme_disbursement_cr"][i]
            tr = sc["take_rate_bps"][i] / 10000.0
            clob = sc["credit_loss_ops_bps"][i] / 10000.0
            gross = d * tr
            net = d * (tr - clob)
            credit_rev.append(gross)
            credit_net.append(net)
            e = net + sc["wealth_revenue_cr"][i] + sc["saas_payments_revenue_cr"][i] - fixed[i]
            ebitda.append(e)
        fy29 = ebitda[-1]
        out[name] = {
            "years": years,
            "msme_disbursement_cr": sc["msme_disbursement_cr"],
            "take_rate_bps": sc["take_rate_bps"],
            "credit_loss_ops_bps": sc["credit_loss_ops_bps"],
            "wealth_revenue_cr": sc["wealth_revenue_cr"],
            "saas_payments_revenue_cr": sc["saas_payments_revenue_cr"],
            "fixed_ops_cr": fixed,
            "credit_gross_revenue_cr": [_round3(x) for x in credit_rev],
            "credit_net_revenue_cr": [_round3(x) for x in credit_net],
            "total_contribution_cr": [
                _round3(credit_net[i] + sc["wealth_revenue_cr"][i]
                        + sc["saas_payments_revenue_cr"][i]) for i in range(len(years))],
            "ebitda_cr": [_round3(x) for x in ebitda],
            "risk_adjusted_credit_margin_pct": [
                _round3(credit_net[i] / credit_rev[i] * 100) for i in range(len(years))],
            "fy29_ebitda_cr": _round3(fy29),
        }
    return out


def compute_bridge(inputs):
    b = inputs["margin_bridge"]
    base = b["payments_only_baseline_pct"]
    steps = [(k, v) for k, v in b["steps_pct"].items()]
    running, series = base, [base]
    for _, v in steps:
        running += v
        series.append(running)
    return {
        "baseline_pct": base,
        "steps": [{"label": k.replace("_", " "), "lift_pct": v} for k, v in steps],
        "series_pct": [_round3(x) for x in series],
        "target_blended_margin_pct": _round3(running),
    }


def compute_sensitivity(inputs, funnel):
    g = inputs["sensitivity_grid"]
    pool = funnel["som_disbursement_pool_cr"]
    serv = funnel["platform_attributable_servicing_bps"]
    grid = []
    for tr in g["net_take_rate_bps"]:
        row = []
        for cl in g["annualized_credit_loss_bps"]:
            row.append(_round3(pool * ((tr - cl - serv) / 10000.0)))
        grid.append(row)
    return {
        "pool_basis": "3Y SOM MSME credit disbursement pool (INR Cr)",
        "pool_cr": pool,
        "platform_attributable_servicing_bps": serv,
        "net_take_rate_bps": g["net_take_rate_bps"],
        "annualized_credit_loss_bps": g["annualized_credit_loss_bps"],
        "net_contribution_cr_grid": grid,
    }


def build(inputs):
    pl = compute_pl(inputs)
    funnel = compute_funnel(inputs)
    return {
        "meta": inputs["meta"],
        "seed": SEED,
        "unit_economics": compute_unit_economics(inputs, pl),
        "pl": pl,
        "msme_credit_funnel": funnel,
        "scenarios": compute_scenarios(inputs),
        "margin_bridge": compute_bridge(inputs),
        "sensitivity_grid": compute_sensitivity(inputs, funnel),
    }


def main():
    with open(DATA, encoding="utf-8") as fh:
        inputs = json.load(fh)
    metrics = build(inputs)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(METRICS, "w", encoding="utf-8") as fh:
        json.dump(metrics, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(f"wrote {METRICS}")
    print(f"  base FY29E EBITDA {metrics['scenarios']['base']['fy29_ebitda_cr']} Cr")
    print(f"  3Y SOM net contribution {metrics['msme_credit_funnel']['som_risk_adjusted_net_contribution_cr']} Cr")
    print(f"  target blended margin {metrics['margin_bridge']['target_blended_margin_pct']}%")


if __name__ == "__main__":
    main()
