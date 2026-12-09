"""Builds the 4-tab live-formula Excel benchmarking model.

Every calculated cell is a real Excel formula (SUM, INDEX/MATCH,
SUMPRODUCT-style cell references, sensitivity grid). Hardcoded inputs use
blue font (#0000FF), same-sheet formulas black, cross-sheet links green
(#008000), navy headers, frozen panes and standard consulting number
formats. All inputs come from data/filings_inputs.json; computed anchors
come from outputs/benchmark_metrics.json so workbook, charts, deck and
site share one source of truth. Zip timestamps are normalized so the
file is byte-reproducible.

Run:  python src/build_benchmarking_model.py
"""

import json
import os
import shutil
import zipfile

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
DATA_PATH = os.path.join(ROOT, "data", "filings_inputs.json")
METRICS_PATH = os.path.join(OUT, "benchmark_metrics.json")
XLSX = os.path.join(ROOT, "deliverables",
                    "India_FinTech_Benchmarking_And_Market_Sizing.xlsx")

NAVY = "0F172A"
BLUE = "0000FF"
GREEN = "008000"
BLACK = "000000"
LIGHT = "EEF2F7"

F_CR = '#,##0.0" ₹ Cr"'
F_PCT = "0.0%"
F_BPS = '#,##0.0" bps"'
F_X = '0.0"x"'
F_INR = '#,##0"₹"'
F_MONTHS = '0.0" mo"'
F_LAKHS = '#,##0.0"₹ Lakhs"'

INPUT_FONT = Font(name="Calibri", color=BLUE, size=10)
FORMULA_FONT = Font(name="Calibri", color=BLACK, size=10)
LINK_FONT = Font(name="Calibri", color=GREEN, size=10)
HDR_FONT = Font(name="Calibri", color="FFFFFF", size=10, bold=True)
TITLE_FONT = Font(name="Calibri", color=NAVY, size=13, bold=True)
SUB_FONT = Font(name="Calibri", color="5B6B84", size=9, italic=True)
BOLD = Font(name="Calibri", color=BLACK, size=10, bold=True)
HDR_FILL = PatternFill("solid", fgColor=NAVY)
BAND_FILL = PatternFill("solid", fgColor=LIGHT)
THIN = Side(style="thin", color="CBD5E1")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

ORDER = ["Payments_Led_Ecosystem", "Diversified_NBFC", "Digital_Marketplace"]
# Tab 1 data columns: archetype i, FY j -> 2 + i*3 + j  (B..J)
T1 = lambda i, j: get_column_letter(2 + i * 3 + j)


def put(ws, ref, value, font=None, fmt=None, fill=None, center=False):
    c = ws[ref]
    c.value = value
    c.font = font or FORMULA_FONT
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    c.border = BORDER
    if center:
        c.alignment = Alignment(horizontal="center", vertical="center")
    return c


def title_block(ws, title, subtitle, cols):
    ws.cell(row=1, column=1).value = title
    ws.cell(row=1, column=1).font = TITLE_FONT
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=cols)
    ws.cell(row=2, column=1).value = subtitle
    ws.cell(row=2, column=1).font = SUB_FONT
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=cols)
    ws.column_dimensions["A"].width = 46
    for i in range(2, cols + 1):
        ws.column_dimensions[get_column_letter(i)].width = 15


def header_row(ws, row, labels, start_col=1):
    for j, lab in enumerate(labels):
        ref = f"{get_column_letter(start_col + j)}{row}"
        put(ws, ref, lab, font=HDR_FONT, fill=HDR_FILL, center=True)
    ws.freeze_panes = f"A{row + 1}"


# Row map for Tab 1 (data starts row 5)
R_VOL, R_SPR, R_SPREV, R_OTH, R_REV, R_YOY, R_SSH = 5, 6, 7, 8, 9, 10, 11
R_MKT, R_MKTP, R_CVOL, R_CCBPS, R_CC, R_CCPC = 12, 13, 14, 15, 16, 17
R_TEC, R_TECP, R_FIX, R_CON, R_CM, R_EBD, R_EBDM = 18, 19, 20, 21, 22, 23, 24

ROWS = [
    (R_VOL, "Revenue driver volume (TPV / AUM / Txn, ₹ Cr)", "in"),
    (R_SPR, "Net spread / take-rate (bps of volume)", "in"),
    (R_SPREV, "Spread & take revenue (₹ Cr)", "f"),
    (R_OTH, "Other recurring revenue - SaaS, co-lending trail, fees (₹ Cr)", "in"),
    (R_REV, "Total revenue (₹ Cr)", "f"),
    (R_YOY, "YoY revenue growth (FY24 = n/a)", "f"),
    (R_SSH, "Spread / fee revenue share of total", "f"),
    (R_MKT, "Marketing & CAC (₹ Cr)", "in"),
    (R_MKTP, "Marketing & CAC % of revenue", "f"),
    (R_CVOL, "Credit-cost base volume (merchant credit / AUM, ₹ Cr)", "in"),
    (R_CCBPS, "Credit cost & provisions (bps of base volume)", "in"),
    (R_CC, "Credit cost & provisions (₹ Cr)", "f"),
    (R_CCPC, "Credit cost % of revenue", "f"),
    (R_TEC, "Fixed tech & employee opex (₹ Cr)", "in"),
    (R_TECP, "Fixed tech & employee % of revenue", "f"),
    (R_FIX, "Other variable + fixed opex (₹ Cr)", "in"),
    (R_CON, "Contribution profit (revenue - marketing - credit cost)", "f"),
    (R_CM, "Contribution margin", "f"),
    (R_EBD, "EBITDA (₹ Cr)", "f"),
    (R_EBDM, "EBITDA margin", "f"),
]


def main():
    with open(DATA_PATH, encoding="utf-8") as fh:
        data = json.load(fh)
    with open(METRICS_PATH, encoding="utf-8") as fh:
        m = json.load(fh)
    pl, ue = m["pl"], m["unit_economics"]
    funnel, scen = m["msme_credit_funnel"], m["scenarios"]
    bridge, grid = m["margin_bridge"], m["sensitivity_grid"]
    arch = data["archetypes"]

    wb = Workbook()

    # ------------------------------------------------------------ Tab 1
    ws = wb.active
    ws.title = "P&L_Comparison"
    title_block(ws,
                "Normalized FY24-FY26 P&L Benchmark - Three Indian Digital-Finance Archetypes",
                "Blue = archetype inputs (data/filings_inputs.json; no listed-company filings) | "
                "Black = same-sheet formulas | INR Cr unless stated.", 10)
    header_row(ws, 4, ["Line item"] +
               [f"{arch[k]['label'].split(' - ')[1]} {fy}"
                for k in ORDER for fy in arch[k]["fy"]])
    for r, label, kind in ROWS:
        c = ws.cell(row=r, column=1)
        c.value = label
        c.font = BOLD
        c.border = BORDER
        if (r - 5) % 2 == 1:
            c.fill = BAND_FILL
        for i, key in enumerate(ORDER):
            a = arch[key]
            col = T1(i, 0)  # placeholder; per-FY below
            for fy in range(3):
                L = T1(i, fy)
                ref = f"{L}{r}"
                if kind == "in":
                    if r == R_VOL:
                        v = (a["tpv_cr"][fy] if i == 0
                             else a["aum_cr"][fy] if i == 1 else a["txn_volume_cr"][fy])
                        fmt = F_CR
                    elif r == R_SPR:
                        if i == 0:
                            v = a["payment_spread_bps"][fy]
                        elif i == 1:
                            v = a["net_spread_bps"][fy]
                        else:
                            v = a["gross_take_bps"][fy] - a["partner_rebate_bps"][fy]
                        fmt = F_BPS
                    elif r == R_OTH:
                        if i == 0:
                            v = sum(a["revenue_components_cr"][c][fy]
                                    for c in a["revenue_components_cr"])
                        elif i == 1:
                            v = a["fee_income_cr"][fy]
                        else:
                            v = 0.0
                        fmt = F_CR
                    elif r == R_MKT:
                        v, fmt = a["marketing_cac_cr"][fy], F_CR
                    elif r == R_CVOL:
                        v = (a["merchant_credit_volume_cr"][fy] if i == 0
                             else a["aum_cr"][fy] if i == 1 else 0.0)
                        fmt = F_CR
                    elif r == R_CCBPS:
                        v = (a["credit_cost_bps_of_volume"][fy] if i == 0
                             else a.get("credit_cost_bps_of_aum", [0, 0, 0])[fy])
                        fmt = F_BPS
                    elif r == R_TEC:
                        v, fmt = a["tech_employee_cr"][fy], F_CR
                    else:  # R_FIX
                        v, fmt = (a["other_variable_cr"][fy] + a["other_fixed_cr"][fy]), F_CR
                    put(ws, ref, v, font=INPUT_FONT, fmt=fmt)
                else:
                    prev = T1(i, fy - 1) if fy > 0 else L
                    f = {
                        R_SPREV: f"={L}{R_VOL}*{L}{R_SPR}/10000",
                        R_REV: f"=SUM({L}{R_SPREV}:{L}{R_OTH})",
                        R_YOY: (f"={L}{R_REV}/{prev}{R_REV}-1" if fy > 0 else None),
                        R_SSH: f"={L}{R_SPREV}/{L}{R_REV}",
                        R_MKTP: f"={L}{R_MKT}/{L}{R_REV}",
                        R_CC: f"={L}{R_CVOL}*{L}{R_CCBPS}/10000",
                        R_CCPC: f"={L}{R_CC}/{L}{R_REV}",
                        R_TECP: f"={L}{R_TEC}/{L}{R_REV}",
                        R_CON: f"={L}{R_REV}-{L}{R_MKT}-{L}{R_CC}",
                        R_CM: f"={L}{R_CON}/{L}{R_REV}",
                        R_EBD: f"={L}{R_CON}-{L}{R_TEC}-{L}{R_FIX}",
                        R_EBDM: f"={L}{R_EBD}/{L}{R_REV}",
                    }[r]
                    if f is None:  # FY24 yoy
                        put(ws, ref, "n/a")
                    elif r == R_YOY:
                        put(ws, ref, f, fmt=F_PCT)
                    elif r in (R_MKTP, R_CCPC, R_TECP, R_CM, R_EBDM, R_SSH):
                        put(ws, ref, f, fmt=F_PCT)
                    else:
                        put(ws, ref, f, fmt=F_CR)

    # ------------------------------------------------------------ Tab 2
    ws2 = wb.create_sheet("Unit_Economics")
    title_block(ws2, "Normalized FY26 Unit Economics - Blended, Risk-Adjusted",
                "Cross-sheet links to P&L_Comparison are green. bps of transaction / AUM volume; "
                "₹ figures are blended per-customer economics from data/filings_inputs.json.", 4)
    header_row(ws2, 4, ["Metric"] + [arch[k]["label"] for k in ORDER])
    for i in range(3):
        ws2.column_dimensions[get_column_letter(2 + i)].width = 22
    ue_rows = [
        (5, "Gross take rate (bps of volume)",
         lambda c, i: f"='P&L_Comparison'!{T1(i, 2)}{R_REV}/'P&L_Comparison'!{T1(i, 2)}{R_VOL}*10000", F_BPS, "link"),
        (6, "Net take rate (bps of volume)",
         lambda c, i: f"='P&L_Comparison'!{T1(i, 2)}{R_CON}/'P&L_Comparison'!{T1(i, 2)}{R_VOL}*10000", F_BPS, "link"),
        (7, "Cost-to-income ratio (total opex / revenue)",
         lambda c, i: (f"=('P&L_Comparison'!{T1(i, 2)}{R_MKT}+"
                       f"'P&L_Comparison'!{T1(i, 2)}{R_CC}+"
                       f"'P&L_Comparison'!{T1(i, 2)}{R_TEC}+"
                       f"'P&L_Comparison'!{T1(i, 2)}{R_FIX})/"
                       f"'P&L_Comparison'!{T1(i, 2)}{R_REV}*100"), F_PCT, "link"),
        (8, "Blended CAC (₹ per customer)", None, F_INR, "in"),
        (9, "Annual contribution per active customer (₹)", None, F_INR, "in"),
        (10, "CAC payback period (months)",
         lambda c, i: f"=12*{c}8/{c}9", F_MONTHS, "f"),
        (11, "3-year LTV (₹)", None, F_INR, "in"),
        (12, "LTV / CAC (multiple)",
         lambda c, i: f"={c}11/{c}8", F_X, "f"),
        (13, "Net yield / trail (bps)", None, F_BPS, "in"),
        (14, "Credit cost / ECL (bps)", None, F_BPS, "in"),
        (15, "Servicing cost (bps)", None, F_BPS, "in"),
        (16, "Risk-adjusted net spread (bps)",
         lambda c, i: f"={c}13-{c}14-{c}15", F_BPS, "f"),
    ]
    for r, label, ffn, fmt, kind in ue_rows:
        c = ws.cell if False else ws2.cell(row=r, column=1)
        c.value = label
        c.font = BOLD
        c.border = BORDER
        if (r - 5) % 2 == 1:
            c.fill = BAND_FILL
        for i in range(3):
            key = ORDER[i]
            L = get_column_letter(2 + i)
            d = data["unit_economics_inputs_fy26"][key]
            sp = d["risk_adjusted_spread_inputs_bps"]
            ref = f"{L}{r}"
            if kind == "in":
                v = {"8": d["blended_cac_inr"],
                     "9": d["annual_contribution_per_customer_inr"],
                     "11": d["ltv_3yr_inr"],
                     "13": sp.get("net_yield", sp.get("trail_yield")),
                     "14": sp.get("credit_cost", sp.get("credit_loss", 0)),
                     "15": sp["servicing_cost"]}[str(r)]
                put(ws2, ref, v, font=INPUT_FONT, fmt=fmt)
            else:
                f = ffn(L, i)
                put(ws2, ref, f, font=LINK_FONT if kind == "link" else FORMULA_FONT, fmt=fmt)
    note = ws2.cell(row=18, column=1)
    note.value = ("LTV/CAC and payback use the archetype's blended CAC vs annual contribution and "
                  "3-year LTV; risk-adjusted spread = net yield - credit cost - servicing.")
    note.font = SUB_FONT

    # ------------------------------------------------------------ Tab 3
    ws3 = wb.create_sheet("TAM_SAM_SOM_Model")
    title_block(ws3, "Bottom-Up India MSME Digital Credit TAM / SAM / SOM Funnel",
                "Drivers are blue inputs; every pool is a live formula. Firm counts in crore "
                "(millions); ticket in ₹ Lakhs; pools in ₹ Cr.", 3)
    header_row(ws3, 4, ["Funnel step", "Value", "Basis / formula"])
    ws3.column_dimensions["B"].width = 18
    ws3.column_dimensions["C"].width = 44
    fd = data["msme_credit_funnel"]
    tab3_rows = [
        (5, "Registered Udyam MSMEs (crore)", fd["registered_udyam_msme_cr"], "in", F_CR, "input"),
        (6, "Digital-payment & GST-active share", fd["digital_gst_active_pct"] / 100, "in", F_PCT, "input"),
        (7, "Digital & GST-active MSMEs (TAM universe)", "=B5*B6", "f", F_CR, "=B5*B6"),
        (8, "Credit-eligible underwriting pass rate", fd["underwriting_pass_pct"] / 100, "in", F_PCT, "input"),
        (9, "Credit-eligible MSMEs", "=B7*B8", "f", F_CR, "=B7*B8"),
        (10, "Digital channel penetration", fd["digital_channel_penetration_pct"] / 100, "in", F_PCT, "input"),
        (11, "Serviceable (digitally reachable) MSMEs", "=B9*B10", "f", F_CR, "=B9*B10"),
        (12, "Avg annual working-capital ticket", fd["avg_wc_loan_ticket_inr_lakhs"], "in", F_LAKHS, "input"),
        (13, "TAM disbursement pool (₹ Cr)", "=B7*B12/100*10000000", "f", F_CR,
         "=B7*B12/100*10000000"),
        (14, "SAM disbursement pool (₹ Cr, serviceable)", "=B11*B12/100*10000000", "f", F_CR,
         "=B11*B12/100*10000000"),
        (15, "Platform take-rate: origination + co-lending servicing",
         fd["platform_take_rate_bps"], "in", F_BPS, "input"),
        (16, "TAM revenue pool (₹ Cr)", "=B13*B15/10000", "f", F_CR, "=B13*B15/10000"),
        (17, "SAM revenue pool (₹ Cr)", "=B14*B15/10000", "f", F_CR, "=B14*B15/10000"),
        (18, "3-year realistic target market share (of serviceable)",
         fd["som_3yr_market_share_pct"] / 100, "in", F_PCT, "input"),
        (19, "3-year SOM disbursement pool (₹ Cr)",
         "=B11*B12/100*10000000*B18", "f", F_CR, "=B11*B12/100*10000000*B18"),
        (20, "3-year SOM revenue pool (₹ Cr)", "=B19*B15/10000", "f", F_CR, "=B19*B15/10000"),
        (21, "Expected credit-loss share of contribution",
         fd["expected_credit_loss_share_of_contribution_pct"] / 100, "in", F_PCT, "input"),
        (22, "Ops cost share of contribution",
         fd["ops_cost_share_of_contribution_pct"] / 100, "in", F_PCT, "input"),
        (23, "3-year SOM risk-adjusted net contribution (₹ Cr)",
         "=B20*(1-B21-B22)", "f", F_CR, "=B20*(1-B21-B22)"),
    ]
    for r, lab, v, kind, fmt, basis in tab3_rows:
        c = ws3.cell(row=r, column=1)
        c.value = lab
        c.font = BOLD
        c.border = BORDER
        if (r - 5) % 2 == 1:
            c.fill = BAND_FILL
        ws3.cell(row=r, column=3).value = basis
        ws3.cell(row=r, column=3).font = SUB_FONT
        put(ws3, f"B{r}", v, font=INPUT_FONT if kind == "in" else FORMULA_FONT, fmt=fmt)

    # ------------------------------------------------------------ Tab 4
    ws4 = wb.create_sheet("Scenario_Sensitivity")
    title_block(ws4, "Bear / Base / Bull FY27E-FY29E, 2D Sensitivity & Margin Bridge",
                "Scenario inputs blue; projections, the switcher (INDEX/MATCH) and the 2D grid "
                "are live formulas on the 3Y SOM pool (green cross-sheet link).", 10)
    se = data["scenario_engine"]
    header_row(ws4, 4, ["Metric"] +
               [f"{s}-{y}" for s in ("bear", "base", "bull")
                for y in se["years"]])
    srows = [
        (5, "MSME co-lending disbursement (₹ Cr)", "msme_disbursement_cr", F_CR, "in"),
        (6, "Platform take-rate (bps)", "take_rate_bps", F_BPS, "in"),
        (7, "Credit loss + collection ops (bps of disb.)", "credit_loss_ops_bps", F_BPS, "in"),
        (8, "Wealth & insurance trail revenue (₹ Cr)", "wealth_revenue_cr", F_CR, "in"),
        (9, "SaaS / payments revenue (₹ Cr)", "saas_payments_revenue_cr", F_CR, "in"),
        (10, "Fixed opex (₹ Cr)", "fixed_ops_cr", F_CR, "in"),
        (11, "Credit gross revenue (₹ Cr)", None, F_CR, "gross"),
        (12, "Risk-adjusted credit net (₹ Cr)", None, F_CR, "net"),
        (13, "Total platform contribution (₹ Cr)", None, F_CR, "tot"),
        (14, "EBITDA (₹ Cr)", None, F_CR, "eb"),
        (15, "Risk-adjusted credit margin", None, F_PCT, "m"),
    ]
    for r, lab, key, fmt, kind in srows:
        c = ws4.cell(row=r, column=1)
        c.value = lab
        c.font = BOLD
        c.border = BORDER
        if (r - 5) % 2 == 1:
            c.fill = BAND_FILL
        for s in ("bear", "base", "bull"):
            for yi in range(3):
                L = get_column_letter(2 + ("bear", "base", "bull").index(s) * 3 + yi)
                if kind == "in":
                    v = (se["fixed_ops_cr"][yi] if key == "fixed_ops_cr"
                         else se["scenarios"][s][key][yi])
                    put(ws4, f"{L}{r}", v, font=INPUT_FONT, fmt=fmt)
                else:
                    f = {"gross": f"={L}5*{L}6/10000",
                         "net": f"={L}5*({L}6-{L}7)/10000",
                         "tot": f"={L}12+{L}8+{L}9",
                         "eb": f"={L}13-{L}10",
                         "m": f"={L}12/{L}11"}[kind]
                    put(ws4, f"{L}{r}", f, fmt=fmt)

    # Scenario switcher (INDEX/MATCH)
    ws4.cell(row=17, column=1).value = "Scenario switch (dropdown) ->"
    ws4.cell(row=17, column=1).font = BOLD
    put(ws4, "B17", "base", font=INPUT_FONT)
    dv = DataValidation(type="list", formula1='"bear,base,bull"', allow_blank=False)
    ws4.add_data_validation(dv)
    dv.add("B17")
    for j, s in enumerate(("bear", "base", "bull")):
        put(ws4, f"{get_column_letter(2 + j)}18", s, font=HDR_FONT, fill=HDR_FILL, center=True)
    ws4.cell(row=18, column=1).value = "FY29E EBITDA (₹ Cr)"
    ws4.cell(row=18, column=1).font = BOLD
    ws4.cell(row=18, column=1).border = BORDER
    for j in range(3):
        L = get_column_letter(2 + j)
        put(ws4, f"{L}19",
            f"=INDEX($B$14:$D$14,MATCH({L}$18,$B$18:$D$18,0)+{j}*"
            f"0)", font=LINK_FONT, fmt=F_CR, center=True)
    # simpler, correct: pick B14/D14/F14 by matching column header
    for j in range(3):
        L = get_column_letter(2 + j)
        put(ws4, f"{L}19",
            f"=INDEX($B$14:$F$14,MATCH({L}$18,$B$18:$D$18,0)*2-1)",
            font=LINK_FONT, fmt=F_CR, center=True)

    # 2D sensitivity grid
    g0 = 22  # title
    ws4.cell(row=g0, column=1).value = "2D Sensitivity - Net risk-adjusted contribution (₹ Cr)"
    ws4.cell(row=g0, column=1).font = BOLD
    ws4.cell(row=g0 + 1, column=1).value = "CL bps \\ TR bps"
    ws4.cell(row=g0 + 1, column=1).font = HDR_FONT
    ws4.cell(row=g0 + 1, column=1).fill = HDR_FILL
    ws4.cell(row=g0 + 1, column=1).border = BORDER
    for i, tr in enumerate(grid["net_take_rate_bps"]):
        put(ws4, f"{get_column_letter(2 + i)}{g0 + 1}", tr,
            font=HDR_FONT, fill=HDR_FILL, fmt=F_BPS, center=True)
    serv_row = g0 + 2 + len(grid["annualized_credit_loss_bps"])
    for i, cl in enumerate(grid["annualized_credit_loss_bps"]):
        rr = g0 + 2 + i
        put(ws4, f"A{rr}", cl, font=HDR_FONT, fill=HDR_FILL, fmt=F_BPS, center=True)
        for j in range(len(grid["net_take_rate_bps"])):
            L = get_column_letter(2 + j)
            f = (f"='TAM_SAM_SOM_Model'!$B$19*({L}${g0 + 1}-$A{rr}-$B${serv_row})/10000")
            put(ws4, f"{L}{rr}", f, fmt=F_CR)
    c = ws4.cell(row=serv_row, column=1)
    c.value = "Platform-attributable servicing (bps)"
    c.font = BOLD
    put(ws4, f"B{serv_row}", grid["platform_attributable_servicing_bps"],
        font=INPUT_FONT, fmt=F_BPS)
    ws4.cell(row=serv_row, column=1).border = BORDER

    # Margin bridge
    b0 = serv_row + 2
    ws4.cell(row=b0, column=1).value = "Contribution margin bridge (% of blended revenue)"
    ws4.cell(row=b0, column=1).font = BOLD
    for cc, lab in ((1, "Step"), (2, "Lift (pts)"), (3, "Running margin")):
        put(ws4, f"{get_column_letter(cc)}{b0 + 1}", lab,
            font=HDR_FONT, fill=HDR_FILL, center=True)
    labels = ["Payments-only baseline"] + [s["label"] for s in bridge["steps"]]
    for i, lab in enumerate(labels):
        rr = b0 + 2 + i
        c = ws4.cell(row=rr, column=1)
        c.value = lab
        c.font = BOLD
        c.border = BORDER
        if i == 0:
            put(ws4, f"B{rr}", bridge["baseline_pct"] / 100, font=INPUT_FONT, fmt=F_PCT)
            put(ws4, f"C{rr}", f"=B{rr}", fmt=F_PCT)
        else:
            put(ws4, f"B{rr}", bridge["steps"][i - 1]["lift_pct"] / 100,
                font=INPUT_FONT, fmt=F_PCT)
            put(ws4, f"C{rr}", f"=C{rr - 1}+B{rr}", fmt=F_PCT)
    tgt = b0 + 2 + len(labels)
    c = ws4.cell(row=tgt, column=1)
    c.value = "Target blended contribution margin"
    c.font = BOLD
    c.border = BORDER
    put(ws4, f"C{tgt}", f"=C{tgt - 1}", font=LINK_FONT, fmt=F_PCT)

    # Pin document metadata so the workbook is byte-reproducible
    import datetime
    wb.properties.creator = "Vedant Konde"
    wb.properties.lastModifiedBy = "Vedant Konde"
    wb.properties.created = datetime.datetime(2026, 1, 1, 0, 0, 0)
    wb.properties.modified = datetime.datetime(2026, 1, 1, 0, 0, 0)
    os.makedirs(os.path.dirname(XLSX), exist_ok=True)
    wb.save(XLSX)
    _stabilize_zip(XLSX)
    print(f"wrote {XLSX}")


def _stabilize_zip(path):
    """Normalize zip member order/timestamps AND pin docProps/core.xml
    dates so the workbook is byte-identical across runs (openpyxl re-stamps
    `modified` to now on save, so the value written inside the zip must be
    fixed up here)."""
    import re
    FIXED_TS = "2026-01-01T00:00:00Z"
    tmp = path + ".tmp"
    with zipfile.ZipFile(path, "r") as zin:
        names = sorted(zin.namelist())
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for n in names:
                data = zin.read(n)
                if n == "docProps/core.xml":
                    text = data.decode("utf-8")
                    text = re.sub(
                        r"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                        rf"\g<1>{FIXED_TS}\g<2>", text)
                    text = re.sub(
                        r"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                        rf"\g<1>{FIXED_TS}\g<2>", text)
                    text = re.sub(
                        r"(<dc:creator[^>]*>)[^<]*(</dc:creator>)",
                        r"\g<1>Vedant Konde\g<2>", text)
                    data = text.encode("utf-8")
                info = zin.getinfo(n)
                info.date_time = (1980, 1, 1, 0, 0, 0)
                info.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(info, data)
    shutil.move(tmp, path)


if __name__ == "__main__":
    main()
