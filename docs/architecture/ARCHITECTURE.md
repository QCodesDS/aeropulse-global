# AeroPulse Global — System Architecture & Data Lineage

## End-to-End Dual-Mode Architecture

```mermaid
flowchart LR
    subgraph Sources["1. Live Ingestion & OLTP Sources"]
        OM["Open-Meteo AQ + Weather<br/>(10 Zones · 6 Cities)"]
        OAQ["OpenAQ v3<br/>(Optional Ground Sensors)"]
        TG["Telegram Bot EN/VN<br/>(Real Users -> OLTP)"]
        PG["PostgreSQL OLTP<br/>(wal_level=logical · REPLICA IDENTITY FULL)"]
    end

    subgraph Contracts["2. Ingestion & Data Quality Gate"]
        PY["Python Collector + Retry<br/>Pydantic Data Contracts<br/>Spatial Cross-Check"]
        DLQ["Quarantine Table (DLQ)<br/>Iceberg v2"]
    end

    subgraph Streaming["3. Real-Time CDC Streaming (Docker / Enterprise)"]
        DEB["Debezium PostgreSQL CDC<br/>(pgoutput · c/u/d/r + Tombstones)"]
        RP["Redpanda (Kafka)"]
        JOIN["Stream-Table Join KTable<br/>(Watermark · Idempotent Alerts)"]
    end

    subgraph Lakehouse["4. Open Lakehouse (AWS S3 / MinIO / Local)"]
        BRZ["Bronze Raw JSON<br/>(90-day S3 Lifecycle)"]
        SLV["Silver Clean Telemetry<br/>(Idempotent SHA-256 Dedup)"]
        GLUE["AWS Glue Data Catalog<br/>& Athena (1 GiB Cutoff)"]
    end

    subgraph Transform["5. dbt Core + DuckDB (43/43 DAG Tests)"]
        STG["Staging Views<br/>(EPA Category · Running Score)"]
        SCD["dbt Snapshot SCD Type 2<br/>(snap_dim_zone)"]
        GOLD1["Telemetry Gold Marts<br/>dim_zone · fct_aqi_hourly<br/>mart_best_running_windows<br/>mart_zone_quality_sla"]
        GOLD2["Product Analytics Gold Marts<br/>mart_product_funnel<br/>mart_user_retention_cohort<br/>mart_alert_precision"]
    end

    subgraph Serving["6. 0-Cost Serverless Serving & Orchestration"]
        GH["GitHub Pages / CloudFront OAC<br/>(EN/VN Dashboard + Gold Parquet)"]
        ALERT["Idempotent Alert Engine<br/>(3h Cooldown · AWS Lambda / GH Actions)"]
        AF["Apache Airflow 2.x DAG<br/>(Every 30m + Iceberg Hygiene)"]
    end

    OM --> PY
    OAQ --> PY
    PY --> BRZ
    PY -- "Invalid / Spike" --> DLQ
    PY -- "Valid" --> SLV

    TG --> PG
    PG --> DEB --> RP --> JOIN
    SLV --> JOIN

    SLV --> STG
    DLQ --> STG
    SLV -.-> GLUE
    STG --> SCD --> GOLD1
    PG --> GOLD2

    GOLD1 --> GH
    GOLD2 --> GH
    GOLD1 --> ALERT --> TG
    AF -.-> PY
    AF -.-> GOLD1
    AF -.-> ALERT
```

## Dual-Mode FinOps Strategy

| Layer | Live 0-Cost Serverless Mode (24/7 Public) | Enterprise / Local AWS Mode |
| :--- | :--- | :--- |
| **Lakehouse Storage** | Apache Iceberg v2 (GitHub Actions / S3 / R2) | AWS S3 + Versioning + 90-day Bronze Lifecycle (Terraform) |
| **Catalog & Ad-hoc SQL** | PyIceberg Catalog + DuckDB | AWS Glue Data Catalog + Athena (1 GiB Scan Cutoff) |
| **OLTP & Streaming CDC** | Neon PostgreSQL Free Tier (0.5 GB) / SQLite | Docker PostgreSQL + Debezium `pgoutput` + Redpanda + KTable |
| **Transformation & QA** | `dbt Core` + `dbt-duckdb` (32 automated tests) | Same `dbt Core` project orchestrated via Apache Airflow DAG |
| **Serving & Alerts** | GitHub Pages + Static Parquet + Telegram Dispatch | AWS CloudFront OAC (1 TB Free) + Lambda ARM64 Webhook |
| **Monthly Production Cost** | **0 USD / month** | **0 USD** (6-mo AWS Credits) → **< 5 USD/mo** (Budgets capped) |
