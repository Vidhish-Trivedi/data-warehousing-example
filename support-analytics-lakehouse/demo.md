# Support Analytics Lakehouse Project: Demo Guide

---

## Project Purpose
The Support Analytics Lakehouse project demonstrates a modern data lakehouse architecture for customer support analytics. It processes support data through ETL pipelines, stores it in layered formats (bronze, silver, gold), and enables business intelligence (BI) analysis via SQL and BI tools.

---

## Architecture & Components

- **Bronze Layer:** Raw ingested data stored in Parquet format.
- **Silver Layer:** Cleaned and transformed data, also in Parquet.
- **Gold Layer:** Aggregated, analytics-ready data in a star schema, stored in a Postgres database.

- **ETL Pipeline:** Python scripts automate extraction, transformation, and loading:
  - `ingest.py`: Loads raw CSVs into bronze.
  - `transform.py`: Cleans and processes bronze data into silver.
  - `load_gold.py`: Aggregates silver data into gold (Postgres).

- **API Service:** FastAPI app (`main.py`) exposes endpoints to:
  - Run the pipeline (`/run-pipeline`)
  - Query KPIs (`/kpi/sla`)
  - Health check (`/health`)

- **BI Layer:** SQL scripts in the `sql/` folder generate insights (SLA compliance, agent performance, ticket trends, etc.). Metabase (on port 3000) connects to Postgres for dashboarding.

---

## Demo Workflow

1. **Setup**
   - Install Python, Docker, Docker Compose.
   - Copy `.env.example` to `.env` and update credentials.
   - Start services: `docker compose up --build`

2. **ETL Pipeline**
   - Run ETL scripts in order:
     - `python app/ingest.py` (bronze)
     - `python app/transform.py` (silver)
     - `python app/load_gold.py` (gold)
   - Or trigger via API: `POST /run-pipeline` (optionally with `n_tickets` param).

3. **BI Analysis**
   - Connect to Postgres using credentials from `.env`.
   - Execute SQL scripts in `sql/` for various analyses:
     - Executive overview
     - SLA compliance
     - Agent performance
     - Ticket volume trends
     - Customer support load

4. **Visualization**
   - Use Metabase, Tableau, or Power BI to connect to Postgres and visualize results.

---

## Key Features

- **Layered Data Storage:** Bronze (raw), Silver (cleaned), Gold (aggregated).
- **Automated ETL:** Synthetic data generation, ingestion, transformation, aggregation.
- **API Access:** Run pipeline and query KPIs via FastAPI.
- **BI Integration:** SQL scripts and Metabase dashboards for business insights.

---

## How to Demo

- Show the ETL pipeline in action (via scripts or API).
- Query KPIs using the FastAPI endpoints.
- Run SQL scripts for analytics.
- Visualize results in Metabase or another BI tool.

---

For further technical breakdowns, code walkthroughs, or specific demo steps, refer to the project documentation or contact the maintainer.
