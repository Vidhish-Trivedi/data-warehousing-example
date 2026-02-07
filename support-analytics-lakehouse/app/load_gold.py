import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from datetime import date

def _ensure_dates(engine: Engine, min_date: date, max_date: date) -> None:
    # build date dimension rows
    dates = pd.date_range(min_date, max_date, freq="D")
    dim = pd.DataFrame({
        "calendar_date": dates.date,
    })
    dim["date_key"] = dim["calendar_date"].apply(lambda d: int(d.strftime("%Y%m%d")))
    dim["day"] = pd.to_datetime(dim["calendar_date"]).dt.day
    dim["week"] = pd.to_datetime(dim["calendar_date"]).dt.isocalendar().week.astype(int)
    dim["month"] = pd.to_datetime(dim["calendar_date"]).dt.month
    dim["quarter"] = pd.to_datetime(dim["calendar_date"]).dt.quarter
    dim["year"] = pd.to_datetime(dim["calendar_date"]).dt.year

    # upsert-ish (simple: insert ignore conflicts)
    with engine.begin() as cxn:
        for _, r in dim.iterrows():
            cxn.execute(
                text("""
                INSERT INTO dw.dim_date(date_key, calendar_date, day, week, month, quarter, year)
                VALUES (:date_key, :calendar_date, :day, :week, :month, :quarter, :year)
                ON CONFLICT (date_key) DO NOTHING
                """),
                r.to_dict(),
            )

def load_gold(engine: Engine, silver_paths: dict) -> None:
    customers = pd.read_parquet(silver_paths["customers"])
    agents = pd.read_parquet(silver_paths["agents"])
    tickets = pd.read_parquet(silver_paths["tickets"])

    # Ensure dim_date range
    min_dt = tickets["created_at"].min().date()
    max_dt = tickets["created_at"].max().date()
    _ensure_dates(engine, min_dt, max_dt)

    with engine.begin() as cxn:
        # dims: insert/update by natural key (customer_id/agent_id/issue_type)
        # Customers
        for _, r in customers.iterrows():
            cxn.execute(text("""
                INSERT INTO dw.dim_customer(customer_id, customer_name, plan, industry, region)
                VALUES (:customer_id, :customer_name, :plan, :industry, :region)
                ON CONFLICT (customer_id) DO UPDATE SET
                  customer_name = EXCLUDED.customer_name,
                  plan = EXCLUDED.plan,
                  industry = EXCLUDED.industry,
                  region = EXCLUDED.region
            """), r.to_dict())

        # Agents
        for _, r in agents.iterrows():
            cxn.execute(text("""
                INSERT INTO dw.dim_agent(agent_id, agent_name, team, role, hire_date)
                VALUES (:agent_id, :agent_name, :team, :role, :hire_date)
                ON CONFLICT (agent_id) DO UPDATE SET
                  agent_name = EXCLUDED.agent_name,
                  team = EXCLUDED.team,
                  role = EXCLUDED.role,
                  hire_date = EXCLUDED.hire_date
            """), r.to_dict())

        # Issues: derive category/severity mapping (same as design)
        issue_map = {
            "Login": ("Account","Medium"),
            "Billing": ("Payments","High"),
            "Bug": ("Product","High"),
            "Performance": ("Product","High"),
            "How-To": ("Education","Low"),
            "Integration": ("Platform","Medium"),
            "Permissions": ("Account","Medium"),
        }
        issue_types = pd.DataFrame({"issue_type": tickets["issue_type"].dropna().unique()})
        issue_types["category"] = issue_types["issue_type"].map(lambda x: issue_map.get(x, ("Other","Low"))[0])
        issue_types["severity"] = issue_types["issue_type"].map(lambda x: issue_map.get(x, ("Other","Low"))[1])

        for _, r in issue_types.iterrows():
            cxn.execute(text("""
                INSERT INTO dw.dim_issue(issue_type, category, severity)
                VALUES (:issue_type, :category, :severity)
                ON CONFLICT (issue_type) DO UPDATE SET
                  category = EXCLUDED.category,
                  severity = EXCLUDED.severity
            """), r.to_dict())

        # Build lookup tables for surrogate keys
        dim_customer = pd.read_sql("SELECT customer_key, customer_id FROM dw.dim_customer", cxn)
        dim_agent = pd.read_sql("SELECT agent_key, agent_id FROM dw.dim_agent", cxn)
        dim_issue = pd.read_sql("SELECT issue_key, issue_type FROM dw.dim_issue", cxn)

    # Enrich tickets with surrogate keys
    tickets = tickets.copy()
    tickets["created_at"] = pd.to_datetime(tickets["created_at"], utc=True)
    tickets["resolved_at"] = pd.to_datetime(tickets["resolved_at"], utc=True)
    tickets["date_key"] = tickets["created_at"].dt.strftime("%Y%m%d").astype(int)

    tickets = tickets.merge(dim_customer, on="customer_id", how="left")
    tickets = tickets.merge(dim_agent, on="agent_id", how="left")
    tickets = tickets.merge(dim_issue, on="issue_type", how="left")

    # Load fact: insert ignore duplicates by ticket_id
    fact_cols = [
        "ticket_id", "date_key", "agent_key", "customer_key", "issue_key",
        "created_at", "resolved_at", "sla_target_minutes",
        "resolution_time_minutes", "sla_met_flag"
    ]
    fact = tickets[fact_cols].copy()
    fact["sla_met_flag"] = fact["sla_met_flag"].fillna(0).astype(int)
    fact["sla_target_minutes"] = fact["sla_target_minutes"].astype(int)

    with engine.begin() as cxn:
        for _, r in fact.iterrows():
            cxn.execute(text("""
                INSERT INTO dw.fact_support_ticket(
                  ticket_id, date_key, agent_key, customer_key, issue_key,
                  created_at, resolved_at, sla_target_minutes,
                  resolution_time_minutes, sla_met_flag, ticket_count
                )
                VALUES (
                  :ticket_id, :date_key, :agent_key, :customer_key, :issue_key,
                  :created_at, :resolved_at, :sla_target_minutes,
                  :resolution_time_minutes, :sla_met_flag, 1
                )
                ON CONFLICT (ticket_id) DO NOTHING
            """), r.to_dict())
