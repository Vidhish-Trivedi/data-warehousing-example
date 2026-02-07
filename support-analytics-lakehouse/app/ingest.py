import os
import pandas as pd

def ingest_to_bronze(source_paths: dict, bronze_dir: str) -> dict:
    os.makedirs(bronze_dir, exist_ok=True)

    out = {}
    for name, path in source_paths.items():
        df = pd.read_csv(path)
        # keep raw-ish (but parse datetimes for correctness)
        if "created_at" in df.columns:
            df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
        if "resolved_at" in df.columns:
            df["resolved_at"] = pd.to_datetime(df["resolved_at"], errors="coerce", utc=True)

        bronze_path = os.path.join(bronze_dir, f"{name}_raw.parquet")
        df.to_parquet(bronze_path, index=False)
        
        out[name] = bronze_path

    return out
