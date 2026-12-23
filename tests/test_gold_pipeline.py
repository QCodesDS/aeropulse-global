"""End-to-end integration test: Apache Iceberg -> DuckDB -> dbt Core (SCD2 + Gold + Tests)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ingestion.config import MONITORED_ZONES, Settings
from ingestion.contracts import compute_record_id, validate_and_split_batch
from lakehouse.build_gold import (
    _run_dbt_command,
    export_serving_artifacts,
    materialize_iceberg_to_duckdb,
)
from lakehouse.iceberg_store import IcebergLakehouse
from lakehouse.oltp_sync import materialize_oltp_to_duckdb


def test_iceberg_to_dbt_gold_and_serving_export(tmp_path: Path) -> None:
    settings = Settings(
        storage_mode="local",
        local_warehouse_dir=str(tmp_path / "warehouse"),
        database_url="",
        local_oltp_sqlite_path=str(tmp_path / "oltp_empty.db"),
    )
    lakehouse = IcebergLakehouse(settings)

    now_hour = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    raw_records: list[dict] = []

    # Create observed (past 3h) + forecast (next 24h) rows across all 10 monitored zones
    for zone in MONITORED_ZONES:
        for offset_h in range(-2, 24):
            ts = now_hour + timedelta(hours=offset_h)
            is_forecast = offset_h > 0
            raw_records.append(
                {
                    "record_id": compute_record_id("open_meteo", zone.zone_id, ts),
                    "source": "open_meteo",
                    "zone_id": zone.zone_id,
                    "city": zone.city,
                    "district": zone.district,
                    "country_code": zone.country_code,
                    "latitude": zone.latitude,
                    "longitude": zone.longitude,
                    "observed_at_utc": ts,
                    "observed_date": ts.date(),
                    "pm25": 18.0 + (offset_h % 6) * 4.0,
                    "pm10": 28.0 + (offset_h % 6) * 5.0,
                    "us_aqi": 62 + (offset_h % 6) * 8,
                    "eu_aqi": 45,
                    "no2": 15.0,
                    "ozone": 40.0,
                    "temperature_c": 22.0,
                    "relative_humidity_pct": 65.0,
                    "wind_speed_kmh": 10.0,
                    "precipitation_mm": 0.0,
                    "is_forecast": is_forecast,
                    "ingested_at_utc": now_hour,
                    "batch_id": "test-gold-batch",
                }
            )

    # Add 2 WAQI physical ground stations at exact 1.0 km and 2.0 km from District 1
    # to mathematically verify Inverse Distance Weighting (1 / d^2):
    # w1 = 1/1^2 = 1.0 (AQI=80, PM2.5=26.0), w2 = 1/2^2 = 0.25 (AQI=40, PM2.5=10.0)
    # Expected IDW: AQI = round((80*1 + 40*0.25)/1.25) = 72, PM2.5 = 22.8
    d1 = MONITORED_ZONES[0]
    raw_records.extend(
        [
            {
                "record_id": compute_record_id("waqi", "waqi-station-near", now_hour),
                "source": "waqi",
                "zone_id": "waqi-station-near",
                "city": "Ho Chi Minh City",
                "district": "Test Station Near (1km)",
                "country_code": "VN",
                "latitude": round(d1.latitude + 1.0 / 111.195, 6),
                "longitude": d1.longitude,
                "observed_at_utc": now_hour,
                "observed_date": now_hour.date(),
                "pm25": 26.0,
                "pm10": None,
                "us_aqi": 80,
                "is_forecast": False,
                "ingested_at_utc": now_hour,
                "batch_id": "test-gold-batch",
            },
            {
                "record_id": compute_record_id("waqi", "waqi-station-far", now_hour),
                "source": "waqi",
                "zone_id": "waqi-station-far",
                "city": "Ho Chi Minh City",
                "district": "Test Station Far (2km)",
                "country_code": "VN",
                "latitude": round(d1.latitude - 2.0 / 111.195, 6),
                "longitude": d1.longitude,
                "observed_at_utc": now_hour,
                "observed_date": now_hour.date(),
                "pm25": 10.0,
                "pm10": None,
                "us_aqi": 40,
                "is_forecast": False,
                "ingested_at_utc": now_hour,
                "batch_id": "test-gold-batch",
            },
        ]
    )

    # Add 1 faulty record to verify Quarantine flows into mart_zone_quality_sla
    bad_zone = MONITORED_ZONES[0]
    raw_records.append(
        {
            "record_id": "bad-sensor-rec-1",
            "source": "open_meteo",
            "zone_id": bad_zone.zone_id,
            "city": bad_zone.city,
            "district": bad_zone.district,
            "country_code": bad_zone.country_code,
            "latitude": bad_zone.latitude,
            "longitude": bad_zone.longitude,
            "observed_at_utc": now_hour,
            "observed_date": now_hour.date(),
            "pm25": -99.0,
            "pm10": 30.0,
            "us_aqi": 50,
            "is_forecast": False,
            "ingested_at_utc": now_hour,
            "batch_id": "test-gold-batch",
        }
    )

    valid, quarantined = validate_and_split_batch(raw_records, batch_id="test-gold-batch")
    assert len(quarantined) == 1
    lakehouse.append_silver_idempotent(valid)
    lakehouse.append_quarantine(quarantined)

    duckdb_path = tmp_path / "warehouse" / "test_dbt.duckdb"
    materialize_iceberg_to_duckdb(settings, duckdb_path)
    materialize_oltp_to_duckdb(settings, duckdb_path, seed_demo_if_empty=True)

    _run_dbt_command(["build"], duckdb_path)

    serving_dir = tmp_path / "serving"
    payload_path = export_serving_artifacts(duckdb_path, output_dir=serving_dir)
    assert payload_path.exists()
    assert (serving_dir / "fct_aqi_hourly.parquet").exists()
    assert (serving_dir / "mart_best_running_windows.parquet").exists()
    assert (serving_dir / "mart_zone_quality_sla.parquet").exists()
    assert (serving_dir / "mart_product_funnel.parquet").exists()
    assert (serving_dir / "mart_user_retention_cohort.parquet").exists()
    assert (serving_dir / "mart_alert_precision.parquet").exists()

    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    assert payload["meta"]["total_zones"] == len(MONITORED_ZONES)
    assert payload["meta"]["total_quarantined_records"] == 1
    assert len(payload["latest"]) == len(MONITORED_ZONES)
    latest_by_id = {row["zone_id"]: row for row in payload["latest"]}
    d1_row = latest_by_id[d1.zone_id]
    assert d1_row["data_source_type"] == "GROUND_SENSOR"
    assert d1_row["fusion_method"] == "IDW_MULTI_STATION"
    assert d1_row["stations_used_count"] == 2
    assert d1_row["us_aqi"] == 72
    assert d1_row["pm25"] == 22.8

    can_gio_row = latest_by_id["hcmc-can-gio"]
    assert can_gio_row["data_source_type"] == "SATELLITE_MODEL"
    assert can_gio_row["fusion_method"] == "CAMS_SATELLITE"
    assert can_gio_row["stations_used_count"] == 0

    assert len(payload["running_windows_by_zone"][bad_zone.zone_id]) >= 3
    assert len(payload["product_analytics"]["funnel"]) == 5
    assert len(payload["product_analytics"]["retention_cohorts"]) >= 5
    assert len(payload["product_analytics"]["alert_precision"]) == 2
