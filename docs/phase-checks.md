# SOP Phase Checks

This project is being built by following `SOP.md` in order.

## Phase 1 - Planning
- Status: Complete
- Check: dataset contains 15,000 rows
- Check: structured schema supports region, category, trend, and KPI analysis
- Check: database choice follows SOP decision rule

## Phase 2 - Data Ingestion and Storage
- Status: Complete
- Check: raw dataset generated at `data/raw/retail_transactions_raw.csv`
- Check: raw row count is 15,000
- Check: automated upload script exists at `scripts/load_to_supabase.py`
- Check: schema exists at `sql/schema.sql`
- Check: primary key is `order_id`
- Check: required typed columns are defined
- Note: cloud upload screenshot must be captured manually after uploading the dataset to GitHub, Google Drive, or Supabase Storage
- Note: ERD/schema screenshot must be captured manually after executing `sql/schema.sql` in Supabase

## Phase 3 - Data Processing
- Status: Complete
- Check: nulls handled in `scripts/clean_dataset.py`
- Check: normalization added through `normalized_sales`
- Check: outliers removed using IQR
- Check: cleaned row count is 14,407 after removing 593 outliers
- Check: cleaned CSV saved to `data/processed/retail_transactions_clean.csv`

## Phase 4 - Analytics
- Status: Complete
- Check: aggregation implemented in KPI service
- Check: grouping implemented in region breakdown
- Check: ranking implemented in top categories
- Check: monthly trend analytics implemented

## Phase 5 - Backend Development
- Status: Complete
- Check: endpoints `/kpis`, `/analytics/top`, `/analytics/trends`, `/data` implemented
- Check: JSON responses returned through FastAPI
- Check: invalid date range handled with HTTP 400
- Check: local backend verification passed through FastAPI test client

## Phase 6 - Frontend Dashboard
- Status: Complete
- Check: KPI cards implemented
- Check: bar chart implemented
- Check: line chart implemented
- Check: pie chart implemented
- Check: dropdown and date filters implemented
- Check: responsive layout included
- Check: Vite production build completed successfully

## Phase 7 - Deployment
- Status: Ready
- Check: environment variable examples included
- Check: Render and Vercel instructions documented
- Note: actual deployment requires user-owned free-tier accounts

## Phase 8 - Documentation
- Status: Complete
- Check: `README.md` created
- Check: technical report created
- Check: architecture flow documented
