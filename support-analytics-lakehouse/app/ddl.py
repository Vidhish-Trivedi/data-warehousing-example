DDL = """
CREATE SCHEMA IF NOT EXISTS dw;

-- Dimensions
CREATE TABLE IF NOT EXISTS dw.dim_date (
  date_key        INT PRIMARY KEY,
  calendar_date   DATE NOT NULL,
  day             INT NOT NULL,
  week            INT NOT NULL,
  month           INT NOT NULL,
  quarter         INT NOT NULL,
  year            INT NOT NULL
);

CREATE TABLE IF NOT EXISTS dw.dim_agent (
  agent_key       BIGSERIAL PRIMARY KEY,
  agent_id        TEXT UNIQUE NOT NULL,
  agent_name      TEXT NOT NULL,
  team            TEXT NOT NULL,
  role            TEXT NOT NULL,
  hire_date       DATE
);

CREATE TABLE IF NOT EXISTS dw.dim_customer (
  customer_key    BIGSERIAL PRIMARY KEY,
  customer_id     TEXT UNIQUE NOT NULL,
  customer_name   TEXT NOT NULL,
  plan            TEXT NOT NULL,
  industry        TEXT NOT NULL,
  region          TEXT
);

CREATE TABLE IF NOT EXISTS dw.dim_issue (
  issue_key       BIGSERIAL PRIMARY KEY,
  issue_type      TEXT UNIQUE NOT NULL,
  category        TEXT NOT NULL,
  severity        TEXT NOT NULL
);

-- Fact
CREATE TABLE IF NOT EXISTS dw.fact_support_ticket (
  ticket_key              BIGSERIAL PRIMARY KEY,
  ticket_id               TEXT UNIQUE NOT NULL,

  date_key                INT NOT NULL REFERENCES dw.dim_date(date_key),
  agent_key               BIGINT NOT NULL REFERENCES dw.dim_agent(agent_key),
  customer_key            BIGINT NOT NULL REFERENCES dw.dim_customer(customer_key),
  issue_key               BIGINT NOT NULL REFERENCES dw.dim_issue(issue_key),

  created_at              TIMESTAMP NOT NULL,
  resolved_at             TIMESTAMP,
  sla_target_minutes      INT NOT NULL,

  resolution_time_minutes INT,
  sla_met_flag            INT NOT NULL,
  ticket_count            INT NOT NULL DEFAULT 1
);

CREATE INDEX IF NOT EXISTS ix_fact_date ON dw.fact_support_ticket(date_key);
CREATE INDEX IF NOT EXISTS ix_fact_agent ON dw.fact_support_ticket(agent_key);
CREATE INDEX IF NOT EXISTS ix_fact_customer ON dw.fact_support_ticket(customer_key);
CREATE INDEX IF NOT EXISTS ix_fact_issue ON dw.fact_support_ticket(issue_key);

-- KPI View: SLA Compliance %
CREATE OR REPLACE VIEW dw.v_kpi_sla_compliance AS
SELECT
  d.year,
  d.month,
  a.team,
  i.issue_type,
  c.plan,
  COUNT(*)                               AS total_tickets,
  SUM(f.sla_met_flag)                    AS sla_met_tickets,
  ROUND((SUM(f.sla_met_flag)::numeric / NULLIF(COUNT(*),0)) * 100, 2) AS sla_compliance_pct
FROM dw.fact_support_ticket f
JOIN dw.dim_date d     ON d.date_key = f.date_key
JOIN dw.dim_agent a    ON a.agent_key = f.agent_key
JOIN dw.dim_issue i    ON i.issue_key = f.issue_key
JOIN dw.dim_customer c ON c.customer_key = f.customer_key
GROUP BY d.year, d.month, a.team, i.issue_type, c.plan;
"""
