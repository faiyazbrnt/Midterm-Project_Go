export default function KpiCard({ label, value, accent }) {
  return (
    <article className="kpi-card">
      <span className="kpi-accent" style={{ background: accent }} />
      <p className="kpi-label">{label}</p>
      <h3 className="kpi-value">{value}</h3>
    </article>
  );
}

