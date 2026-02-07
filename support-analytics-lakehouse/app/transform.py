import os
import pandas as pd

def transform_to_silver(bronze_paths: dict, silver_dir: str) -> dict:
    os.makedirs(silver_dir, exist_ok=True)

    # load bronze
    customers = pd.read_parquet(bronze_paths["customers"])
    agents = pd.read_parquet(bronze_paths["agents"])
    tickets = pd.read_parquet(bronze_paths["tickets"])

    # basic cleaning
    customers = customers.drop_duplicates(subset=["customer_id"]).copy()
    agents = agents.drop_duplicates(subset=["agent_id"]).copy()
    tickets = tickets.drop_duplicates(subset=["ticket_id"]).copy()

    # derive ticket metrics
    tickets["resolution_time_minutes"] = (
        (tickets["resolved_at"] - tickets["created_at"]).dt.total_seconds() / 60.0
    )
    tickets["resolution_time_minutes"] = tickets["resolution_time_minutes"].round().astype("Int64")

    tickets["sla_met_flag"] = 0
    mask_resolved = tickets["resolved_at"].notna() & tickets["resolution_time_minutes"].notna()
    tickets.loc[mask_resolved, "sla_met_flag"] = (
        tickets.loc[mask_resolved, "resolution_time_minutes"] <= tickets.loc[mask_resolved, "sla_target_minutes"]
    ).astype(int)

    # enrich with customer plan (optional: convenience in silver)
    
    tickets = tickets.merge(customers[["customer_id","plan"]], on="customer_id", how="left")
    
    # write silver
    out = {}
    for name, df in [("customers", customers), ("agents", agents), ("tickets", tickets)]:
        p = os.path.join(silver_dir, f"{name}_clean.parquet")
        df.to_parquet(p, index=False)
        out[name] = p

    return out
