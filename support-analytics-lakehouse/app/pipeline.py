import os
from app.config import settings
from app.db import get_engine
from app.ddl import DDL
from app.generate_sources import generate_sources
from app.ingest import ingest_to_bronze
from app.transform import transform_to_silver
from app.load_gold import load_gold
from sqlalchemy import text

def run_all(n_tickets: int = 20000) -> dict:
    try:
        os.makedirs(settings.bronze_dir, exist_ok=True)
        os.makedirs(settings.silver_dir, exist_ok=True)
        samples_dir = os.path.join(settings.lakehouse_root, "samples")
        os.makedirs(samples_dir, exist_ok=True)

        # 1) generate synthetic source extracts
        source_paths = generate_sources(samples_dir, n_tickets=n_tickets)

        # 2) ingest to bronze
        bronze_paths = ingest_to_bronze(source_paths, settings.bronze_dir)

        # 3) transform to silver
        silver_paths = transform_to_silver(bronze_paths, settings.silver_dir)
        
        # 4) create DW objects + load gold
        engine = get_engine()
        with engine.begin() as cxn:
            cxn.execute(text(DDL))
        print("ok5")
        
        load_gold(engine, silver_paths)
        print("ok6")


        # 5) return quick KPI sample
        with engine.begin() as cxn:
            row = cxn.execute(text("""
                SELECT year, month, team, issue_type, plan, total_tickets, sla_met_tickets, sla_compliance_pct
                FROM dw.v_kpi_sla_compliance
                ORDER BY year DESC, month DESC, total_tickets DESC
                LIMIT 10
            """)).mappings().all()
        print("ok7")

        return {
            "sources": source_paths,
            "bronze": bronze_paths,
            "silver": silver_paths,
            "kpi_preview": row
        }
    except Exception as e:
        print(f"Error in pipeline: {e}")
        raise
