CREATE DATABASE IF NOT EXISTS support_silver;

-- Bronze views
CREATE OR REPLACE TEMP VIEW bronze_tickets
USING csv
OPTIONS (
  path "/dbfs/bronze/tickets",
  header "true"
);

CREATE OR REPLACE TEMP VIEW bronze_agents
USING csv
OPTIONS (
  path "/dbfs/bronze/agents",
  header "true"
);

CREATE OR REPLACE TEMP VIEW bronze_customers
USING csv
OPTIONS (
  path "/dbfs/bronze/customers",
  header "true"
);

-- SILVER: Tickets
CREATE OR REPLACE TABLE support_silver.silver_tickets
USING DELTA
LOCATION "/dbfs/silver/tickets"
AS
SELECT
  ticket_id,
  customer_id,
  agent_id,
  issue_type,
  priority,
  status,
  to_timestamp(created_at) AS created_ts,
  to_timestamp(resolved_at) AS resolved_ts,
  to_date(created_at) AS created_date,
  CAST(sla_minutes AS INT) AS sla_minutes,
  CASE
    WHEN resolved_at IS NULL THEN NULL
    ELSE unix_timestamp(resolved_at) - unix_timestamp(created_at)
  END AS resolution_seconds
FROM bronze_tickets
WHERE ticket_id IS NOT NULL;

-- SILVER: Agents
CREATE OR REPLACE TABLE support_silver.silver_agents
USING DELTA
LOCATION "/dbfs/silver/agents"
AS
SELECT
  agent_id,
  trim(agent_name) AS agent_name,
  trim(team) AS team,
  trim(location) AS location,
  to_date(hire_date) AS hire_date
FROM bronze_agents;

-- SILVER: Customers
CREATE OR REPLACE TABLE support_silver.silver_customers
USING DELTA
LOCATION "/dbfs/silver/customers"
AS
SELECT
  customer_id,
  customer_name,
  tier,
  region,
  industry,
  to_date(signup_date) AS signup_date
FROM bronze_customers;
