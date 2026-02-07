## Logical Architecture
````mermaid
flowchart LR
  subgraph Sources[Operational Source Systems]
    T["Ticketing System\ntickets, events, SLA clocks"]
    A["Agent Mgmt System\nagents, teams, schedules"]
    C["Customer Accounts System\ncustomers, plans, regions"]
  end

  subgraph Ingest[SETL / Ingestion]
    Conn["Connectors\nAirbyte / Fivetran / NiFi"]
    CDC["CDC / Incremental Loads\nAPI pulls / webhooks / log-based"]
  end

  subgraph Lakehouse[Databricks Lakehouse]
    B["Bronze\nRaw landing Delta"]
    S["Silver\nClean + conformed\nstandardize, dedupe, join keys"]
    G["Gold\nDimensional model\nStar schema: Facts + Dims"]
  end

  subgraph Semantic[Semantic / Metrics Layer]
    M["Business metrics + semantic model\nPower BI Dataset / dbt metrics / semantic layer"]
  end

  subgraph BI[BI & Analytics]
    P["Power BI\nDashboards + Reports"]
    TB["Tableau\nDashboards + Explorations"]
    DS["Ad-hoc SQL\nDatabricks SQL"]
  end

  T --> Conn --> B
  A --> Conn --> B
  C --> Conn --> B
  Conn --> CDC --> B
  B --> S --> G --> M
  M --> P
  M --> TB
  G --> DS
````

## Physical Architecture
```mermaid
flowchart TB
  %% External
  subgraph SaaS[Source Systems SaaS / Prod Apps]
    Zendesk[Ticketing App DB / API]
    Agents[Agent Mgmt DB / API]
    Accounts[Customer Accounts DB / API]
  end

  %% Orchestration / Ingestion
  subgraph Orchestration[Orchestration + Ingestion]
    Airbyte[Airbyte Connectors\nBatch/Incremental]
    NiFi[NiFi / Kafka optional\nStreaming / Event ingestion]
    AF[Airflow / Databricks Workflows\nScheduling + retries]
  end

  %% Cloud + Databricks
  subgraph Cloud[Cloud Account / Subscription]
    subgraph Storage[Cloud Storage]
      Obj[Object Storage\nS3 / ADLS / GCS]
      Chk[Checkpoints + Logs]
    end

    subgraph DBX[Databricks Workspace]
      UC[Unity Catalog / Metastore\nGovernance + Lineage]
      Sec[Secrets + IAM\nKey Vault / Secrets Manager]
      CL[Compute Clusters\nSpark Jobs]
      SQLW[Databricks SQL Warehouse\nBI serving endpoint]
      DLT[Delta Live Tables optional\nManaged pipelines]
    end

    subgraph DataLayers[Delta Tables]
      Bronze[Bronze Delta Tables\nRaw]
      Silver[Silver Delta Tables\nClean + Conformed]
      Gold[Gold Delta Tables\nStar Schema]
    end
  end

  %% Modeling / Transform
  subgraph Transform[Transform & Modeling]
    DBT[dbt optional\nModels + tests + docs]
    Notebooks[Notebooks / Jobs\nPySpark/SQL transformations]
  end

  %% BI
  subgraph Consumers[Consumers]
    PBI[Power BI\nImport/DirectQuery]
    Tableau[Tableau\nLive/Extract]
    API[Data APIs / Reverse ETL optional\nHightouch etc.]
  end

  %% Observability / Ops
  subgraph Ops[Ops]
    Mon[Monitoring\nDatabricks metrics + CloudWatch/Azure Monitor]
    DQ[Data Quality\nExpectations/tests DLT/dbt]
    CICD[CI/CD\nGitHub Actions/Azure DevOps]
  end

  %% Flows: ingestion
  Zendesk --> Airbyte
  Agents --> Airbyte
  Accounts --> Airbyte
  Zendesk -.events.-> NiFi

  Airbyte --> Obj
  NiFi --> Obj

  %% Databricks reads/writes
  Obj --> Bronze
  Bronze --> Silver --> Gold

  %% Governance & security
  UC --- Bronze
  UC --- Silver
  UC --- Gold
  Sec --- DBX

  %% Transform paths
  AF --> CL
  AF --> SQLW
  AF --> DLT
  DBT --> CL
  Notebooks --> CL
  CL --> Silver
  CL --> Gold
  DLT --> Silver

  %% Serving
  Gold --> SQLW
  SQLW --> PBI
  SQLW --> Tableau
  Gold --> API

  %% Ops
  Mon --- DBX
  DQ --- Silver
  DQ --- Gold
  CICD --- DBT
  CICD --- Notebooks
````

## Dimensional Model
```mermaid
erDiagram
    FACT_SUPPORT_TICKET {
        bigint ticket_key PK
        int date_key FK
        int agent_key FK
        int customer_key FK
        int issue_key FK
        int resolution_time_minutes
        boolean sla_met_flag
        int ticket_count
    }

    DIM_DATE {
        int date_key PK
        date calendar_date
        int day
        int week
        int month
        int quarter
        int year
    }

    DIM_AGENT {
        int agent_key PK
        string agent_id
        string agent_name
        string team
        string role
        date hire_date
    }

    DIM_CUSTOMER {
        int customer_key PK
        string customer_id
        string customer_name
        string plan
        string industry
        string region
    }

    DIM_ISSUE {
        int issue_key PK
        string issue_type
        string category
        string severity
    }

    FACT_SUPPORT_TICKET }o--|| DIM_DATE : "date_key"
    FACT_SUPPORT_TICKET }o--|| DIM_AGENT : "agent_key"
    FACT_SUPPORT_TICKET }o--|| DIM_CUSTOMER : "customer_key"
    FACT_SUPPORT_TICKET }o--|| DIM_ISSUE : "issue_key"
````

- Object storage is the “data lake” substrate; Delta tables make it warehouse-like.
- Bronze/Silver/Gold are physical Delta tables (often separate schemas/catalogs).
- Unity Catalog (or equivalent) governs access, lineage, and discovery.
- Databricks SQL Warehouse is the BI-serving endpoint for Power BI/Tableau.
- Airbyte/NiFi + Airflow/Workflows handle ingestion + scheduling/retries.
- dbt (optional) is great for readable SQL models/tests for the Gold layer.