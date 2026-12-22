"""AeroPulse Global Gold Layer Builder (Iceberg -> DuckDB -> dbt Core -> Static Serving Export).

Runs end-to-end:
  1. Optional live ingestion (`--skip-ingest` to reuse existing Iceberg warehouse)
  2. Materializes ACID Iceberg v2 snapshots into DuckDB `raw_iceberg` schema via PyIceberg
  3. Executes `dbt snapshot` (SCD Type 2) -> `dbt run` (Gold Marts) -> `dbt test` (Quality Gates)
  4. Exports Gold Marts as Parquet snapshots + compact JSON payload for the 0-cost Web Dashboard
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import duckdb
import pyarrow as pa
import structlog
from rich.console import Console
from rich.table import Table

from ingestion.config import MONITORED_ZONES, Settings, get_settings
from ingestion.pipeline import run_pipeline
from lakehouse.iceberg_store import (
    BRONZE_TABLE,
    QUARANTINE_ARROW_SCHEMA,
    QUARANTINE_TABLE,
    SILVER_ARROW_SCHEMA,
    SILVER_TABLE,
    IcebergLakehouse,
)
from lakehouse.oltp_sync import materialize_oltp_to_duckdb

logger = structlog.get_logger(__name__)
console = Console()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DBT_DIR = PROJECT_ROOT / "transform"
DASHBOARD_DATA_DIR = PROJECT_ROOT / "dashboard" / "data"


def _build_zone_registry_arrow() -> pa.Table:
    now_utc = datetime.now(UTC)
    rows = []
    for z in MONITORED_ZONES:
        offset = now_utc.astimezone(ZoneInfo(z.timezone)).utcoffset()
        offset_hours = int(round(offset.total_seconds() / 3600.0)) if offset else 0
        rows.append(
            {
                "zone_id": z.zone_id,
                "city": z.city,
                "district": z.district,
                "district_vi": z.district_vi,
                "country_code": z.country_code,
                "region": z.sub_region,
                "timezone": z.timezone,
                "utc_offset_hours": offset_hours,
                "latitude": z.latitude,
                "longitude": z.longitude,
            }
        )
    return pa.Table.from_pylist(rows)


def materialize_iceberg_to_duckdb(settings: Settings, duckdb_path: Path) -> dict[str, Any]:
    """Read active Apache Iceberg v2 snapshots via PyIceberg and write to DuckDB `raw_iceberg`."""
    lakehouse = IcebergLakehouse(settings)
    duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    now_utc = datetime.now(UTC)

    silver_tbl = lakehouse.silver_table
    quarantine_tbl = lakehouse.quarantine_table
    bronze_tbl = lakehouse.bronze_table

    silver_arrow = (
        silver_tbl.scan().to_arrow()
        if silver_tbl.current_snapshot() is not None
        else pa.Table.from_pylist([], schema=SILVER_ARROW_SCHEMA)
    )
    quarantine_arrow = (
        quarantine_tbl.scan().to_arrow()
        if quarantine_tbl.current_snapshot() is not None
        else pa.Table.from_pylist([], schema=QUARANTINE_ARROW_SCHEMA)
    )
    zone_registry_arrow = _build_zone_registry_arrow()

    snap_meta_rows = [
        {
            "table_name": BRONZE_TABLE,
            "snapshot_id": str(bronze_tbl.current_snapshot().snapshot_id)
            if bronze_tbl.current_snapshot()
            else "none",
            "row_count": bronze_tbl.scan().to_arrow().num_rows
            if bronze_tbl.current_snapshot()
            else 0,
            "exported_at_utc": now_utc,
        },
        {
            "table_name": SILVER_TABLE,
            "snapshot_id": str(silver_tbl.current_snapshot().snapshot_id)
            if silver_tbl.current_snapshot()
            else "none",
            "row_count": silver_arrow.num_rows,
            "exported_at_utc": now_utc,
        },
        {
            "table_name": QUARANTINE_TABLE,
            "snapshot_id": str(quarantine_tbl.current_snapshot().snapshot_id)
            if quarantine_tbl.current_snapshot()
            else "none",
            "row_count": quarantine_arrow.num_rows,
            "exported_at_utc": now_utc,
        },
    ]
    snap_meta_arrow = pa.Table.from_pylist(snap_meta_rows)

    with duckdb.connect(str(duckdb_path)) as con:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw_iceberg")
        con.register("silver_arrow", silver_arrow)
        con.register("quarantine_arrow", quarantine_arrow)
        con.register("zone_registry_arrow", zone_registry_arrow)
        con.register("snap_meta_arrow", snap_meta_arrow)

        con.execute(
            "CREATE OR REPLACE TABLE raw_iceberg.silver_telemetry_clean "
            "AS SELECT * FROM silver_arrow"
        )
        con.execute(
            "CREATE OR REPLACE TABLE raw_iceberg.quarantine_telemetry_errors "
            "AS SELECT * FROM quarantine_arrow"
        )
        con.execute(
            "CREATE OR REPLACE TABLE raw_iceberg.zone_registry "
            "AS SELECT * FROM zone_registry_arrow"
        )
        con.execute(
            "CREATE OR REPLACE TABLE raw_iceberg.iceberg_snapshot_metadata "
            "AS SELECT * FROM snap_meta_arrow"
        )

    logger.info(
        "iceberg_materialized_to_duckdb",
        duckdb_path=str(duckdb_path),
        silver_rows=silver_arrow.num_rows,
        quarantine_rows=quarantine_arrow.num_rows,
    )
    return {
        "silver_rows": silver_arrow.num_rows,
        "quarantine_rows": quarantine_arrow.num_rows,
        "snapshots": snap_meta_rows,
    }


def _run_dbt_command(subcommand: list[str], duckdb_path: Path) -> None:
    dbt_bin = Path(sys.executable).parent / ("dbt.exe" if os.name == "nt" else "dbt")
    cmd = [
        str(dbt_bin),
        *subcommand,
        "--no-send-anonymous-usage-stats",
        "--project-dir",
        str(DBT_DIR),
        "--profiles-dir",
        str(DBT_DIR),
    ]
    env = os.environ.copy()
    env["AEROPULSE_DUCKDB_PATH"] = str(duckdb_path.resolve())
    env["PYTHONIOENCODING"] = "utf-8"

    logger.info("running_dbt", cmd=" ".join(subcommand))
    result = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding="utf-8")
    if result.stdout:
        console.print(result.stdout.strip())
    if result.returncode != 0:
        if result.stderr:
            console.print(f"[red]{result.stderr.strip()}[/red]")
        raise RuntimeError(f"dbt {' '.join(subcommand)} failed with exit code {result.returncode}")


def _serialize_value(val: Any) -> Any:
    if isinstance(val, datetime):
        if val.tzinfo is not None:
            return val.astimezone(UTC).isoformat()
        return val.strftime("%Y-%m-%dT%H:%M:%S")
    if hasattr(val, "isoformat"):
        return val.isoformat()
    return val


def _fetch_dicts(con: duckdb.DuckDBPyConnection, query: str) -> list[dict[str, Any]]:
    cur = con.execute(query)
    cols = [desc[0] for desc in cur.description]
    return [
        {col: _serialize_value(val) for col, val in zip(cols, row, strict=True)}
        for row in cur.fetchall()
    ]


def export_serving_artifacts(duckdb_path: Path, output_dir: Path = DASHBOARD_DATA_DIR) -> Path:
    """Export dbt Gold Marts as Parquet snapshots + compact JSON payload for GitHub Pages UI."""
    output_dir.mkdir(parents=True, exist_ok=True)
    generated_at_utc = datetime.now(UTC).isoformat()

    with duckdb.connect(str(duckdb_path), read_only=True) as con:
        # 1. Export Gold Marts as real Parquet files (for DuckDB-WASM / analysts / downstream)
        for mart in (
            "dim_zone",
            "fct_aqi_hourly",
            "mart_best_running_windows",
            "mart_zone_quality_sla",
            "mart_product_funnel",
            "mart_user_retention_cohort",
            "mart_alert_precision",
        ):
            parquet_path = (output_dir / f"{mart}.parquet").as_posix()
            con.execute(f"COPY main_gold.{mart} TO '{parquet_path}' (FORMAT PARQUET)")

        # 2. Build compact JSON serving payload for instant Web Dashboard load
        region_order_sql = """
            CASE region
                WHEN 'Central' THEN 1
                WHEN 'East' THEN 2
                WHEN 'South' THEN 3
                WHEN 'West' THEN 4
                WHEN 'North' THEN 5
                WHEN 'Suburban' THEN 6
                ELSE 7
            END
        """
        zones = _fetch_dicts(
            con,
            f"""
            SELECT *
            FROM main_gold.dim_zone
            ORDER BY {region_order_sql}, district
            """,
        )

        latest_per_zone = _fetch_dicts(
            con,
            f"""
            WITH ranked AS (
                SELECT
                    *,
                    ROW_NUMBER() OVER (
                        PARTITION BY zone_id
                        ORDER BY observed_at_utc DESC
                    ) AS rn
                FROM main_gold.fct_aqi_hourly
                WHERE is_forecast = FALSE
            )
            SELECT
                zone_id, city, district, district_vi, country_code, region,
                observed_at_utc, observed_at_local, local_hour,
                ROUND(pm25, 1) AS pm25,
                ROUND(pm10, 1) AS pm10,
                us_aqi, eu_aqi,
                ROUND(no2, 1) AS no2,
                ROUND(ozone, 1) AS ozone,
                ROUND(temperature_c, 1) AS temperature_c,
                ROUND(relative_humidity_pct, 0) AS relative_humidity_pct,
                ROUND(wind_speed_kmh, 1) AS wind_speed_kmh,
                ROUND(COALESCE(precipitation_mm, 0.0), 1) AS precipitation_mm,
                aqi_category, aqi_color_hex, running_score,
                pm25_rolling_24h_avg, pm25_delta_prev_hour
            FROM ranked
            WHERE rn = 1
            ORDER BY {region_order_sql}, district
            """,
        )

        hourly_series = _fetch_dicts(
            con,
            """
            SELECT
                zone_id,
                observed_at_utc,
                observed_at_local,
                local_hour,
                is_forecast,
                ROUND(pm25, 1) AS pm25,
                ROUND(pm10, 1) AS pm10,
                us_aqi,
                ROUND(temperature_c, 1) AS temperature_c,
                ROUND(relative_humidity_pct, 0) AS relative_humidity_pct,
                ROUND(COALESCE(precipitation_mm, 0.0), 1) AS precipitation_mm,
                running_score,
                pm25_rolling_24h_avg,
                aqi_category,
                aqi_color_hex
            FROM main_gold.fct_aqi_hourly
            ORDER BY zone_id, observed_at_utc
            """,
        )

        running_windows = _fetch_dicts(
            con,
            """
            SELECT *
            FROM main_gold.mart_best_running_windows
            ORDER BY zone_id, display_order
            """,
        )

        quality_sla = _fetch_dicts(
            con,
            f"""
            SELECT *
            FROM main_gold.mart_zone_quality_sla
            ORDER BY {region_order_sql}, district
            """,
        )

        quarantine_breakdown = _fetch_dicts(
            con,
            """
            SELECT
                failure_reason,
                COUNT(*) AS record_count,
                MAX(quarantined_at_utc) AS last_seen_utc
            FROM main_staging.stg_quarantine_errors
            GROUP BY 1
            ORDER BY record_count DESC, failure_reason ASC
            """,
        )

        snapshots = _fetch_dicts(
            con,
            "SELECT * FROM raw_iceberg.iceberg_snapshot_metadata ORDER BY table_name",
        )

        scd_history_count = con.execute(
            "SELECT COUNT(*) FROM snapshots.snap_dim_zone"
        ).fetchone()[0]

        product_meta_rows = _fetch_dicts(con, "SELECT * FROM raw_oltp.product_source_meta LIMIT 1")
        product_funnel = _fetch_dicts(
            con, "SELECT * FROM main_gold.mart_product_funnel ORDER BY step_order"
        )
        retention_cohorts = _fetch_dicts(
            con, "SELECT * FROM main_gold.mart_user_retention_cohort ORDER BY cohort_date DESC"
        )
        alert_precision = _fetch_dicts(
            con, "SELECT * FROM main_gold.mart_alert_precision ORDER BY alert_type"
        )

    total_clean = sum(int(r["clean_records"]) for r in quality_sla)
    total_quarantined = sum(int(r["quarantined_records"]) for r in quality_sla)
    total_all = total_clean + total_quarantined
    overall_pass_rate = round(100.0 * total_clean / total_all, 2) if total_all > 0 else 100.0

    # Group time-series and running windows by zone_id for O(1) lookup in browser
    series_by_zone: dict[str, list[dict[str, Any]]] = {}
    for row in hourly_series:
        series_by_zone.setdefault(row["zone_id"], []).append(row)

    windows_by_zone: dict[str, list[dict[str, Any]]] = {}
    for row in running_windows:
        windows_by_zone.setdefault(row["zone_id"], []).append(row)

    payload = {
        "meta": {
            "generated_at_utc": generated_at_utc,
            "project": "AeroPulse HCMC",
            "city": "Ho Chi Minh City",
            "architecture": "Apache Iceberg v2 -> DuckDB -> dbt Core -> Static Serving",
            "total_zones": len(zones),
            "total_clean_records": total_clean,
            "total_quarantined_records": total_quarantined,
            "overall_quality_pass_rate_pct": overall_pass_rate,
            "scd_type2_versions": scd_history_count,
            "iceberg_snapshots": snapshots,
        },
        "zones": zones,
        "latest": latest_per_zone,
        "series_by_zone": series_by_zone,
        "running_windows_by_zone": windows_by_zone,
        "quality_sla": quality_sla,
        "quarantine_breakdown": quarantine_breakdown,
        "product_analytics": {
            "source_meta": product_meta_rows[0] if product_meta_rows else {"data_mode": "empty"},
            "funnel": product_funnel,
            "retention_cohorts": retention_cohorts,
            "alert_precision": alert_precision,
        },
    }

    payload_path = output_dir / "dashboard_payload.json"
    payload_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # Render Gold summary table in terminal
    summary = Table(title="Gold Layer Export Complete (dbt Core + DuckDB)")
    summary.add_column("Gold Artifact", style="bold")
    summary.add_column("Details", justify="right")
    summary.add_row("dim_zone (SCD Type 2 active)", f"{len(zones)} zones")
    summary.add_row("fct_aqi_hourly (Parquet + JSON)", f"{len(hourly_series)} rows")
    summary.add_row("mart_best_running_windows", f"{len(running_windows)} windows")
    summary.add_row("Overall Data Quality Pass Rate", f"[green]{overall_pass_rate}%[/green]")
    summary.add_row("Dashboard Payload", str(payload_path))
    console.print(summary)

    return payload_path


def run_build(
    skip_ingest: bool = False,
    inject_anomalies: bool = False,
    seed_demo_product: bool = False,
) -> Path:
    settings = get_settings()
    duckdb_path = settings.warehouse_path / "aeropulse_dbt.duckdb"

    if not skip_ingest:
        run_pipeline(inject_anomalies=inject_anomalies)

    materialize_iceberg_to_duckdb(settings, duckdb_path)
    materialize_oltp_to_duckdb(settings, duckdb_path, seed_demo_if_empty=seed_demo_product)
    # `dbt build` executes staging -> SCD2 snapshot -> Gold marts -> all dbt tests in DAG order
    _run_dbt_command(["build"], duckdb_path)
    return export_serving_artifacts(duckdb_path)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build AeroPulse Global Gold Marts (Iceberg -> dbt Core -> Dashboard Export)"
    )
    parser.add_argument(
        "--skip-ingest",
        action="store_true",
        help="Skip live API ingestion and build Gold Marts from existing Iceberg warehouse",
    )
    parser.add_argument(
        "--inject-anomalies",
        action="store_true",
        help="Inject synthetic sensor anomalies to populate Quarantine SLA metrics",
    )
    parser.add_argument(
        "--seed-demo-product",
        action="store_true",
        help="Seed deterministic CDC simulation cohort if OLTP database has 0 real users",
    )
    args = parser.parse_args()
    run_build(
        skip_ingest=args.skip_ingest,
        inject_anomalies=args.inject_anomalies,
        seed_demo_product=args.seed_demo_product,
    )


if __name__ == "__main__":
    main()
