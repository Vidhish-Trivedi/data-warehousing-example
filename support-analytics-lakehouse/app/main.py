from fastapi import FastAPI
from app.pipeline import run_all
from app.db import get_engine
from sqlalchemy import text

app = FastAPI(title="Customer Support Analytics Lakehouse Demo")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/run-pipeline")
def run_pipeline(n_tickets: int = 20000):
    result = run_all(n_tickets=n_tickets)
    return {
        "message": "Pipeline complete",
        "kpi_preview": result["kpi_preview"],
        "paths": {
            "bronze": result["bronze"],
            "silver": result["silver"],
        }
    }

@app.get("/kpi/sla")
def kpi_sla(limit: int = 50):
    engine = get_engine()
    with engine.begin() as cxn:
        rows = cxn.execute(text("""
            SELECT *
            FROM dw.v_kpi_sla_compliance
            ORDER BY year DESC, month DESC, total_tickets DESC
            LIMIT :limit
        """), {"limit": limit}).mappings().all()
    return {"rows": rows}
