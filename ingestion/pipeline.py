"""AeroPulse Global Sprint 1 End-to-End Ingestion & Iceberg Pipeline CLI."""

from __future__ import annotations

import argparse
import uuid
from datetime import UTC, datetime
from typing import Any

import structlog
from rich.console import Console
from rich.table import Table

from ingestion.collectors.open_meteo import collect_open_meteo
from ingestion.collectors.openaq import collect_openaq
from ingestion.collectors.waqi import collect_waqi
from ingestion.config import MONITORED_ZONES, get_settings
from ingestion.contracts import compute_record_id, validate_and_split_batch
from lakehouse.iceberg_store import IcebergLakehouse, WriteMetrics

logger = structlog.get_logger(__name__)
console = Console()


def _build_synthetic_faulty_records(batch_id: str) -> list[dict[str, Any]]:
    """Generate realistic faulty sensor payloads across HCMC districts to test Quarantine."""
    now_utc = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    z1 = MONITORED_ZONES[0]  # District 1
    z2 = MONITORED_ZONES[1]  # District 3
    z3 = MONITORED_ZONES[2]  # District 4

    return [
        # 1. Negative PM2.5 sensor glitch
        {
            "record_id": compute_record_id("open_meteo", z1.zone_id, now_utc) + "_neg",
            "source": "open_meteo",
            "zone_id": z1.zone_id,
            "city": z1.city,
            "district": z1.district,
            "country_code": "VN",
            "latitude": z1.latitude,
            "longitude": z1.longitude,
            "observed_at_utc": now_utc,
            "observed_date": now_utc.date(),
            "pm25": -42.5,
            "pm10": 60.0,
            "us_aqi": 110,
            "is_forecast": False,
            "ingested_at_utc": now_utc,
            "batch_id": batch_id,
        },
        # 2. Optical sensor particle physics breach (PM2.5 = 240 while PM10 = 40)
        {
            "record_id": compute_record_id("open_meteo", z2.zone_id, now_utc) + "_phys",
            "source": "open_meteo",
            "zone_id": z2.zone_id,
            "city": z2.city,
            "district": z2.district,
            "country_code": "VN",
            "latitude": z2.latitude,
            "longitude": z2.longitude,
            "observed_at_utc": now_utc,
            "observed_date": now_utc.date(),
            "pm25": 240.0,
            "pm10": 40.0,
            "us_aqi": 280,
            "is_forecast": False,
            "ingested_at_utc": now_utc,
            "batch_id": batch_id,
        },
        # 3. Complete sensor dropout (all core AQ fields null)
        {
            "record_id": compute_record_id("open_meteo", z3.zone_id, now_utc) + "_null",
            "source": "open_meteo",
            "zone_id": z3.zone_id,
            "city": z3.city,
            "district": z3.district,
            "country_code": "VN",
            "latitude": z3.latitude,
            "longitude": z3.longitude,
            "observed_at_utc": now_utc,
            "observed_date": now_utc.date(),
            "pm25": None,
            "pm10": None,
            "us_aqi": None,
            "is_forecast": False,
            "ingested_at_utc": now_utc,
            "batch_id": batch_id,
        },
    ]


def run_pipeline(inject_anomalies: bool = False) -> WriteMetrics:
    settings = get_settings()
    batch_id = f"batch-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}"

    logger.info(
        "pipeline_started",
        batch_id=batch_id,
        storage_mode=settings.storage_mode,
        zones_count=len(MONITORED_ZONES),
    )

    # 1. Collect live telemetry from Open-Meteo (+ optional WAQI & OpenAQ ground stations)
    bronze_om, raw_om = collect_open_meteo(batch_id=batch_id)
    bronze_waqi, raw_waqi = collect_waqi(batch_id=batch_id, api_token=settings.waqi_api_token)
    bronze_oaq, raw_oaq = collect_openaq(batch_id=batch_id, api_key=settings.openaq_api_key)

    all_bronze = bronze_om + bronze_waqi + bronze_oaq
    all_raw = raw_om + raw_waqi + raw_oaq

    if inject_anomalies:
        faulty = _build_synthetic_faulty_records(batch_id=batch_id)
        all_raw.extend(faulty)
        logger.warning("synthetic_anomalies_injected", count=len(faulty))

    # 2. Enforce Pydantic Data Contracts + Spatial Anomaly Cross-Check
    valid_silver, quarantined = validate_and_split_batch(all_raw, batch_id=batch_id)

    # 3. Write Bronze -> Silver (Idempotent) -> Quarantine into Apache Iceberg
    lakehouse = IcebergLakehouse(settings)
    bronze_written = lakehouse.append_bronze(all_bronze)
    silver_inserted, silver_deduped, silver_snap = lakehouse.append_silver_idempotent(valid_silver)
    quarantine_written, quarantine_snap = lakehouse.append_quarantine(quarantined)

    metrics = WriteMetrics(
        bronze_written=bronze_written,
        silver_inserted=silver_inserted,
        silver_deduped_skipped=silver_deduped,
        quarantine_written=quarantine_written,
        silver_snapshot_id=silver_snap,
        quarantine_snapshot_id=quarantine_snap,
    )

    _render_summary(batch_id, settings.storage_mode, metrics, lakehouse)
    return metrics


def _render_summary(
    batch_id: str,
    storage_mode: str,
    metrics: WriteMetrics,
    lakehouse: IcebergLakehouse,
) -> None:
    console.print("\n[bold cyan]AeroPulse Global — Ingestion Run Complete[/bold cyan]")
    console.print(f"Batch ID: [bold]{batch_id}[/bold] | Storage Mode: [bold]{storage_mode}[/bold]")

    summary = Table(title="Lakehouse Write Metrics (Apache Iceberg v2)")
    summary.add_column("Layer / Metric", style="bold")
    summary.add_column("Value", justify="right")
    summary.add_row("Bronze Raw Payloads Appended", str(metrics.bronze_written))
    summary.add_row("Silver Clean Rows Inserted (New)", f"[green]{metrics.silver_inserted}[/green]")
    summary.add_row("Silver Duplicates Skipped (Idempotent)", str(metrics.silver_deduped_skipped))
    summary.add_row(
        "Quarantine Rows Captured",
        f"[yellow]{metrics.quarantine_written}[/yellow]"
        if metrics.quarantine_written
        else "0",
    )
    summary.add_row("Silver Iceberg Snapshot ID", str(metrics.silver_snapshot_id))
    console.print(summary)

    latest_rows = lakehouse.query_latest_city_snapshot()
    if latest_rows:
        live_tbl = Table(title="Latest Live Urban Telemetry (DuckDB over Iceberg Silver)")
        live_tbl.add_column("Country")
        live_tbl.add_column("City")
        live_tbl.add_column("District")
        live_tbl.add_column("Observed (UTC)")
        live_tbl.add_column("PM2.5", justify="right")
        live_tbl.add_column("PM10", justify="right")
        live_tbl.add_column("US AQI", justify="right")
        live_tbl.add_column("Temp (C)", justify="right")
        live_tbl.add_column("Humidity %", justify="right")

        for row in latest_rows:
            aqi = row["us_aqi"]
            aqi_str = str(aqi) if aqi is not None else "-"
            if aqi is not None:
                if aqi >= 151:
                    aqi_str = f"[bold red]{aqi}[/bold red]"
                elif aqi >= 101:
                    aqi_str = f"[yellow]{aqi}[/yellow]"
                elif aqi <= 50:
                    aqi_str = f"[green]{aqi}[/green]"

            obs_ts = row["observed_at_utc"]
            obs_utc_str = (
                obs_ts.astimezone(UTC).strftime("%Y-%m-%d %H:%M")
                if isinstance(obs_ts, datetime)
                else str(obs_ts)[:16]
            )

            live_tbl.add_row(
                row["country_code"],
                row["city"],
                row["district"],
                obs_utc_str,
                str(row["pm25"]),
                str(row["pm10"]),
                aqi_str,
                str(row["temp_c"]),
                str(row["humidity_pct"]),
            )
        console.print(live_tbl)


def main() -> None:
    parser = argparse.ArgumentParser(description="AeroPulse Global Telemetry Ingestion Pipeline")
    parser.add_argument(
        "--inject-anomalies",
        action="store_true",
        help="Inject synthetic faulty sensor payloads to test Quarantine & Data Contracts",
    )
    args = parser.parse_args()
    run_pipeline(inject_anomalies=args.inject_anomalies)


if __name__ == "__main__":
    main()
