import RealtimeCryptoCard from './RealtimeCryptoCard';
import { useRealtimeCrypto } from '../hooks/useRealtimeCrypto';

function formatTimestamp(timestamp) {
  if (!timestamp) {
    return 'Not updated yet';
  }

  return new Date(timestamp).toLocaleString();
}

export default function LiveTicker() {
  const { data, previousData, isLoading, error, lastUpdated, connectionState } = useRealtimeCrypto({
    transport: import.meta.env.VITE_REALTIME_TRANSPORT || 'polling',
    refreshIntervalMs: Number(import.meta.env.VITE_REALTIME_REFRESH_INTERVAL_MS || 8000),
  });

  const bitcoinPrice = data?.bitcoin?.usd ?? null;
  const ethereumPrice = data?.ethereum?.usd ?? null;
  const previousBitcoin = previousData?.bitcoin?.usd ?? null;
  const previousEthereum = previousData?.ethereum?.usd ?? null;

  return (
    <section className="panel realtime-section">
      <div className="realtime-header">
        <div>
          <p className="eyebrow">Real-Time Features</p>
          <h2>Live Crypto Snapshot</h2>
          <p className="realtime-copy">
            Powered by CoinGecko&apos;s free API with lightweight polling and cache protection to avoid unnecessary
            requests.
          </p>
        </div>
        <div className="realtime-status">
          <span className={`status-pill status-${connectionState}`}>{connectionState}</span>
          <span className="status-meta">{formatTimestamp(lastUpdated)}</span>
        </div>
      </div>

      {error ? <p className="realtime-error">{error}</p> : null}
      {data?.message ? <p className="realtime-warning">{data.message}</p> : null}

      <div className="realtime-grid">
        <RealtimeCryptoCard
          asset="Bitcoin"
          currentPrice={bitcoinPrice}
          previousPrice={previousBitcoin}
          lastUpdated={lastUpdated}
          loading={isLoading}
        />
        <RealtimeCryptoCard
          asset="Ethereum"
          currentPrice={ethereumPrice}
          previousPrice={previousEthereum}
          lastUpdated={lastUpdated}
          loading={isLoading}
        />
      </div>
    </section>
  );
}
