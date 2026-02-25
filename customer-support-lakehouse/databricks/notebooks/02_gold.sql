CREATE DATABASE IF NOT EXISTS support_gold;

-- DIM CUSTOMER
CREATE OR REPLACE TABLE support_gold.dim_customer
USING DELTA
LOCATION "/dbfs/gold/dim_customer"
AS
SELECT
  xxhash64(customer_id) AS customer_key,
  customer_id,
  customer_name,
  tier,
  region,
  industry,
  signup_date
FROM support_silver.silver_customers;

-- DIM AGENT
CREATE OR REPLACE TABLE support_gold.dim_agent
USING DELTA
LOCATION "/dbfs/gold/dim_agent"
AS
SELECT
  xxhash64(agent_id) AS agent_key,
  agent_id,
  agent_name,
  team,
  location,
  hire_date
FROM support_silver.silver_agents;

-- DIM ISSUE
CREATE OR REPLACE TABLE support_gold.dim_issue
USING DELTA
LOCATION "/dbfs/gold/dim_issue"
AS
SELECT DISTINCT
  xxhash64(issue_type, priority) AS issue_key,
  issue_type,
  priority
FROM support_silver.silver_tickets;

-- DIM DATE
CREATE OR REPLACE TABLE support_gold.dim_date
USING DELTA
LOCATION "/dbfs/gold/dim_date"
AS
WITH dates AS (
  SELECT explode(
    sequence(
      min(created_date),
      max(created_date),
      interval 1 day
    )
  ) AS d
  FROM support_silver.silver_tickets
)
SELECT
  CAST(date_format(d, 'yyyyMMdd') AS INT) AS date_key,
  d AS date,
  year(d) AS year,
  month(d) AS month,
  quarter(d) AS quarter,
  date_format(d,'E') AS day_name,
  weekofyear(d) AS week_of_year
FROM dates;

-- FACT TABLE
CREATE OR REPLACE TABLE support_gold.fact_support_ticket
USING DELTA
LOCATION "/dbfs/gold/fact_support_ticket"
AS
SELECT
  t.ticket_id,
  xxhash64(t.customer_id) AS customer_key,
  xxhash64(t.agent_id) AS agent_key,
  xxhash64(t.issue_type, t.priority) AS issue_key,
  CAST(date_format(t.created_date,'yyyyMMdd') AS INT) AS date_key,
  t.created_ts,
  t.resolved_ts,
  t.status,
  t.resolution_seconds,
  t.sla_minutes,
  CASE
    WHEN t.resolution_seconds <= t.sla_minutes * 60 THEN 1
    ELSE 0
  END AS sla_met_flag
FROM support_silver.silver_tickets t;
