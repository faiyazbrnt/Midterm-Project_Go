const PHP_PER_USD = Number(import.meta.env.VITE_USD_TO_PHP_RATE || 58.5);

function formatPeso(value) {
  return new Intl.NumberFormat('en-PH', {
    style: 'currency',
    currency: 'PHP',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value);
}

function toPeso(value) {
  if (value === null || value === undefined) {
    return null;
  }

  return value * PHP_PER_USD;
}

function buildTrend(current, previous) {
  if (current === null || current === undefined || previous === null || previous === undefined) {
    return { label: '- No prior update', className: 'trend-neutral' };
  }

  if (current > previous) {
    return { label: '^ Up', className: 'trend-up' };
  }

  if (current < previous) {
    return { label: 'v Down', className: 'trend-down' };
  }

  return { label: '- Flat', className: 'trend-neutral' };
}

export default function RealtimeCryptoCard({ asset, currentPrice, previousPrice, lastUpdated, loading }) {
  const pesoPrice = toPeso(currentPrice);
  const pesoPrevious = toPeso(previousPrice);
  const trend = buildTrend(pesoPrice, pesoPrevious);

  return (
    <article className="realtime-card">
      <div className="realtime-card-topline">
        <div>
          <p className="realtime-asset-name">{asset}</p>
          <p className="realtime-asset-meta">CoinGecko live price converted to PHP</p>
        </div>
        <span className={`trend-pill ${trend.className}`}>{trend.label}</span>
      </div>

      <h3 className="realtime-price">{loading ? 'Loading...' : formatPeso(pesoPrice)}</h3>

      <p className="realtime-footnote">
        {lastUpdated ? `Updated ${new Date(lastUpdated).toLocaleTimeString()}` : 'Waiting for the first update'}
      </p>
    </article>
  );
}
