import { useEffect, useState } from 'react';
import {
  BarChart,
  Bar,
  CartesianGrid,
  Cell,
  Legend,
  LineChart,
  Line,
  PieChart,
  Pie,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import ChartPanel from './components/ChartPanel';
import DataTable from './components/DataTable';
import FilterBar from './components/FilterBar';
import LiveTicker from './components/LiveTicker';
import KpiCard from './components/KpiCard';
import { api } from './services/api';

const COLORS = ['#dc6b2f', '#2c6e62', '#185adb', '#e0a100', '#6d2e46'];

const initialFilters = {
  region: '',
  category: '',
  start_date: '',
  end_date: '',
};

function formatCurrency(value) {
  return new Intl.NumberFormat('en-PH', {
    style: 'currency',
    currency: 'PHP',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(Number(value));
}

function formatCurrencyShort(value) {
  return new Intl.NumberFormat('en-PH', {
    style: 'currency',
    currency: 'PHP',
    notation: 'compact',
    maximumFractionDigits: 1,
  }).format(Number(value));
}

export default function App() {
  const [filters, setFilters] = useState(initialFilters);
  const [meta, setMeta] = useState({
    filters: { regions: [], categories: [] },
    date_range: { min_date: '', max_date: '' },
  });
  const [dashboard, setDashboard] = useState({
    kpis: null,
    top: [],
    trends: [],
    regions: [],
    table: [],
    total: 0,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;

    async function bootstrap() {
      try {
        const metaResponse = await api.getMeta();
        if (active) {
          setMeta(metaResponse);
        }
      } catch (requestError) {
        if (active) {
          setError(requestError.message);
        }
      }
    }

    bootstrap();
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      setLoading(true);
      setError('');

      try {
        const [kpis, top, trends, regions, table] = await Promise.all([
          api.getKpis(filters),
          api.getTopCategories(filters),
          api.getTrends(filters),
          api.getRegions(filters),
          api.getData({ ...filters, limit: 12 }),
        ]);

        if (active) {
          setDashboard({
            kpis,
            top: top.items,
            trends: trends.items,
            regions: regions.items,
            table: table.items,
            total: table.total,
          });
        }
      } catch (requestError) {
        if (active) {
          setError(requestError.message);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    loadDashboard();
    return () => {
      active = false;
    };
  }, [filters]);

  function handleFilterChange(key, value) {
    setFilters((current) => ({ ...current, [key]: value }));
  }

  return (
    <main className="app-shell">
      <section className="hero">
        <div>
          <p className="eyebrow">Big Data Mini Application</p>
          <h1>Retail Analytics Dashboard</h1>
          <p className="hero-copy">
            End-to-end analytics flow following the SOP: ingestion, storage, processing, analytics, and a responsive
            frontend dashboard.
          </p>
        </div>
        <div className="hero-badge">
          <span>{dashboard.total.toLocaleString()} filtered rows</span>
        </div>
      </section>

      <LiveTicker />

      <FilterBar
        filters={filters}
        options={meta.filters}
        dateRange={meta.date_range}
        onChange={handleFilterChange}
      />

      {error ? <section className="panel error-panel">{error}</section> : null}

      {loading || !dashboard.kpis ? (
        <section className="panel loading-panel">Loading dashboard data...</section>
      ) : (
        <>
          <section className="kpi-grid">
            <KpiCard label="Total Orders" value={dashboard.kpis.total_orders.toLocaleString()} accent="#dc6b2f" />
            <KpiCard label="Revenue" value={formatCurrency(dashboard.kpis.total_revenue)} accent="#2c6e62" />
            <KpiCard
              label="Avg Order Value"
              value={formatCurrency(dashboard.kpis.average_order_value)}
              accent="#185adb"
            />
            <KpiCard label="Active Regions" value={dashboard.kpis.active_regions} accent="#e0a100" />
          </section>

          <section className="chart-grid">
            <ChartPanel title="Top Categories" subtitle="Ranking analytics from GET /analytics/top">
              <ResponsiveContainer width="100%" height={320}>
                <BarChart data={dashboard.top}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="category" />
                  <YAxis tickFormatter={formatCurrencyShort} />
                  <Tooltip formatter={(value) => [formatCurrency(value), 'Revenue']} />
                  <Legend />
                  <Bar dataKey="revenue" fill="#dc6b2f" radius={[10, 10, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </ChartPanel>

            <ChartPanel title="Monthly Trends" subtitle="Trend analytics from GET /analytics/trends">
              <ResponsiveContainer width="100%" height={320}>
                <LineChart data={dashboard.trends}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="period" />
                  <YAxis tickFormatter={formatCurrencyShort} />
                  <Tooltip formatter={(value) => [formatCurrency(value), 'Revenue']} />
                  <Legend />
                  <Line type="monotone" dataKey="revenue" stroke="#185adb" strokeWidth={3} />
                </LineChart>
              </ResponsiveContainer>
            </ChartPanel>

            <ChartPanel title="Revenue by Region" subtitle="Grouping analytics by region">
              <ResponsiveContainer width="100%" height={320}>
                <PieChart>
                  <Pie
                    data={dashboard.regions}
                    dataKey="revenue"
                    nameKey="region"
                    outerRadius={110}
                    innerRadius={55}
                    paddingAngle={3}
                  >
                    {dashboard.regions.map((entry, index) => (
                      <Cell key={entry.region} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value) => [formatCurrency(value), 'Revenue']} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </ChartPanel>
          </section>

          <DataTable rows={dashboard.table} />
        </>
      )}
    </main>
  );
}

