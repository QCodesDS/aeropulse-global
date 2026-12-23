# AeroPulse HCMC — Real-Time Urban Telemetry, Spatial IDW Fusion, Debezium CDC & Product Analytics Lakehouse

[![CI — Python, dbt & Terraform](https://github.com/QCodesDS/aeropulse-global/actions/workflows/ci.yml/badge.svg)](https://github.com/QCodesDS/aeropulse-global/actions/workflows/ci.yml)
[![Deploy Live Dashboard](https://github.com/QCodesDS/aeropulse-global/actions/workflows/deploy-dashboard.yml/badge.svg)](https://github.com/QCodesDS/aeropulse-global/actions/workflows/deploy-dashboard.yml)

**Live Web App & PWA for Everyday HCMC Users (22 Districts · Spatial IDW · Refreshed Hourly · 0 USD/mo):**  
https://qcodesds.github.io/aeropulse-global/

**Recruiter & Data Engineering Inspector View (Data Quality, Iceberg, Quarantine, Product Analytics & Debezium CDC):**  
https://qcodesds.github.io/aeropulse-global/?view=tech

**AeroPulse HCMC** (`aeropulse-global`) is a production-grade, **0-cost Dual-Mode Data Engineering Lakehouse** built for commuters, parents, and runners across **all 22 administrative districts of Ho Chi Minh City** (*16 Urban Districts + Thu Duc City + 5 Suburban Counties*).

It unifies **3 modern Data Engineering pillars** in one clean, test-verified repository:
1. **Open Lakehouse, Spatial IDW Fusion & Data Quality:** Live multi-source ingestion (WAQI ground sensors + Open-Meteo ECMWF CAMS batch API in 3 HTTP calls) → Pydantic Data Contracts + Spatial Anomaly Quarantine (DLQ) → Idempotent **Apache Iceberg v2** (Bronze / Silver / Quarantine) → **dbt Core** Kimball Star Schema + **Spatial IDW (`1 / d²`) Multi-Station Fusion** (`<= 15 km` Haversine with graceful CAMS satellite fallback) + **SCD Type 2 (`dbt snapshot`)** + **41 automated `dbt tests`**.
2. **Real-Time Streaming, Debezium CDC & Product Analytics:** Bilingual VI/EN Telegram Alert Bot backed by PostgreSQL OLTP (`wal_level=logical`, `REPLICA IDENTITY FULL`) → **Debezium CDC (`pgoutput`) → Redpanda** → Stateful **KTable Stream-Table Join** (watermarks, tombstones, idempotent alerts) → **Product Analytics Marts** (Activation Funnel, D1/D3/D7 Retention Cohorts, Alert Precision CTR) + **Apache Airflow TaskFlow DAG**.
3. **AWS Cloud IaC, FinOps & Production UX:** Modular **Terraform** stack (`S3` with 90-day Bronze lifecycle, `Glue Data Catalog`, `Athena` with 1 GiB scan cutoff, `CloudFront OAC` eliminating 0.09 USD/GB egress, Least-Privilege `IAM`, Graviton2 `Lambda` webhook, and `AWS Budgets` 2 USD / 5 USD alerts), plus an installable **PWA Web App** with official **GADM 4.1 22-district GeoJSON boundaries**, client-side GPS *Near Me*, 1-tap pinned districts, and quick share deep-links (`?district=...`).

---

## System Architecture

```mermaid
flowchart LR
    WAQI["WAQI / OpenAQ Ground Sensors<br/>(Live HCMC Stations)"] --> ING["Pydantic Contracts<br/>+ Spatial Cross-Check"]
    OM["Open-Meteo ECMWF CAMS<br/>(22 Districts · 2 Batch Calls)"] --> ING
    ING -- "Valid (SHA-256 Dedup)" --> SLV["Apache Iceberg v2<br/>Bronze / Silver"]
    ING -- "Offline / Spike" --> DLQ["Iceberg Quarantine (DLQ)"]

    BOT["Telegram Bot (VI/EN)<br/>& AWS Lambda Webhook"] --> PG["PostgreSQL OLTP<br/>(REPLICA IDENTITY FULL)"]
    PG --> DEB["Debezium CDC (pgoutput)<br/>-> Redpanda -> KTable Join"]

    SLV --> DBT["dbt Core + DuckDB<br/>Spatial IDW (1/d²) + SCD2<br/>8 Gold Marts · 41 Data Tests"]
    DLQ --> DBT
    PG --> DBT

    DBT --> WEB["Live VI/EN PWA Dashboard<br/>GADM 22-District GeoJSON Map<br/>GitHub Pages / CloudFront OAC"]
    DBT --> DISP["Idempotent Alert Engine<br/>(3h Cooldown + Feedback CTR)"]
    DISP --> BOT
```

> Detailed architecture & lineage breakdown: [`docs/architecture/ARCHITECTURE.md`](docs/architecture/ARCHITECTURE.md)

---

## Live Dashboard — User App & Engineering Inspector

| View | Target Audience | Powered By (dbt Gold Marts) |
| :--- | :--- | :--- |
| **1. Everyday HCMC Air App (Default)** | Commuters, parents & runners | `mart_hcmc_fused_now` (Spatial IDW `1/d²` live fusion + CAMS fallback), `fct_aqi_hourly` (48h Measured vs Forecast + `Now` marker), `mart_best_running_windows` (Top 3 cleanest outdoor hours), official GADM 22-district GeoJSON choropleth map, GPS *Near Me*, pinned favorites & PWA |
| **2. Data Quality & Lakehouse (`?view=tech`)** | Data Engineers & Hiring Managers | `mart_zone_quality_sla` (Pass Rate %, Quarantine breakdown, Freshness SLA), Iceberg v2 Snapshot IDs, SCD Type 2 version counts, downloadable `.parquet` Gold Marts |
| **3. Product Analytics & CDC (`?view=tech`)** | Product Teams & Hiring Managers | `mart_product_funnel` (5-step Activation Funnel), `mart_user_retention_cohort` (D1/D3/D7 Heatmap), `mart_alert_precision` (Feedback CTR & Helpful %), Debezium CDC topology |

---

## Development Workflow (GitHub Flow)

`main` is protected and always deployable (automatically rebuilding Gold Marts and publishing GitHub Pages on merge):
1. Branch from `main` (`feat/...`, `fix/...`, `docs/...`, `chore/...`).
2. Run `uv run ruff check .` and `uv run pytest -v` locally.
3. Open a Pull Request into `main` — CI (`test` + `terraform-validate`) must pass before Squash & Merge.

---

## Quickstart (Local, 0 USD)

```bash
# 1. Install dependencies (Python 3.11 + uv)
uv sync --extra dev

# 2. Run all unit, Iceberg, dbt Gold (IDW math), Bot/Lambda, CDC & Terraform policy tests
uv run ruff check ingestion lakehouse bot streaming orchestration tests
uv run pytest -v

# 3. Run full end-to-end build (Live API -> Iceberg -> dbt build -> Gold Export)
uv run aeropulse-build --inject-anomalies --seed-demo-product

# 4. Preview the VI/EN Web App locally
python -m http.server 8000 --directory dashboard
# Open http://localhost:8000  (or http://localhost:8000/?view=tech)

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
