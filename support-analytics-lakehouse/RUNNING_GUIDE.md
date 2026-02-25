# Running the Support Analytics Lakehouse Project

This guide provides step-by-step instructions to set up and run the Support Analytics Lakehouse project.

---

## Prerequisites

Before running the project, ensure you have the following installed:

1. **Python 3.11**
2. **Docker** and **Docker Compose**
3. **Make** (optional, for convenience)
4. **Virtual Environment** (if not using Docker)

---

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd support-analytics-lakehouse
```

### 2. Create and Activate a Virtual Environment (Optional)

If you are not using Docker, create and activate a Python virtual environment:

```bash
python -m venv create
source create/Scripts/activate  # On Windows
# OR
source create/bin/activate      # On macOS/Linux
```

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

---

## Running the Project


### FastAPI Endpoints

The project exposes several FastAPI endpoints for pipeline and analytics:

```python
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
```

#### Usage

- **Health Check:**
  - `GET /health` returns `{"status": "ok"}`
- **Run Pipeline:**
  - `POST /run-pipeline` (optionally with `n_tickets` param) triggers the ETL pipeline.
- **Query KPI:**
  - `GET /kpi/sla?limit=50` returns SLA compliance KPIs.

You can use tools like `curl`, Postman, or your browser to interact with these endpoints while the app is running.

Eg:
```bash
curl -X POST "http://localhost:8000/run-pipeline?n_tickets=20000"
```

### 1. Using Docker Compose

To run the project with Docker Compose:

```bash
docker-compose up
```

This will start all the necessary services defined in the `docker-compose.yml` file.

### 2. Running Locally

If you prefer to run the project locally without Docker:

1. Ensure the virtual environment is activated.
2. Run the main application:

```bash
python app/main.py
```

---

## Project Structure

- **app/**: Contains the main application code.
- **data/**: Stores the data files (bronze, silver, and samples).
- **sql/**: Contains SQL scripts for analytics.
- **create/**: Virtual environment folder.

---

## Additional Notes

- Update the `.env` file with the required environment variables before running the project.
- Refer to the `README.md` for more details about the project.

---

## Troubleshooting

- If you encounter issues with Docker, ensure Docker is running and you have sufficient permissions.
- For Python-related issues, ensure the correct virtual environment is activated and dependencies are installed.

---

For further assistance, contact the project maintainer.