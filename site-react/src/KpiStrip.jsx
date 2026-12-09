export function KpiStrip({ items }) {
  return (
    <section className="kpi-strip" aria-label="Key verified outcomes">
      {items.map((k) => (
        <div className="kpi" key={k.label}>
          <div className="kpi-value">{k.value}</div>
          <div className="kpi-label">{k.label}</div>
          {k.sub && <div className="kpi-sub">{k.sub}</div>}
        </div>
      ))}
    </section>
  );
}
