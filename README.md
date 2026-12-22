# AeroPulse Global — Real-Time Urban Telemetry, Debezium CDC & Product Analytics Lakehouse

[![CI — Python, dbt & Terraform](https://github.com/QCodesDS/aeropulse-global/actions/workflows/ci.yml/badge.svg)](https://github.com/QCodesDS/aeropulse-global/actions/workflows/ci.yml)
[![Deploy Live Dashboard](https://github.com/QCodesDS/aeropulse-global/actions/workflows/deploy-dashboard.yml/badge.svg)](https://github.com/QCodesDS/aeropulse-global/actions/workflows/deploy-dashboard.yml)

🌐 **Live Web App for Everyday HCMC Users (Light Mode · 22 Districts · Refreshed Hourly · 0 USD/mo):**  
👉 **https://qcodesds.github.io/aeropulse-global/**

🛠️ **Recruiter & Data Engineering Inspector View (Data Quality, Iceberg, Quarantine, Product Analytics & Debezium CDC):**  
👉 **https://qcodesds.github.io/aeropulse-global/?view=tech**

**AeroPulse HCMC** (`aeropulse-global`) is a production-grade, **0-cost Dual-Mode Data Engineering Lakehouse** built for runners, parents, and commuters across **all 22 administrative districts of Ho Chi Minh City** (*16 Urban Districts + Thu Duc City + 5 Suburban Counties*, fetched in just **2 Open-Meteo Multi-Coordinate Batch HTTP calls**).

It unifies **3 modern Data Engineering pillars** in one clean, test-verified repository:
1. **Open Lakehouse & Data Quality Reliability:** Live multi-city ingestion → Pydantic Data Contracts + Same-City Spatial Anomaly Quarantine (DLQ) → Idempotent **Apache Iceberg v2** (Bronze / Silver / Quarantine) → **dbt Core** Kimball Star Schema + **SCD Type 2 (`dbt snapshot`)** + **32 automated `dbt tests`**.
2. **Real-Time Streaming, Debezium CDC & Product Analytics:** Bilingual EN/VN Telegram Alert Bot backed by PostgreSQL OLTP (`wal_level=logical`, `REPLICA IDENTITY FULL`) → **Debezium CDC (`pgoutput`) → Redpanda** → Stateful **KTable Stream-Table Join** (watermarks, tombstones, idempotent alerts) → **Product Analytics Marts** (Activation Funnel, D1/D3/D7 Retention Cohorts, Alert Precision CTR) + **Apache Airflow TaskFlow DAG**.
3. **AWS Cloud IaC & FinOps Engineering:** Modular **Terraform** stack (`S3` with 90-day Bronze lifecycle, `Glue Data Catalog`, `Athena` with 1 GiB scan cutoff, `CloudFront OAC` eliminating 0.09 USD/GB egress, Least-Privilege `IAM`, Graviton2 `Lambda` webhook, and `AWS Budgets` 2 USD / 5 USD alerts).

---

## System Architecture

```mermaid
flowchart LR
    API["Open-Meteo & OpenAQ<br/>(22 HCMC Districts · 2 Batch Calls)"] --> ING["Pydantic Contracts<br/>+ Spatial Cross-Check"]
    ING -- "Valid (SHA-256 Dedup)" --> SLV["Apache Iceberg v2<br/>Bronze / Silver"]
    ING -- "Glitch / Spike" --> DLQ["Iceberg Quarantine (DLQ)"]

    BOT["Telegram Bot (EN/VN)<br/>& AWS Lambda Webhook"] --> PG["PostgreSQL OLTP<br/>(REPLICA IDENTITY FULL)"]
    PG --> DEB["Debezium CDC (pgoutput)<br/>-> Redpanda -> KTable Join"]

    SLV --> DBT["dbt Core + DuckDB<br/>SCD2 Snapshot + 7 Gold Marts<br/>32 Automated Data Tests"]
    DLQ --> DBT
    PG --> DBT

    DBT --> WEB["Live EN/VN Dashboard<br/>GitHub Pages / CloudFront OAC<br/>(0 USD Egress + Gold Parquet)"]
    DBT --> DISP["Idempotent Alert Engine<br/>(3h Cooldown + Feedback CTR)"]
    DISP --> BOT
```

> Detailed architecture & lineage breakdown: [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)

---

## Live Dashboard — 3 Interactive Views

| Tab | Target Audience | Powered By (dbt Gold Marts) |
| :--- | :--- | :--- |
| **1. Live Air & Running Advisor** | Real daily users (runners, parents) | `fct_aqi_hourly` (48h Observed vs Forecast + 24h Rolling PM2.5) + `mart_best_running_windows` (Top 3 cleanest outdoor hours + Peak pollution hour to avoid) |
| **2. Data Quality & Lakehouse Monitor** | Data Engineers & Hiring Managers | `mart_zone_quality_sla` (Pass Rate %, Quarantine breakdown, Freshness SLA), Iceberg Snapshot IDs, SCD Type 2 version counts, downloadable `.parquet` Marts |
| **3. Product Analytics & CDC** | Product Teams & Hiring Managers | `mart_product_funnel` (5-step Activation Funnel), `mart_user_retention_cohort` (D1/D3/D7 Heatmap), `mart_alert_precision` (Feedback CTR & Helpful %), Debezium CDC topology |

---

## Quickstart (Local, 0 USD)

```bash
# 1. Install dependencies (Python 3.11 + uv)
uv sync --extra dev

# 2. Run all unit, Iceberg, dbt Gold, Bot/Lambda, CDC & Terraform policy tests
uv run ruff check ingestion lakehouse bot streaming orchestration tests
uv run pytest -v

# 3. Run full end-to-end build (Live API -> Iceberg -> dbt build [43/43] -> Gold Export)
uv run aeropulse-build --inject-anomalies --seed-demo-product

# 4. Preview the EN/VN Web Dashboard locally
python -m http.server 8000 --directory dashboard
# Open http://localhost:8000

# 5. Run the Debezium CDC Stream-Table Join simulation
uv run aeropulse-stream

# 6. Test Idempotent Alert Dispatch (dry-run)
uv run aeropulse-dispatch --dry-run --seed-demo-user
```

### Enterprise Local Stack (Docker Compose: Postgres + MinIO S3 + Redpanda + Debezium CDC)

```bash
docker compose -f docker/docker-compose.yml up -d
# Redpanda Console UI: http://localhost:8080
# MinIO S3 Console:    http://localhost:9001
# Debezium Connect:    http://localhost:8083/connectors/aeropulse-postgres-cdc/status
```

### Deploy to Real AWS (Terraform + FinOps Guardrails)

See [`infra/terraform/README.md`](infra/terraform/README.md) for the 5-command `terraform apply` / `terraform destroy` playbook, and [`bot/SETUP_TELEGRAM.md`](bot/SETUP_TELEGRAM.md) to activate your free Telegram Bot in 2 minutes.

---

## Architecture Decision Records (ADRs)

Every major design trade-off is documented under `docs/decisions/`:
- [ADR-001](docs/decisions/ADR-001-iceberg-contracts-quarantine.md) — Apache Iceberg v2, Pydantic Data Contracts & Quarantine Pattern
- [ADR-002](docs/decisions/ADR-002-dbt-duckdb-gold-serving.md) — dbt Core + DuckDB Gold Layer & 0-Cost Static Serving
- [ADR-003](docs/decisions/ADR-003-oltp-idempotent-alerting.md) — OLTP Schema Design, Idempotent Alert Delivery & Serverless Bot Architecture
- [ADR-004](docs/decisions/ADR-004-debezium-cdc-stream-join-product-analytics.md) — Debezium PostgreSQL CDC, Stream-Table Join & Product Analytics Marts
- [ADR-005](docs/decisions/ADR-005-aws-terraform-finops-security.md) — AWS Terraform IaC, Least-Privilege Security & FinOps Cost Guardrails
- [ADR-006](docs/decisions/ADR-006-multi-source-geospatial-fusion.md) — Multi-Source Geospatial Fusion (WAQI Ground Sensors + Open-Meteo Forecast)
