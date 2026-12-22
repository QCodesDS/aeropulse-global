"""Tests for WAQI Ground-Sensor Collector, Offline Quarantine & dbt Haversine Geospatial Fusion."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from ingestion.collectors.waqi import parse_waqi_stations, us_aqi_to_pm25
from ingestion.config import MONITORED_ZONES, Settings
from ingestion.contracts import compute_record_id, validate_and_split_batch
from lakehouse.build_gold import (
    _run_dbt_command,
    export_serving_artifacts,
    materialize_iceberg_to_duckdb,
)
from lakehouse.iceberg_store import IcebergLakehouse
from lakehouse.oltp_sync import materialize_oltp_to_duckdb


def test_epa_inverse_pm25_and_waqi_offline_sensor_quarantine() -> None:
    assert us_aqi_to_pm25(0) == 0.0
    assert us_aqi_to_pm25(50) == 9.0
    assert us_aqi_to_pm25(150) == 55.4
    assert us_aqi_to_pm25(None) is None

    now = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)
    raw = parse_waqi_stations(
        [
            {
                "uid": 8641,
                "lat": 10.783,
                "lon": 106.700,
                "aqi": "142",
                "station": {
                    "name": "Ho Chi Minh City US Consulate",
                    "time": now.isoformat(),
                },
            },
            {
                "uid": 9999,
                "lat": 10.800,
                "lon": 106.710,
                "aqi": "-",  # Offline ground station -> must go to Quarantine
                "station": {"name": "Offline Sensor HCMC", "time": now.isoformat()},
            },
        ],
        batch_id="waqi-test-1",
        now_utc=now,
    )
    clean, quarantined = validate_and_split_batch(raw, batch_id="waqi-test-1")
    assert len(clean) == 1
    assert clean[0].source == "waqi"
    assert clean[0].us_aqi == 142
    assert len(quarantined) == 1
    assert quarantined[0].failure_reason == "sensor_dropout_all_null"


def test_dbt_haversine_fusion_prefers_ground_sensor_within_15km(tmp_path: Path) -> None:
    """Verify District 1 (~0.8km) fuses to WAQI ground sensor while Can Gio (~48km) uses model."""
    settings = Settings(
        storage_mode="local",
        local_warehouse_dir=str(tmp_path / "warehouse"),
        database_url="",
        local_oltp_sqlite_path=str(tmp_path / "empty_oltp.db"),
    )
    lakehouse = IcebergLakehouse(settings)
    now_hour = datetime.now(UTC).replace(minute=0, second=0, microsecond=0)

    raw_records: list[dict] = []
    # Open-Meteo model rows across all 22 HCMC districts (all reporting model US AQI = 62)
    for zone in MONITORED_ZONES:
        for offset_h in range(-1, 24):
            ts = now_hour + timedelta(hours=offset_h)
            raw_records.append(
                {
                    "record_id": compute_record_id("open_meteo", zone.zone_id, ts),
                    "source": "open_meteo",
                    "zone_id": zone.zone_id,
                    "city": zone.city,
                    "district": zone.district,
                    "country_code": "VN",
                    "latitude": zone.latitude,
                    "longitude": zone.longitude,
                    "observed_at_utc": ts,
                    "observed_date": ts.date(),
                    "pm25": 16.0,
                    "pm10": 24.0,
                    "us_aqi": 62,
                    "eu_aqi": 40,
                    "temperature_c": 30.0,
                    "relative_humidity_pct": 65.0,
                    "wind_speed_kmh": 8.0,
                    "precipitation_mm": 0.0,
                    "is_forecast": offset_h > 0,
                    "ingested_at_utc": now_hour,
                    "batch_id": "fusion-test",
                }
            )

    # Inject 1 live WAQI ground station at US Consulate (District 1, 10.783, 106.700, US AQI = 142)
    waqi_rows = parse_waqi_stations(
        [
            {
                "uid": 8641,
                "lat": 10.783,
                "lon": 106.700,
                "aqi": "142",
                "station": {
                    "name": "US Consulate HCMC",
                    "time": now_hour.isoformat(),
                },
            }
        ],
        batch_id="fusion-test",
        now_utc=now_hour,
    )
    raw_records.extend(waqi_rows)

    valid, _ = validate_and_split_batch(raw_records, batch_id="fusion-test")
    lakehouse.append_silver_idempotent(valid)

    duckdb_path = tmp_path / "warehouse" / "fusion_dbt.duckdb"
    materialize_iceberg_to_duckdb(settings, duckdb_path)
    materialize_oltp_to_duckdb(settings, duckdb_path, seed_demo_if_empty=True)
    _run_dbt_command(["build"], duckdb_path)

    payload_path = export_serving_artifacts(duckdb_path, output_dir=tmp_path / "serving")
    payload = json.loads(payload_path.read_text(encoding="utf-8"))
    by_id = {z["zone_id"]: z for z in payload["latest"]}

    # District 1 (~0.8 km from US Consulate) MUST fuse to GROUND_SENSOR (US AQI 142)
    d1 = by_id["hcmc-district-1"]
    assert d1["data_source_type"] == "GROUND_SENSOR"
    assert d1["us_aqi"] == 142
    assert d1["source_station_name"] == "US Consulate HCMC"
    assert d1["source_distance_km"] < 2.0
    assert d1["model_us_aqi"] == 62  # Original model reading preserved for bias auditing

    # Can Gio (~48 km away, outside 15 km radius) MUST stay SATELLITE_MODEL (US AQI 62)
    cg = by_id["hcmc-can-gio"]
    assert cg["data_source_type"] == "SATELLITE_MODEL"
    assert cg["us_aqi"] == 62
    assert cg["source_distance_km"] is None
