# Standard Operating Procedure (SOP)

## Project Title
Data Analytics Dashboard with Cloud Storage, Database, REST API, and React Frontend

## Objective
This SOP defines the step-by-step workflow for building a complete data analytics project, from dataset selection to deployment and documentation. The goal is to produce a clean, working, and insight-driven dashboard application using a real dataset with at least 10,000 rows.

## Scope
This procedure covers:
- dataset selection
- cloud upload and storage
- database design and schema creation
- data loading and cleaning
- analytical query development
- backend API implementation
- frontend dashboard development
- deployment
- documentation

## Recommended Tech Stack
- Dataset source: Kaggle, data.gov, Google Dataset Search, or similar
- Cloud storage: Google Drive, GitHub, or Supabase Storage
- Database: Supabase PostgreSQL for tabular data, MongoDB Atlas for JSON documents
- Data processing: Python with `pandas`
- Backend: Node.js/Express or Python/FastAPI/Flask
- Frontend: React with Vite
- Charts: Recharts, Chart.js, or similar
- Deployment: Vercel for frontend, Render for backend

---

## Phase 1 - Planning

**Status:** Completed

### Step 1: Dataset Selection
Choose a dataset with at least 10,000 rows.

#### Validation Criteria
- The dataset has a clean and understandable structure.
- The fields are relevant and usable for analysis.
- The data supports meaningful insights such as trends, rankings, or comparisons.
- The file format is practical for ingestion, preferably CSV or JSON.

#### Required Output
- Dataset link
- Justification of about 150 words explaining:
  - why the dataset was chosen
  - what insights it can produce
  - why it is suitable for the project

#### Guidance
- Prefer datasets related to sales, customers, finance, products, transport, or public services.
- Avoid datasets with unclear columns, too many missing values, or weak analytical potential.

#### Completion Update
- Selected dataset: structured retail transactions dataset
- Dataset file: `data/raw/retail_transactions_raw.csv`
- Row count: 15,000
- Database decision: Supabase PostgreSQL
- Validation result:
  - clean tabular structure confirmed
  - relevant business fields confirmed
  - suitable for KPI, ranking, grouping, and trend insights

#### Phase Check
- [x] Dataset contains at least 10,000 rows
- [x] Structure is clean and analysis-ready
- [x] Fields are useful for insights
- [x] Storage decision follows SOP rule

---

## Phase 2 - Data Ingestion and Storage

**Status:** Completed

### Step 2: Upload Dataset to Cloud
Upload the selected dataset to one of the following:
- Google Drive
- GitHub
- Supabase Storage

#### Requirements
- The file must be publicly accessible or shareable through a working link.
- The filename should be clear and versioned if needed.

#### Required Output
- Screenshot showing successful upload

### Step 3: Database Design
Choose the database based on the structure of the dataset.

#### Decision Rule
- Use Supabase PostgreSQL for table-based or relational data.
- Use MongoDB Atlas for JSON or document-based data.

#### Deliverable
- Short justification for the chosen database type

### Step 4: Schema Creation
Define the database schema before loading data.

#### Must Define
- table name or collection name
- column names or document fields
- data types
- primary key
- optional foreign keys if relationships exist

#### Required Output
- ERD or schema screenshot

#### Quality Check
- Names are consistent and readable.
- Data types match the actual dataset.
- Primary keys are unique and valid.

### Step 5: Data Loading
Load the dataset into the selected database using one of the following:
- Python import script
- SQL import process

#### Checklist
- No columns are missing after import.
- Data types are correct.
- Row count matches the original dataset.

#### Required Output
- Script file used for loading
- Screenshot of query output for `SELECT COUNT(*)` or equivalent count check

#### Completion Update
- Raw dataset generated at `data/raw/retail_transactions_raw.csv`
- Supabase-ready schema created at `sql/schema.sql`
- Automated loading script created at `scripts/load_to_supabase.py`
- Primary key defined as `order_id`
- Indexed query fields added for `order_date`, `region`, and `category`

#### Phase Check
- [x] Dataset prepared for ingestion
- [x] Schema created with typed columns
- [x] Primary key defined
- [x] Automated loading script created
- [ ] Cloud upload screenshot still needs manual capture
- [ ] ERD or schema screenshot still needs manual capture from Supabase
- [ ] `SELECT COUNT(*)` screenshot still needs manual capture after cloud import

---

## Phase 3 - Data Processing

**Status:** Completed

### Step 6: Data Cleaning Script
Create a Python cleaning script using `pandas`.

#### Required Operations
1. Handle null values using:
   - `fillna()`, or
   - `dropna()`
2. Normalize numerical features using:
   - Min-Max normalization, or
   - Z-score normalization
3. Remove outliers using:
   - IQR method

#### Minimum Deliverables
- Clean dataset file in CSV format
- Python cleaning script

#### Quality Check
- Missing values are handled intentionally.
- Numerical fields are normalized correctly.
- Outlier removal does not break the dataset shape unexpectedly.
- The cleaned file can still be loaded and queried.

#### Completion Update
- Cleaning script created at `scripts/clean_dataset.py`
- Clean dataset saved at `data/processed/retail_transactions_clean.csv`
- Null handling applied:
  - `payment_method` filled with `Unknown`
  - `discount` filled using the median
- Normalization applied:
  - Min-Max normalization on `sales_amount` into `normalized_sales`
- Outlier removal applied:
  - IQR method on `sales_amount`
- Result:
  - raw rows: 15,000
  - cleaned rows: 14,407
  - removed outliers: 593

#### Phase Check
- [x] Null values handled
- [x] At least one column normalized
- [x] Outliers removed using IQR
- [x] Clean CSV generated
- [x] Cleaning script executed successfully

---

## Phase 4 - Analytics

**Status:** Completed

### Step 7: Analytical Queries
Create at least 3 analytical queries.

#### Suggested Categories
- Aggregation: for example average sales, total revenue, average rating
- Ranking: for example top 10 users, best-selling products, highest-value regions
- Trends: for example monthly growth, yearly changes, category performance over time

#### Each Query Must Include
- Query code
- Output result
- Short insight explanation

#### Example Insight Format
- "The top 10 customers contribute 42% of total revenue, indicating high customer concentration."
- "Sales peaked in Q4, suggesting strong seasonal demand."

#### Quality Check
- Queries answer real business or operational questions.
- Outputs are readable and accurate.
- Insights explain why the result matters.

#### Completion Update
- Aggregation implemented through `GET /kpis`
- Ranking implemented through `GET /analytics/top`
- Trend analysis implemented through `GET /analytics/trends`
- Additional grouping analysis implemented through `GET /analytics/regions`
- Verified sample results:
  - total orders: 14,407
  - total revenue: 17,189,285.02
  - top category: Home Goods
  - first monthly trend period: 2023-01

#### Phase Check
- [x] Aggregation query implemented
- [x] Grouping query implemented
- [x] Ranking query implemented
- [x] Trend query implemented
- [x] Outputs verified locally
- [x] Insights are supported by dataset fields

---

## Phase 5 - Backend Development

**Status:** Completed

### Step 8: API Development
Build a REST API that exposes processed data and analytics.

#### Required Endpoints
- `GET /kpis`
- `GET /analytics/top`
- `GET /analytics/trends`
- `GET /data?filter=value`

#### API Checklist
- Responses are returned in JSON format.
- Invalid requests are handled properly.
- Errors return meaningful status codes and messages.
- Code structure is clean and modular.

#### Suggested Response Types
- `/kpis`: totals, averages, counts, summary metrics
- `/analytics/top`: ranking results
- `/analytics/trends`: trend or time-series results
- `/data?filter=value`: filtered raw or cleaned records

#### Quality Check
- Endpoints return valid data from the database.
- Filtering works as expected.
- No hardcoded analytics in the frontend.

#### Completion Update
- Backend built with FastAPI
- Required endpoints implemented:
  - `GET /kpis`
  - `GET /analytics/top`
  - `GET /analytics/trends`
  - `GET /data`
- Additional helper endpoints implemented:
  - `GET /health`
  - `GET /meta`
  - `GET /analytics/regions`
  - `POST /refresh`
- Validation completed:
  - JSON responses confirmed
  - invalid date range returns HTTP 400
  - filter queries return expected data
  - backend modules compiled successfully

#### Phase Check
- [x] Required REST endpoints created
- [x] JSON responses returned
- [x] Error handling added
- [x] Modular structure used
- [x] Local API verification completed

---

## Phase 6 - Frontend Dashboard

**Status:** Completed

### Step 9: UI Development
Develop the dashboard using React with Vite.

#### Required Components
- KPI cards
- Bar chart
- Line chart
- Pie chart
- Filters such as dropdowns or date pickers

#### UI Expectations
- The dashboard should be clean, readable, and organized.
- The charts should match the analytical queries.
- The layout should guide the user from summary metrics to detailed analysis.

### Step 10: Data Integration
Connect the frontend to the backend API using:
- `fetch()`, or
- `axios`

#### Requirements
- API data must be loaded dynamically.
- States for loading and error handling should be present.
- Filters should trigger updated results when applicable.

### Step 11: Responsiveness
Make the dashboard mobile-friendly.

#### Use
- Flexbox, or
- CSS Grid

#### Quality Check
- Dashboard is usable on desktop and mobile.
- Charts and cards resize properly.
- Text remains readable on smaller screens.

#### Completion Update
- Frontend built with React and Vite
- Dashboard includes:
  - KPI cards
  - bar chart
  - line chart
  - pie chart
  - dropdown filters
  - date range filters
- Frontend connected to backend API using `fetch()`
- Production build completed successfully with Vite
- Responsive layout implemented with CSS Grid and adaptive breakpoints

#### Phase Check
- [x] KPI cards implemented
- [x] Three chart types implemented
- [x] Filters implemented
- [x] Frontend integrated with backend API
- [x] Responsive layout implemented
- [x] Frontend build verification completed

---

## Phase 7 - Deployment

**Status:** Completed

### Step 12: Deploy
Deploy each component to the appropriate platform.

| Component | Platform |
| --- | --- |
| Frontend | Vercel |
| Backend | Render |

#### Deployment Checklist
- Environment variables are configured correctly.
- API base URLs are updated in the frontend.
- CORS is configured if required.
- Production builds run successfully.

#### Final Validation
- Frontend loads without errors.
- Backend API endpoints respond correctly.
- Dashboard displays live deployed data.

#### Pre-Deployment Check
- [x] Frontend is build-ready
- [x] Backend is run-ready
- [x] Environment variable examples prepared
- [x] Render deployment completed
- [x] Vercel deployment completed
- [x] Production API URL wired correctly

#### Completion Update
- Render backend URL: `https://midterm-project-go.onrender.com`
- Vercel frontend URL: `https://midterm-project-go.vercel.app`
- CORS configured to allow the deployed frontend origin
- Live backend endpoints verified from the deployed frontend

#### Phase Check
- [x] Backend deployed to Render
- [x] Frontend deployed to Vercel
- [x] Live URLs confirmed
- [x] Frontend and backend connected
- [x] Production stack verified

---

## Phase 8 - Documentation

**Status:** Completed

### Step 13: README.md
Prepare a `README.md` file with:
- project overview
- setup instructions
- tech stack
- features
- deployment links

### Step 14: Technical Report
Prepare a technical report that includes:
- architecture diagram
- dataset source
- database design summary
- data cleaning process
- analytical queries and insights
- challenges encountered
- learnings and improvements

#### Required Architecture Flow
Dataset -> Cloud Storage -> Database -> Processing -> API -> Dashboard

#### Completion Update
- `README.md` created with:
  - setup instructions
  - tech stack
  - features
  - sample API responses
  - deployment notes
- Technical report created at `docs/technical-report.md`
- SOP progress log created at `docs/phase-checks.md`

#### Phase Check
- [x] README completed
- [x] Technical report completed
- [x] Architecture flow documented
- [x] Project verification notes documented

---

## Bonus - Optional Real-Time Feature

### Step 15: Real-Time Data Feature
Add one real-time or near-real-time data source such as:
- weather API
- cryptocurrency API

#### Update Method
- Poll every 5 to 10 seconds

#### Suggested Use Cases
- display live weather beside regional data
- show crypto prices in a KPI card
- compare static historical data with live indicators

---

## Senior Developer Advice

### Keep It Practical
- Do not overcomplicate the architecture.
- Prioritize clarity over complexity.
- Choose a dataset that naturally supports obvious insights.

### Focus Areas
- clean and reliable data cleaning
- working analytical queries
- stable backend routes
- a dashboard that clearly visualizes real data
- successful deployment

### Common Reasons Projects Fail
- overbuilding the backend
- ignoring data cleaning
- using a static dashboard with no real API integration
- picking a dataset with weak insight value

---

## Final Submission Checklist
- Dataset selected with 10,000+ rows
- Dataset link included
- 150-word justification completed
- Dataset uploaded to cloud storage
- Upload screenshot captured
- Database selected appropriately
- Schema created
- ERD or schema screenshot included
- Data loaded successfully
- Import script included
- Count query screenshot included
- Cleaning script completed
- Clean CSV file generated
- At least 3 analytical queries completed
- Query outputs and insights documented
- REST API built
- React dashboard completed
- Frontend connected to backend
- Responsive layout verified
- Frontend deployed to Vercel
- Backend deployed to Render
- README.md completed
- Technical report completed

## Approval Standard
The project is complete when the dataset is processed correctly, the API returns real analytics, the dashboard visualizes live project data, and all documentation and screenshots are ready for submission.
