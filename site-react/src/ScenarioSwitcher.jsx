import { useState } from "react";
import { cr } from "./App.jsx";

const NAMES = [
  ["bear", "Bear"],
  ["base", "Base"],
  ["bull", "Bull"],
];
const COLORS = { bear: "#8a94a6", base: "#0f766e", bull: "#b45309" };

export function ScenarioSwitcher({ data }) {
  const [active, setActive] = useState("base");
  const s = data.scenarios[active];
  const years = s.years;

  const cols = [
    ["MSME disbursement (₹ Cr)"],
    ["Gross credit revenue (₹ Cr)"],
    ["Net credit revenue (₹ Cr)"],
    ["Wealth revenue (₹ Cr)"],
    ["SaaS / payments revenue (₹ Cr)"],
    ["Fixed ops (₹ Cr)"],
    ["Platform EBITDA (₹ Cr)"],
    ["Risk-adj. credit margin"],
  ];
  const series = [
    s.msme_disbursement_cr,
    s.credit_gross_revenue_cr,
    s.credit_net_revenue_cr,
    s.wealth_revenue_cr,
    s.saas_payments_revenue_cr,
    s.fixed_ops_cr,
    s.ebitda_cr,
    s.risk_adjusted_credit_margin_pct,
  ];

  return (
    <section className="card section">
      <div className="section-head">
        <h2>
          Scenario engine — FY27E–FY29E platform EBITDA (base ₹
          {cr(data.verified_outputs.base_fy29_ebitda_cr, 0)} Cr)
        </h2>
        <div className="tabs" role="tablist">
          {NAMES.map(([k, label]) => (
            <button
              key={k}
              role="tab"
              aria-selected={active === k}
              className={"tab" + (active === k ? " tab-active" : "")}
              style={{
                borderColor: active === k ? COLORS[k] : undefined,
                color: active === k ? COLORS[k] : undefined,
              }}
              onClick={() => setActive(k)}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      <div className="scenario-body">
        <table className="data-table scenario-table">
          <thead>
            <tr>
              <th>Line</th>
              {years.map((y) => (
                <th key={y}>{y}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {cols.map(([label], i) => (
              <tr key={label} className={i === 6 ? "row-emph" : ""}>
                <td className="cell-label">{label}</td>
                {years.map((y, j) => (
                  <td key={y}>
                    {i === 7 ? `${series[i][j].toFixed(1)}%` : cr(series[i][j])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>

        <div className="scenario-note">
          <div>
            <span className="pill" style={{ background: COLORS[active] }}>
              {active}
            </span>{" "}
            FY29E EBITDA <strong>₹{cr(s.fy29_ebitda_cr)} Cr</strong>
          </div>
          <div>
            Net credit margin {s.risk_adjusted_credit_margin_pct[0].toFixed(1)}% →{" "}
            {s.risk_adjusted_credit_margin_pct[2].toFixed(1)}% (
            {s.take_rate_bps[0]} bps take, {s.credit_loss_ops_bps[0]} bps credit loss &amp;
            ops)
          </div>
        </div>
      </div>
    </section>
  );
}
