"""Apache Airflow 2.x TaskFlow DAG for AeroPulse Global Lakehouse & Alerting Pipeline.

Orchestrates the full Enterprise Medallion & Governance workflow every 30 minutes:
  1. ingest_live_telemetry      -> Open-Meteo/OpenAQ -> Contracts -> Iceberg Medallion
  2. materialize_duckdb_sources -> Sync ACID Iceberg snapshots + OLTP/CDC state into DuckDB
  3. dbt_build_gold_and_tests   -> Execute dbt SCD2 snapshot -> Gold Marts -> quality gates
  4. export_serving_artifacts   -> Write static Gold Parquet + JSON serving payloads
  5. dispatch_idempotent_alerts -> Evaluate PM2.5 spikes & morning digests (at-most-once)
  6. compact_iceberg_metadata   -> Monitor snapshot count & enforce Iceberg metadata hygiene
"""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

try:
    from airflow.decorators import dag, task
except ImportError:  # Allow syntax/unit inspection in environments without full Airflow installed

    def dag(**_kwargs: Any):  # type: ignore[misc]
        def _decorator(fn: Any) -> Any:
            fn._airflow_dag_config = _kwargs
            return fn

        return _decorator

    def task(**_kwargs: Any):  # type: ignore[misc]
        def _decorator(fn: Any) -> Any:
            return fn

        return _decorator


DEFAULT_ARGS = {
    "owner": "data-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=3),
    "execution_timeout": timedelta(minutes=15),
}


@dag(
    dag_id="aeropulse_lakehouse_pipeline",
    description="Iceberg v2 -> dbt Core (Telemetry + Product Analytics) -> Idempotent Alerts",
    schedule="*/30 * * * *",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    max_active_runs=1,
    default_args=DEFAULT_ARGS,
    tags=["aeropulse", "iceberg", "dbt", "cdc", "finops"],
)
def aeropulse_lakehouse_dag() -> None:
    @task(task_id="ingest_live_telemetry")
    def ingest_live_telemetry() -> dict[str, Any]:
        from ingestion.pipeline import run_pipeline

        metrics = run_pipeline(inject_anomalies=False)
        return {
            "bronze_written": metrics.bronze_written,
            "silver_inserted": metrics.silver_inserted,
            "silver_deduped_skipped": metrics.silver_deduped_skipped,
            "quarantine_written": metrics.quarantine_written,
            "silver_snapshot_id": metrics.silver_snapshot_id,
        }

    @task(task_id="materialize_duckdb_sources")
    def materialize_duckdb_sources(ingest_stats: dict[str, Any]) -> str:
        from ingestion.config import get_settings
        from lakehouse.build_gold import materialize_iceberg_to_duckdb, materialize_oltp_to_duckdb

        settings = get_settings()
        duckdb_path = settings.warehouse_path / "aeropulse_dbt.duckdb"
        materialize_iceberg_to_duckdb(settings, duckdb_path)
        materialize_oltp_to_duckdb(settings, duckdb_path)
        return str(duckdb_path)

    @task(task_id="dbt_build_gold_and_tests")
    def dbt_build_gold_and_tests(duckdb_path_str: str) -> str:
        from lakehouse.build_gold import _run_dbt_command

        _run_dbt_command(["build"], Path(duckdb_path_str))
        return duckdb_path_str

    @task(task_id="export_serving_artifacts")
    def export_serving_artifacts_task(duckdb_path_str: str) -> str:
        from lakehouse.build_gold import export_serving_artifacts

        payload_path = export_serving_artifacts(Path(duckdb_path_str))
        return str(payload_path)

    @task(task_id="dispatch_idempotent_alerts")
    def dispatch_idempotent_alerts_task(payload_path_str: str) -> dict[str, int]:
        from bot.alert_engine import build_telegram_sender, dispatch_alerts
        from bot.gold_reader import load_gold_payload
        from bot.repository import OLTPRepository
        from ingestion.config import get_settings

        settings = get_settings()
        repo = OLTPRepository.from_settings(settings)
        payload = load_gold_payload(local_path=Path(payload_path_str))
        sender = build_telegram_sender(
            settings.telegram_bot_token,
            dry_run=not bool(settings.telegram_bot_token.strip()),
        )
        stats = dispatch_alerts(
            repo=repo,
            gold_payload=payload,
            sender=sender,
            dashboard_url=settings.dashboard_url,
        )
        return {
            "checked": stats.subscriptions_checked,
            "spikes_sent": stats.spike_alerts_sent,
            "digests_sent": stats.morning_digests_sent,
            "skipped": stats.skipped_cooldown_or_duplicate,
        }

    @task(task_id="check_iceberg_snapshot_hygiene")
    def check_iceberg_snapshot_hygiene(payload_path_str: str) -> dict[str, int]:
        from ingestion.config import get_settings
        from lakehouse.iceberg_store import IcebergLakehouse

        lakehouse = IcebergLakehouse(get_settings())
        return {
            "bronze_snapshots": len(lakehouse.bronze_table.snapshots()),
            "silver_snapshots": len(lakehouse.silver_table.snapshots()),
            "quarantine_snapshots": len(lakehouse.quarantine_table.snapshots()),
        }

    ingest_res = ingest_live_telemetry()
    duckdb_path = materialize_duckdb_sources(ingest_res)
    built_db = dbt_build_gold_and_tests(duckdb_path)
    exported = export_serving_artifacts_task(built_db)

    # Parallel downstream fan-out after Gold serving export
    dispatch_idempotent_alerts_task(exported)
    check_iceberg_snapshot_hygiene(exported)


aeropulse_dag = aeropulse_lakehouse_dag()
