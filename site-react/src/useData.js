import { useEffect, useState } from "react";

// Loads public/data.json (produced by src/export_site_data.py) and the six
// pipeline chart PNGs. Nothing here recomputes a number - the dashboard is
// a presentation layer over outputs/benchmark_metrics.json.
export default function useData() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch("data.json")
      .then((r) => {
        if (!r.ok) throw new Error("data.json: " + r.status);
        return r.json();
      })
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);

  return { data, error };
}

export function useCharts(data) {
  if (!data) return [];
  const prefix = data.charts.path_prefix || "charts/";
  return (data.charts.files || []).map((f) => ({
    name: f,
    src: prefix + f,
    title: chartTitle(f),
  }));
}

const TITLES = {
  margin_bridge_waterfall: "Contribution Margin Bridge (38% to 54%)",
  tam_sam_som_funnel: "India MSME Digital-Credit TAM / SAM / SOM",
  competitive_2x2_matrix: "Distribution Moat vs Risk-Adjusted Yield",
  unit_economics_comparison: "Normalized FY26 Unit Economics",
  scenario_ebitda_fan: "Bear / Base / Bull FY29E EBITDA Fan",
  horizon_roadmap: "3-Horizon Implementation Roadmap",
};

function chartTitle(file) {
  const key = file.replace(".png", "");
  return TITLES[key] || key;
}
