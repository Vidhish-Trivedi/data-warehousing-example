import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def _rand_choice(rng, values, p=None, size=1):
    return rng.choice(values, size=size, p=p)

def generate_sources(out_dir: str, seed: int = 7, n_tickets: int = 20000) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(seed)

    # Customers (accounts system)
    plans = ["Free", "Starter", "Pro", "Enterprise"]
    industries = ["SaaS", "Ecommerce", "FinTech", "EdTech", "Healthcare"]
    regions = ["NA", "EMEA", "APAC", "LATAM"]

    n_customers = 500
    customers = pd.DataFrame({
        "customer_id": [f"C{1000+i}" for i in range(n_customers)],
        "customer_name": [f"Customer {i}" for i in range(n_customers)],
        "plan": _rand_choice(rng, plans, p=[0.35, 0.30, 0.25, 0.10], size=n_customers),
        "industry": _rand_choice(rng, industries, size=n_customers),
        "region": _rand_choice(rng, regions, p=[0.40, 0.25, 0.25, 0.10], size=n_customers),
    })

    # Agents (agent management)
    teams = ["Tier-1", "Tier-2", "Escalations", "Onboarding"]
    roles = ["Support Agent", "Senior Agent", "Team Lead"]

    n_agents = 80
    base_hire = datetime(2020, 1, 1)
    agents = pd.DataFrame({
        "agent_id": [f"A{200+i}" for i in range(n_agents)],
        "agent_name": [f"Agent {i}" for i in range(n_agents)],
        "team": _rand_choice(rng, teams, p=[0.45, 0.30, 0.15, 0.10], size=n_agents),
        "role": _rand_choice(rng, roles, p=[0.70, 0.20, 0.10], size=n_agents),
        "hire_date": [(base_hire + timedelta(days=int(rng.integers(0, 1500)))).date() for _ in range(n_agents)]
    })

    # Tickets (ticketing system)
    issue_types = ["Login", "Billing", "Bug", "Performance", "How-To", "Integration", "Permissions"]
    categories = {
        "Login": ("Account", "Medium"),
        "Billing": ("Payments", "High"),
        "Bug": ("Product", "High"),
        "Performance": ("Product", "High"),
        "How-To": ("Education", "Low"),
        "Integration": ("Platform", "Medium"),
        "Permissions": ("Account", "Medium"),
    }

    # Ticket timestamps: last 180 days
    end = datetime.utcnow()
    start = end - timedelta(days=180)
    created_offsets = rng.integers(0, int((end-start).total_seconds()), size=n_tickets)
    created_at = [start + timedelta(seconds=int(x)) for x in created_offsets]

    # SLA targets by plan (minutes)
    sla_by_plan = {"Free": 1440, "Starter": 720, "Pro": 240, "Enterprise": 120}

    cust_idx = rng.integers(0, n_customers, size=n_tickets)
    agent_idx = rng.integers(0, n_agents, size=n_tickets)
    issue = _rand_choice(rng, issue_types, p=[0.18,0.14,0.18,0.10,0.18,0.12,0.10], size=n_tickets)

    customer_ids = customers.loc[cust_idx, "customer_id"].to_numpy()
    customer_plans = customers.loc[cust_idx, "plan"].to_numpy()
    agent_ids = agents.loc[agent_idx, "agent_id"].to_numpy()

    sla_target_minutes = np.array([sla_by_plan[p] for p in customer_plans])

    # Resolution times: lognormal-ish, plan affects speed, severity affects speed
    severity = np.array([categories[it][1] for it in issue])
    sev_factor = np.where(severity == "High", 1.35, np.where(severity == "Medium", 1.10, 0.85))
    plan_factor = np.where(customer_plans == "Enterprise", 0.70,
                   np.where(customer_plans == "Pro", 0.85,
                   np.where(customer_plans == "Starter", 1.00, 1.15)))

    base_minutes = rng.lognormal(mean=4.2, sigma=0.6, size=n_tickets)  # ~ 30-200 mins typical
    resolution_minutes = (base_minutes * sev_factor * plan_factor).astype(int)

    # Some tickets still open
    is_resolved = rng.random(n_tickets) > 0.06
    resolved_at = []
    for i in range(n_tickets):
        if is_resolved[i]:
            resolved_at.append(created_at[i] + timedelta(minutes=int(resolution_minutes[i])))
        else:
            resolved_at.append(pd.NaT)

    tickets = pd.DataFrame({
        "ticket_id": [f"T{i+1}" for i in range(n_tickets)],
        "created_at": created_at,
        "resolved_at": resolved_at,
        "issue_type": issue,
        "agent_id": agent_ids,
        "customer_id": customer_ids,
        "sla_target_minutes": sla_target_minutes,
    })

    # Write “operational extracts”
    customers_path = os.path.join(out_dir, "customers.csv")
    agents_path = os.path.join(out_dir, "agents.csv")
    tickets_path = os.path.join(out_dir, "tickets.csv")

    customers.to_csv(customers_path, index=False)
    agents.to_csv(agents_path, index=False)
    tickets.to_csv(tickets_path, index=False)

    return {"customers": customers_path, "agents": agents_path, "tickets": tickets_path}
