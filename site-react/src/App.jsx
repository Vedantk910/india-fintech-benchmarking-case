import { useMemo, useState } from "react";
import useData, { useCharts } from "./useData";
import { KpiStrip } from "./KpiStrip.jsx";
import { ArchetypeTabs } from "./ArchetypeTabs.jsx";
import { ScenarioSwitcher } from "./ScenarioSwitcher.jsx";
import { ChartViewer } from "./ChartViewer.jsx";

export const ORDER = [
  "Payments_Led_Ecosystem",
  "Diversified_NBFC",
  "Digital_Marketplace",
];

export function cr(v, nd = 1) {
  return new Intl.NumberFormat("en-IN", {
    minimumFractionDigits: 0,
    maximumFractionDigits: nd,
  }).format(v);
}

export default function App() {
  const { data, error } = useData();
  if (error) {
    return (
      <div className="page">
        <div className="banner banner-error">
          Could not load <code>data.json</code> ({error}). Run
          <code> python src/export_site_data.py</code> first, then serve the
          <code>site-react/public</code> directory.
        </div>
      </div>
    );
  }
  if (!data) {
    return (
      <div className="page">
        <div className="banner">Loading pipeline data…</div>
      </div>
    );
  }
  return <Shell data={data} />;
}

function Shell({ data }) {
  const charts = useCharts(data);
  const v = data.verified_outputs;
  const bridge = data.margin_bridge;
  const funnel = data.msme_credit_funnel;
  const peakLtv = Math.max(
    ...Object.values(data.unit_economics).map((d) => d.ltv_to_cac)
  );

  const kpis = useMemo(
    () => [
      {
        value: `₹ ${cr(v.base_fy29_ebitda_cr, 0)} Cr`,
        label: "FY29E base-case platform EBITDA",
        sub: `bear ₹${cr(v.bear_fy29_ebitda_cr, 0)} · bull ₹${cr(
          v.bull_fy29_ebitda_cr,
          0
        )} Cr`,
      },
      {
        value: `${bridge.baseline_pct.toFixed(0)}% → ${bridge.target_blended_margin_pct.toFixed(
          0
        )}%`,
        label: "Blended contribution-margin bridge",
        sub: "SaaS + MSME co-lending + wealth, less provisions & ops",
      },
      {
        value: `₹ ${cr(v.som_net_contribution_cr)} Cr`,
        label: "3-yr SOM risk-adjusted net contribution",
        sub: `₹${cr(funnel.som_revenue_pool_cr)} Cr revenue pool at ${funnel.platform_take_rate_bps} bps`,
      },
      {
        value: `${peakLtv.toFixed(1)}x`,
        label: "Peak LTV / CAC (across archetypes)",
        sub: "FY26 blended per-customer economics",
      },
    ],
    [data]
  );

  return (
    <div className="page">
      <header className="hero">
        <div className="hero-kicker">
          BCN-style CDD · Normalization · Market Entry — India Digital Finance
        </div>
        <h1>India FinTech Benchmarking &amp; Market-Entry Dashboard</h1>
        <p className="hero-sub">
          Three documented Indian BFSI archetypes (FY24–FY26) normalized into
          one deterministic model. Every figure on this page is computed by
          the pipeline into{" "}
          <code>outputs/benchmark_metrics.json</code> — none is typed by hand.
        </p>
        <div className="hero-meta">
          <span>Author: Vedant Konde</span>
          <span>Seed {data.seed}</span>
          <span>INR Cr unless noted</span>
        </div>
      </header>

      <KpiStrip items={kpis} />

      <ArchetypeTabs data={data} />
      <ScenarioSwitcher data={data} />
      <ChartViewer charts={charts} />

      <footer className="foot">
        <div>
          Author: <strong>Vedant Konde</strong> ·{" "}
          <a
            href="https://github.com/Vedantk910/india-fintech-benchmarking-case"
            target="_blank"
            rel="noreferrer"
          >
            github.com/Vedantk910/india-fintech-benchmarking-case
          </a>
        </div>
        <div>
          Figures trace to <code>benchmark_metrics.json</code>; archetypes are
          documented benchmarks, not BSE/NSE filings — see{" "}
          <code>[VERIFY_BSE_FILING]</code> slots in <code>data/filings_inputs.json</code>.
        </div>
      </footer>
    </div>
  );
}
