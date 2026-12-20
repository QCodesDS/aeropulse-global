# AeroPulse Global — Real-Time Urban Telemetry, CDC & Product Analytics Lakehouse

AeroPulse Global is a **0-cost Dual-Mode Data Engineering Lakehouse** built for real-time hyper-local air quality & micro-climate alerting across **6 Global & Vietnam cities** (Hanoi, Ho Chi Minh City, Singapore, Tokyo, London, New York).

## Architecture Overview (Dual-Mode FinOps)

- **Enterprise / Local Mode:** Docker Compose (PostgreSQL with `wal_level=logical` + Debezium CDC + Redpanda + MinIO S3 + Airflow) & Terraform AWS (S3, Glue Data Catalog, Athena, CloudFront, Budgets Alert).
- **Live 0-Cost Serverless Mode:** GitHub Actions scheduled ingestion + AWS Lambda/Cloudflare Workers Telegram Bot + Neon Postgres + S3/R2 Apache Iceberg + DuckDB-WASM Public Dashboard.

### Sprint Progress
- [x] **Sprint 1:** Live multi-city ingestion (Open-Meteo + optional OpenAQ v3), Pydantic Data Contracts, Same-City Spatial Anomaly Quarantine, and Idempotent **Apache Iceberg v2** Bronze/Silver/Quarantine Lakehouse.
- [ ] **Sprint 2:** `dbt Core` Medallion modeling (SCD Type 2 Station SLA, Gold marts, automated `dbt tests`) + EN/VN Telegram Alert Bot backed by PostgreSQL OLTP.
- [ ] **Sprint 3:** PostgreSQL → Debezium CDC → Redpanda Stream-Table Join + Product Analytics Mart (DAU/MAU, Activation Funnel, D7/D30 Retention Cohort) + Airflow orchestration.
- [ ] **Sprint 4:** AWS Terraform IaC (S3, Glue, CloudFront, Budgets Alert), GitHub Actions CI/CD, and Public DuckDB-WASM Dashboard.

## Quickstart (Local, 0 USD)

```bash
# 1. Install dependencies with uv
uv sync --extra dev

# 2. Run contract & idempotency tests
uv run pytest -v

# 3. Run live ingestion against real Open-Meteo APIs -> Apache Iceberg
uv run aeropulse-ingest

# 4. Run again to verify idempotent deduplication + test Quarantine fault injection
uv run aeropulse-ingest --inject-anomalies
```

### Optional: Start Local S3 (MinIO) + PostgreSQL OLTP (Docker)

```bash
docker compose -f docker/docker-compose.yml up -d
# Then set STORAGE_MODE=minio in .env and run:
uv run aeropulse-ingest
```
