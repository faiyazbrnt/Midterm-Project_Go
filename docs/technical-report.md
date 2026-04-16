# Technical Report

## Architecture

`Dataset -> Cloud Storage -> Supabase PostgreSQL -> pandas Cleaning -> FastAPI Analytics API -> React Dashboard`

## Dataset Summary
- Name: Retail Transactions Dataset
- Format: CSV
- Size: 15,000 rows
- Business theme: e-commerce and retail operations

## Storage Design
The dataset is structured and relational, so Supabase PostgreSQL is the correct choice under the SOP rules. The `retail_transactions` table stores each order as one row with typed business columns, making it easy to query revenue, order volume, category performance, and regional trends.

## Data Cleaning Process
- Missing `payment_method` values are filled with `Unknown`
- Missing `discount` values are filled with the median discount
- Outliers are removed from `sales_amount` using the IQR method
- `sales_amount` is normalized with Min-Max scaling into `normalized_sales`

## Analytics Implemented

### 1. Aggregation
- Endpoint: `GET /kpis`
- Metrics: total orders, total revenue, average order value, active regions, average discount

### 2. Grouping
- Endpoint: `GET /analytics/regions`
- Insight: compare revenue contribution across business regions

### 3. Ranking
- Endpoint: `GET /analytics/top`
- Insight: identify top-performing categories by revenue and order count

### 4. Trend Analysis
- Endpoint: `GET /analytics/trends`
- Insight: monitor monthly revenue and order movement over time

## Challenges
- Keeping the app runnable without requiring every evaluator to provision a cloud database first
- Designing the app so it satisfies Supabase storage requirements while still supporting a local demo path
- Creating analytics that are meaningful but still beginner-friendly

## Learnings
- A clear pipeline produces better results than adding unnecessary backend complexity
- Data cleaning has a direct impact on dashboard credibility
- Separating services, routes, and UI components makes the project easier to extend and debug
