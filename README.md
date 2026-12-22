# AeroPulse Global — Real-Time Urban Telemetry, CDC & Product Analytics Lakehouse

🌐 **Live Public Dashboard (EN / VI, auto-refreshed every 2 hours, 0 USD/mo):**  
👉 **https://qcodesds.github.io/aeropulse-global/**

AeroPulse Global is a **0-cost Dual-Mode Data Engineering Lakehouse** built for real-time hyper-local air quality & micro-climate alerting across **10 zones in 6 Global & Vietnam cities** (Hanoi: Cau Giay / Hoan Kiem / Tay Ho, Ho Chi Minh City: District 1 / Thu Duc / Binh Thanh, Singapore, Tokyo, London, New York).

## Architecture Overview (Dual-Mode FinOps)

- **Live 0-Cost Serverless Mode (Production 24/7):** GitHub Actions (`Open-Meteo` → `Apache Iceberg v2` → `dbt Core + DuckDB` → `GitHub Pages` static Gold Parquet & JSON serving) + upcoming Telegram Alert Bot & Neon Postgres.
- **Enterprise / Local Mode:** Docker Compose (PostgreSQL with `wal_level=logical` + Debezium CDC + Redpanda + MinIO S3 + Airflow) & Terraform AWS (S3, Glue Data Catalog, Athena, CloudFront, Budgets Alert).

### Sprint Progress
- [x] **Sprint 1:** Live multi-city ingestion (Open-Meteo + optional OpenAQ v3), Pydantic Data Contracts, Same-City Spatial Anomaly Quarantine, and Idempotent **Apache Iceberg v2** Bronze/Silver/Quarantine Lakehouse.
- [x] **Sprint 2A & 2B:** `dbt Core` + `DuckDB` Kimball Star Schema (`dim_zone` backed by **SCD Type 2 `dbt snapshot`**, `fct_aqi_hourly` with 24h rolling windows, `mart_best_running_windows`, `mart_zone_quality_sla`, **21 automated `dbt tests`**) + Bilingual (EN/VI) Public Web Dashboard deployed live on GitHub Pages.
- [x] **Sprint 2C:** EN/VN Telegram Alert Bot (`bot/telegram_bot.py` + AWS Lambda webhook `bot/lambda_handler.py`), dual-mode OLTP repository (PostgreSQL `REPLICA IDENTITY FULL` + SQLite fallback), and idempotent Alert Dispatch Engine (`aeropulse-dispatch`) with 3h cooldown & inline user feedback buttons.
- [x] **Sprint 3:** PostgreSQL (`pgoutput`) → **Debezium CDC** → **Redpanda** + stateful **Stream-Table Join** (`streaming/`, handling `c/u/d/r`, tombstones, event-time watermarks & idempotency) + **Product Analytics Gold Marts** (`mart_product_funnel`, `mart_user_retention_cohort`, `mart_alert_precision`) + **Apache Airflow TaskFlow DAG** (`orchestration/`) + Dashboard Tab 3.
- [ ] **Sprint 4:** AWS Terraform IaC (S3, Glue Data Catalog, Athena, CloudFront, Budgets Alert) & cloud migration playbook.

## Quickstart (Local, 0 USD)

```bash
# 1. Install dependencies with uv
uv sync --extra dev

# 2. Run contract, Iceberg idempotency & dbt Gold integration tests
uv run pytest -v

# 3. Run full end-to-end build (Live API -> Iceberg -> dbt snapshot/run/test -> Dashboard export)
uv run aeropulse-build

# 4. Preview the Web Dashboard locally
python -m http.server 8000 --directory dashboard
# Open http://localhost:8000
```

### Optional: Start Local S3 (MinIO) + PostgreSQL OLTP (Docker)

```bash
docker compose -f docker/docker-compose.yml up -d
# Then set STORAGE_MODE=minio in .env and run:
uv run aeropulse-build
```
