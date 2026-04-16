# Retail Analytics Big Data Mini Application

This project follows the workflow in [SOP.md](./SOP.md) and implements the required architecture:

`ingestion -> storage -> processing -> analytics -> frontend dashboard`

It uses a structured retail transactions dataset with 15,000 rows, a Supabase-ready PostgreSQL schema, a pandas-based data pipeline, a FastAPI backend, and a React dashboard built with Vite and Recharts.

## Phase 1 - Planning

### Dataset
- Dataset file: `data/raw/retail_transactions_raw.csv`
- Dataset type: structured CSV
- Row count: 15,000 generated transaction rows
- Database choice: Supabase PostgreSQL

### Dataset Justification
The selected dataset is a structured retail transactions dataset with 15,000 rows, which makes it large enough for a mini big-data analytics project while still remaining beginner-friendly. Each row represents an order and includes business fields such as order date, region, category, sub-category, quantity, discount, unit price, and sales amount. These columns make it easy to produce useful insights like total revenue, average order value, top-performing categories, regional contribution, and monthly sales trends. The structure is clean and tabular, so Supabase PostgreSQL is the right storage choice under the SOP decision rule. The dataset also supports the full pipeline required by the project: ingestion from CSV, storage in a relational database, cleaning with pandas, business analytics through API endpoints, and frontend visualization with charts and filters. It is practical, understandable, and well suited for an academic fullstack analytics dashboard.

### Phase 1 Check
- [x] Dataset has 10,000+ rows
- [x] Structured fields support aggregation, grouping, and ranking
- [x] Storage decision follows SOP rule: structured data -> Supabase PostgreSQL

## Folder Structure

```text
App Dev-Midterm/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── realtime.py
│   │   │   └── routes.py
│   │   ├── models/
│   │   │   └── schemas.py
│   │   ├── services/
│   │   │   ├── analytics.py
│   │   │   ├── data_loader.py
│   │   │   └── realtime.py
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── main.py
│   ├── .env.example
│   └── requirements.txt
├── data/
│   ├── processed/retail_transactions_clean.csv
│   └── raw/retail_transactions_raw.csv
├── docs/
│   ├── phase-checks.md
│   └── technical-report.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChartPanel.jsx
│   │   │   ├── DataTable.jsx
│   │   │   ├── FilterBar.jsx
│   │   │   ├── LiveTicker.jsx
│   │   │   ├── RealtimeCryptoCard.jsx
│   │   │   └── KpiCard.jsx
│   │   ├── hooks/
│   │   │   └── useRealtimeCrypto.js
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   ├── clean_dataset.py
│   ├── generate_dataset.py
│   └── load_to_supabase.py
├── sql/schema.sql
├── README.md
└── SOP.md
```

## Tech Stack
- Frontend: React + Vite + Recharts
- Backend: FastAPI
- Database: Supabase PostgreSQL
- Data processing: Python + pandas
- Deployment: Vercel and Render

## Features
- Automated CSV dataset generation with 15,000 rows
- Cleaning pipeline for null handling, normalization, and outlier removal
- Supabase-ready schema and loader script
- REST API endpoints for KPIs, rankings, trends, and filtered data
- Real-time crypto prices powered by CoinGecko with polling and websocket support
- Responsive dashboard with KPI cards, bar chart, line chart, pie chart, and filters
- Local CSV fallback for easy demo mode

## Setup Instructions

### 1. Generate and clean the dataset

```bash
python scripts/generate_dataset.py
python scripts/clean_dataset.py
```

### 2. Backend setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

The backend runs on `http://127.0.0.1:8000`.

### 3. Frontend setup

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

The frontend runs on `http://127.0.0.1:5173`.

### 4. Optional Supabase storage
1. Create a free Supabase project.
2. Run the SQL in `sql/schema.sql`.
3. Set `SUPABASE_DB_URL` in your environment.
4. Load cleaned data:

```bash
python scripts/load_to_supabase.py
```

5. In `backend/.env`, change:

```env
DATA_SOURCE_MODE=supabase
PHP_PER_USD=58.50
```

## API Endpoints
- `GET /health`
- `GET /meta`
- `POST /refresh`
- `GET /kpis`
- `GET /analytics/top`
- `GET /analytics/trends`
- `GET /analytics/regions`
- `GET /data`
- `GET /realtime/crypto`
- `WS /ws/crypto`

## Real-Time Features

The dashboard now includes a separate live data section for crypto prices so the static retail analytics and real-time market data stay cleanly separated.

### Data Source
- Provider: CoinGecko free public API
- Endpoint: `https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd`
- Assets tracked: Bitcoin and Ethereum

### Update Mechanism
- Backend: `GET /realtime/crypto` fetches live prices through an async service in `backend/app/services/realtime.py`
- Cache: in-memory TTL cache is enabled to reduce unnecessary upstream calls
- Frontend: `src/hooks/useRealtimeCrypto.js` polls every 8 seconds by default
- Optional push updates: `WS /ws/crypto` is available for websocket-based live updates
- Display: the frontend converts the CoinGecko USD feed to PHP for a Philippines-localized UI

### Limitations
- CoinGecko is a free public API, so rate limits can apply
- The backend returns cached data when available if CoinGecko is slow, unavailable, or rate-limited
- If no cached value exists yet, the API returns a fallback message and `null` prices instead of hard failing the dashboard
- Update cadence is intentionally lightweight to avoid excessive requests and to stay friendly to free-tier usage

## Sample API Responses

### `GET /kpis`

```json
{
  "total_orders": 14381,
  "total_revenue": 93437005.66,
  "average_order_value": 6497.25,
  "active_regions": 9,
  "average_discount": 0.1516
}
```

### `GET /analytics/top`

```json
{
  "items": [
    {
      "category": "Electronics",
      "revenue": 28383467.97,
      "orders": 2693,
      "average_quantity": 4.15
    }
  ]
}
```

### `GET /analytics/trends`

```json
{
  "items": [
    {
      "period": "2024-01",
      "revenue": 2535835.57,
      "orders": 418
    }
  ]
}
```

### `GET /data?region=NCR&limit=2`

```json
{
  "total": 3742,
  "items": [
    {
      "order_id": "ORD-02728",
      "order_date": "2026-12-31",
      "customer_id": "CUST-4981",
      "region": "NCR",
      "category": "Home Goods",
      "sub_category": "Cookware Set",
      "product_name": "Cookware Set Plus",
      "quantity": 8,
      "unit_price": 164.86,
      "discount": 0.28,
      "sales_amount": 949.59,
      "normalized_sales": 0.0395,
      "shipping_days": 6,
      "payment_method": "GCash"
    }
  ]
}
```

### `GET /realtime/crypto`

```json
{
  "bitcoin": { "usd": 64000 },
  "ethereum": { "usd": 3100 },
  "timestamp": "2026-04-16T14:20:00+00:00"
}
```

## Verification Notes
- Raw dataset generated locally: 15,000 rows
- Clean dataset produced locally: 14,381 rows
- Backend endpoints verified locally with FastAPI test calls
- Frontend production build verified with `npm run build`
- `pandas` is still the intended processing library under the SOP, but this repo also includes a standard-library fallback so the project remains runnable on Python 3.14 environments where `pandas` wheels are not yet available

## Deployment Notes

### Live URLs
- Backend: [https://midterm-project-go.onrender.com](https://midterm-project-go.onrender.com)
- Frontend: [https://midterm-project-go.vercel.app](https://midterm-project-go.vercel.app)

### Render
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Vercel
- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Environment variable: `VITE_API_BASE_URL`
- Optional environment variables: `VITE_REALTIME_TRANSPORT`, `VITE_REALTIME_REFRESH_INTERVAL_MS`
- Optional environment variable: `VITE_USD_TO_PHP_RATE`

## SOP Phase Checks
Detailed SOP progress and validation notes are in [docs/phase-checks.md](./docs/phase-checks.md).

## Final Verification
- Raw dataset generated: 15,000 rows
- Clean dataset generated: 14,381 rows
- Backend deployed and verified on Render
- Frontend deployed and verified on Vercel
- API integration confirmed between frontend and backend
