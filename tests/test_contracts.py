"""Unit & Integration Tests for Data Contracts, Spatial Quarantine, and Idempotent Iceberg."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from ingestion.collectors.open_meteo import _normalize_batch_response
from ingestion.config import MONITORED_ZONES, Settings
from ingestion.contracts import compute_record_id, validate_and_split_batch
from lakehouse.iceberg_store import IcebergLakehouse


def test_hcmc_registry_covers_all_22_districts_and_batch_parser() -> None:
    assert len(MONITORED_ZONES) == 22
    assert len({z.zone_id for z in MONITORED_ZONES}) == 22
    assert all(z.city == "Ho Chi Minh City" and z.country_code == "VN" for z in MONITORED_ZONES)
    assert len(_normalize_batch_response([{"hourly": {}}, {"hourly": {}}], 2)) == 2
    assert len(_normalize_batch_response({"hourly": {}}, 1)) == 1


def _sample_record(
    zone_id: str = "vn-hanoi-cau-giay",
    city: str = "Hanoi",
    district: str = "Cau Giay",
    pm25: float | None = 45.0,
    pm10: float | None = 68.0,
    us_aqi: int | None = 124,
    observed_at: datetime | None = None,
) -> dict:
    ts = observed_at or datetime(2026, 12, 20, 8, 0, tzinfo=UTC)
    return {
        "record_id": compute_record_id("open_meteo", zone_id, ts),
        "source": "open_meteo",
        "zone_id": zone_id,
        "city": city,
        "district": district,
        "country_code": "VN",
        "latitude": 21.0333,
        "longitude": 105.7944,
        "observed_at_utc": ts,
        "observed_date": ts.date(),
        "pm25": pm25,
        "pm10": pm10,
        "us_aqi": us_aqi,
        "eu_aqi": 72,
        "no2": 22.1,
        "ozone": 48.0,
        "temperature_c": 19.5,
        "relative_humidity_pct": 68.0,
        "wind_speed_kmh": 11.2,
        "precipitation_mm": 0.0,
        "is_forecast": False,
        "ingested_at_utc": ts,
        "batch_id": "test-batch-1",
    }


def test_valid_record_passes_contract() -> None:
    clean, quarantined = validate_and_split_batch([_sample_record()], batch_id="test-batch-1")
    assert len(clean) == 1
    assert len(quarantined) == 0
    assert clean[0].country_code == "VN"


def test_contract_quarantines_negative_and_physics_violations() -> None:
    records = [
        _sample_record(zone_id="vn-hanoi-cau-giay", pm25=-10.0),  # negative PM2.5
        _sample_record(zone_id="vn-hanoi-hoan-kiem", pm25=250.0, pm10=35.0),  # PM2.5 > PM10
        _sample_record(zone_id="vn-hanoi-tay-ho", pm25=None, pm10=None, us_aqi=None),  # dropout
    ]
    clean, quarantined = validate_and_split_batch(records, batch_id="test-batch-2")
    assert len(clean) == 0
    assert len(quarantined) == 3
    reasons = {q.failure_reason for q in quarantined}
    assert any("pm25" in r for r in reasons)
    assert "pm25_exceeds_pm10_invariant" in reasons
    assert "sensor_dropout_all_null" in reasons


def test_spatial_cross_check_quarantines_single_district_spike() -> None:
    ts = datetime(2026, 12, 20, 9, 0, tzinfo=UTC)
    records = [
        _sample_record(zone_id="vn-hanoi-cau-giay", pm25=40.0, pm10=65.0, observed_at=ts),
        _sample_record(zone_id="vn-hanoi-hoan-kiem", pm25=45.0, pm10=70.0, observed_at=ts),
        # Faulty sensor reports 480 µg/m3 while sibling districts are ~42 µg/m3
        _sample_record(zone_id="vn-hanoi-tay-ho", pm25=480.0, pm10=520.0, observed_at=ts),
    ]
    clean, quarantined = validate_and_split_batch(records, batch_id="test-batch-3")
    assert len(clean) == 2
    assert len(quarantined) == 1
    assert quarantined[0].zone_id == "vn-hanoi-tay-ho"
    assert quarantined[0].failure_reason == "spatial_spike_anomaly"


def test_iceberg_silver_write_is_idempotent(tmp_path: Path) -> None:
    settings = Settings(
        storage_mode="local",
        local_warehouse_dir=str(tmp_path / "warehouse"),
    )
    lakehouse = IcebergLakehouse(settings)

    records = [
        _sample_record(zone_id="vn-hanoi-cau-giay"),
        _sample_record(zone_id="vn-hanoi-hoan-kiem"),
    ]
    valid, _ = validate_and_split_batch(records, batch_id="batch-idemp-1")

    inserted_1, skipped_1, snap_1 = lakehouse.append_silver_idempotent(valid)
    assert inserted_1 == 2
    assert skipped_1 == 0
    assert snap_1 is not None

    # Re-running the exact same batch must insert 0 rows and skip 2 duplicates
    inserted_2, skipped_2, snap_2 = lakehouse.append_silver_idempotent(valid)
    assert inserted_2 == 0
    assert skipped_2 == 2
    assert snap_2 == snap_1

    latest = lakehouse.query_latest_city_snapshot()
    assert len(latest) == 2
