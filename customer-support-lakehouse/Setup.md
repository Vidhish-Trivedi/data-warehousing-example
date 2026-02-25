# Customer Support Analytics Lakehouse (NiFi + Databricks-style)

End-to-end **SETL + Lakehouse + Dimensional Modeling** project using:

* **Apache NiFi** → ingestion + lightweight transformation
* **Apache Spark + Delta Lake (Databricks-style) - Simulated** → Lakehouse
* **Star Schema (Gold layer)** → analytics-ready

---

## Use Case

A SaaS company wants to analyze customer support operations across systems:

* Ticketing system
* Agent management system
* Customer accounts system

### Business Questions

* Avg resolution time by issue type
* SLA compliance
* Agent & team performance
* Ticket trends over time
* Customer support load

---

## Architecture Overview

```
Landing (CSV)
   ↓
NiFi (SETL)
   ↓
Bronze (Parquet, partitioned)
   ↓
Spark (Silver → Gold)
   ↓
BI (Power BI / Tableau)
```

---

## Project Structure

```text
customer-support-lakehouse/
├── docker-compose.yml
├── landing/
│   ├── tickets.csv
│   ├── agents.csv
│   └── customers.csv
├── lakehouse/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── databricks/
│   ├── conf/
│   └── notebooks/
├── spark/
│   └── submit.py
```

---

# Setup & Run Guide (IMPORTANT)

---

## Prerequisites

* Docker + Docker Compose
* Python 3.9+
* 8GB+ RAM recommended

---

## Start the Environment

```bash
docker compose up -d
```

Check:

```bash
docker ps
```

You should see:

* `nifi`
* `databricks`

---

## 3️⃣ Access NiFi

Open:

```
https://localhost:8443/nifi/login
```

Login:

```
admin / adminadminadmin
```

---

# NiFi Setup (CRITICAL SECTION)

This is the most important part of the project.

---

## What NiFi Does

NiFi implements **SETL**:

* **S**ource: CSV files
* **E**xtract: GetFile
* **T**ransform: QueryRecord
* **L**oad: Parquet → Lakehouse

---

## Final NiFi Flow (Tickets)

```
GetFile
  ↓
ConvertRecord
  ↓
QueryRecord
  ↓
UpdateAttribute
  ↓
PutFile
```

---

## Step-by-Step NiFi Configuration

---

### 1. Create Process Group

* Name: `Landing_to_Bronze`
* Enter it

---

## 2. Add Controller Services

### CSVReader

* Schema Access: Infer Schema
* First Line Is Header: true

### ParquetRecordSetWriter

* Compression: SNAPPY

Enable both ✔

---

## 3. Add Processors

---

### 🔹 GetFile

| Property         | Value           |
| ---------------- | --------------- |
| Input Directory  | `/data/landing` |
| File Filter      | `tickets\.csv`  |
| Keep Source File | true            |

---

### ConvertRecord

| Property      | Value                  |
| ------------- | ---------------------- |
| Record Reader | CSVReader              |
| Record Writer | ParquetRecordSetWriter |

---

### QueryRecord (TRANSFORM STEP)

Add property:

**Name**: `transformed_tickets`
**Value**:

```sql
SELECT
  ticket_id,
  customer_id,
  agent_id,
  issue_type,
  priority,
  status,
  created_at,
  resolved_at,
  CAST(sla_minutes AS INT) AS sla_minutes,
  CASE
    WHEN resolved_at IS NULL THEN NULL
    ELSE unix_timestamp(resolved_at) - unix_timestamp(created_at)
  END AS resolution_seconds,
  to_date(created_at) AS created_date
FROM FLOWFILE
WHERE ticket_id IS NOT NULL
```

---

### UpdateAttribute

 IMPORTANT: Do NOT reference attributes created in same processor

```text
table = tickets
out_dir = /data/lakehouse/bronze/${table}/ingest_date=${now():toNumber():format("yyyy-MM-dd")}
```

---

### PutFile

| Property            | Value        |
| ------------------- | ------------ |
| Directory           | `${out_dir}` |
| Conflict Resolution | replace      |

---

## Connect Processors

```
GetFile → ConvertRecord → QueryRecord → UpdateAttribute → PutFile
```

---

## Start Order

1. PutFile
2. UpdateAttribute
3. QueryRecord
4. ConvertRecord
5. GetFile

---

## Verify Bronze Output

On host:

```bash
ls lakehouse/bronze/tickets
```

Expected:

```text
ingest_date=2026-02-08/
```

Inside:

```text
part-0000.snappy.parquet
```

---

# Common NiFi Issues (VERY IMPORTANT)

---

## `ingest_date=` folder (empty)

### Cause:

NiFi expression failed silently

### Fix:

```text
${now():toNumber():format("yyyy-MM-dd")}
```

---

## `${ingest_date}` not resolving

### Cause:

UpdateAttribute evaluates properties independently

### Fix:

Inline expression in `out_dir`

---

## NiFi not accessible

### Fix:

Run HTTP mode:

```yaml
NIFI_WEB_HTTP_PORT=8080
```

---

## Missing failure relationships

✔ This is normal
Not all processors have `failure`

---

# Spark / Lakehouse Execution

---

## Run ETL

```bash
docker exec -it databricks /opt/spark/bin/spark-submit /spark/submit.py
```

---

## Verify Tables

```bash
docker exec -it databricks /opt/spark/bin/spark-sql
```

```sql
USE support_gold;
SHOW TABLES;
```

---

## Gold Tables

* dim_customer
* dim_agent
* dim_issue
* dim_date
* fact_support_ticket

---

## Sample Query

```sql
SELECT issue_type, AVG(resolution_seconds)/60
FROM support_gold.fact_support_ticket
GROUP BY issue_type;
```

---

# Key Design Decisions

---

## Why NiFi?

* Visual ETL
* Streaming + batch
* Enterprise-grade ingestion

## Why Parquet?

* Columnar
* Fast for analytics
* Databricks-friendly

## Why Lakehouse?

* Combines Data Lake + Warehouse
* Delta Lake = ACID + versioning

---

# What This Project Demonstrates

- SETL pipeline design
- NiFi production patterns
- Lakehouse architecture
- Dimensional modeling
- Analytics-ready data

---
