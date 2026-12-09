export function ChartViewer({ charts }) {
  if (!charts.length) {
    return (
      <section className="card section">
        <div className="section-head">
          <h2>Charts</h2>
        </div>
        <div className="banner">
          Chart PNGs not found. Run <code>python src/export_site_data.py</code>{" "}
          after <code>src/generate_charts.py</code> to copy them into{" "}
          <code>site-react/public/charts/</code>.
        </div>
      </section>
    );
  }
  return (
    <section className="section">
      <div className="section-head">
        <h2>Publication-grade charts (300 DPI, from the pipeline)</h2>
      </div>
      <div className="chart-grid">
        {charts.map((c) => (
          <figure className="card chart" key={c.name}>
            <img src={c.src} alt={c.title} loading="lazy" />
            <figcaption>{c.title}</figcaption>
          </figure>
        ))}
      </div>
    </section>
  );
}
