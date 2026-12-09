import { useState } from "react";
import { ORDER, cr } from "./App.jsx";

export function ArchetypeTabs({ data }) {
  const [active, setActive] = useState(ORDER[0]);
  const meta = data.archetypes[active];
  const pl = data.pl[active];
  const ue = data.unit_economics[active];

  const rows = [
    ["Revenue", pl.revenue_cr.map((v) => `₹${cr(v)} Cr`).join(" · ")],
    ["YoY revenue growth", pl.yoy_revenue_growth_pct.map((v) => `${v.toFixed(1)}%`).join(" · ")],
    ["Contribution margin", pl.contribution_margin_pct.map((v) => `${v.toFixed(1)}%`).join(" · ")],
    ["EBITDA", pl.ebitda_cr.map((v) => `₹${cr(v)} Cr`).join(" · ")],
    ["EBITDA margin", pl.ebitda_margin_pct.map((v) => `${v.toFixed(1)}%`).join(" · ")],
    ["Credit cost (₹ Cr)", pl.credit_cost_provisions_cr.map((v) => cr(v)).join(" · ")],
    ["Gross / net take rate", `${ue.gross_take_rate_bps.toFixed(1)} / ${ue.net_take_rate_bps.toFixed(1)} bps`],
    ["Cost-to-income", `${ue.cost_to_income_ratio_pct.toFixed(1)}%`],
    ["Blended CAC", `₹${ue.blended_cac_inr.toLocaleString("en-IN")}`],
    ["CAC payback", `${ue.cac_payback_months.toFixed(1)} months`],
    ["LTV (3-yr) / CAC", `₹${ue.ltv_3yr_inr.toLocaleString("en-IN")} · ${ue.ltv_to_cac.toFixed(2)}x`],
    ["Risk-adjusted net spread", `${ue.risk_adjusted_net_spread_bps.toFixed(0)} bps`],
  ];

  return (
    <section className="card section">
      <div className="section-head">
        <h2>Archetype benchmark — FY24 · FY25 · FY26 + FY26 unit economics</h2>
        <div className="tabs" role="tablist">
          {ORDER.map((k) => (
            <button
              key={k}
              role="tab"
              aria-selected={active === k}
              className={"tab" + (active === k ? " tab-active" : "")}
              style={{
                borderColor: active === k ? data.archetypes[k].color : undefined,
                color: active === k ? data.archetypes[k].color : undefined,
              }}
              onClick={() => setActive(k)}
            >
              {data.archetypes[k].short}
            </button>
          ))}
        </div>
      </div>

      <div className="arch-body">
        <div className="arch-model">
          <div className="arch-tag" style={{ background: meta.color }}>
            {meta.label}
          </div>
          <p>{meta.model}</p>
        </div>

        <div className="arch-grid">
          <table className="data-table">
            <thead>
              <tr>
                <th>Metric</th>
                <th>FY24 · FY25 · FY26</th>
              </tr>
            </thead>
            <tbody>
              {rows.slice(0, 6).map(([k, v]) => (
                <tr key={k}>
                  <td className="cell-label">{k}</td>
                  <td>{v}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <table className="data-table">
            <thead>
              <tr>
                <th>Unit economics (FY26)</th>
                <th>Value</th>
              </tr>
            </thead>
            <tbody>
              {rows.slice(6).map(([k, v]) => (
                <tr key={k}>
                  <td className="cell-label">{k}</td>
                  <td>{v}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
