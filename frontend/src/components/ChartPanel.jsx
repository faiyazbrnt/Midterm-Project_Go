export default function ChartPanel({ title, subtitle, children }) {
  return (
    <section className="panel chart-panel">
      <div className="panel-heading">
        <div>
          <h2>{title}</h2>
          <p>{subtitle}</p>
        </div>
      </div>
      <div className="chart-wrapper">{children}</div>
    </section>
  );
}

