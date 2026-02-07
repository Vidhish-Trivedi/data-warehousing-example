# Customer Support Analytics Lakehouse Demo (Python + Docker)

## What you get
- Bronze/Silver layers in Parquet (lakehouse-style) under ./data
- Gold star schema in Postgres (dw schema)
- KPI view: dw.v_kpi_sla_compliance
- Metabase for BI (free) on port 3000
- FastAPI service to run the pipeline on port 8000

## Prereqs
- Docker + Docker Compose

## Start
1) Copy env:
   cp .env.example .env

2) Run:
   docker compose up --build

## Run pipeline
POST http://localhost:8000/run-pipeline
Body/query param: n_tickets (default 20000)

Example (curl):
curl -X POST "http://localhost:8000/run-pipeline?n_tickets=20000"

## Query KPI
GET http://localhost:8000/kpi/sla?limit=50

## BI (Metabase)
Open http://localhost:3000

Connect Metabase to Postgres:
- Host: warehouse
- Port: 5432
- DB: support_dw
- User: support
- Password: support

Then explore:
- dw.fact_support_ticket
- dw.dim_date, dw.dim_agent, dw.dim_customer, dw.dim_issue
- dw.v_kpi_sla_compliance


## Warehouse vs Lakehouse
Lakehouse: Bronze/Silver in open storage (Parquet on a volume) + flexible reprocessing
Warehouse: Gold star schema in Postgres, serving BI fast and cleanly
Swap Postgres with Snowflake/BigQuery later; the model stays the same.