"""Optional OpenAQ v3 Physical Ground-Sensor Collector.

Requires a free API key from https://explore.openaq.org/register (env: OPENAQ_API_KEY).
When OPENAQ_API_KEY is unset, the collector cleanly skips without failing the pipeline.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

import httpx
import structlog

from ingestion.config import MONITORED_ZONES, MonitoredZone
from ingestion.contracts import BronzePayloadRecord, compute_record_id

logger = structlog.get_logger(__name__)

OPENAQ_BASE_URL = "https://api.openaq.org/v3"


def collect_openaq(
    batch_id: str,
    api_key: str,
    zones: tuple[MonitoredZone, ...] = MONITORED_ZONES,
    radius_m: int = 15000,
) -> tuple[list[BronzePayloadRecord], list[dict[str, Any]]]:
    """Fetch latest physical ground-sensor PM2.5 readings near monitored zones."""
    if not api_key.strip():
        logger.info("openaq_skipped", reason="OPENAQ_API_KEY not configured (optional)")
        return [], []

    now_utc = datetime.now(UTC)
    bronze_records: list[BronzePayloadRecord] = []
    raw_records: list[dict[str, Any]] = []

    headers = {
        "X-API-Key": api_key.strip(),
        "User-Agent": "AeroPulseGlobal/0.1",
    }

    with httpx.Client(headers=headers, timeout=20.0) as client:
        for zone in zones:
            try:
                loc_resp = client.get(
                    f"{OPENAQ_BASE_URL}/locations",
                    params={
                        "coordinates": f"{zone.latitude},{zone.longitude}",
                        "radius": radius_m,
                        "limit": 3,
                    },
                )
                loc_resp.raise_for_status()
                locations = loc_resp.json().get("results", [])
            except Exception as exc:
                logger.warning("openaq_locations_failed", zone_id=zone.zone_id, error=str(exc))
                continue

            if not locations:
                continue

            payload_json = json.dumps(locations, separators=(",", ":"))
            bronze_id = hashlib.sha256(
                f"openaq|{zone.zone_id}|{batch_id}".encode()
            ).hexdigest()[:32]
            bronze_records.append(
                BronzePayloadRecord(
                    bronze_id=bronze_id,
                    source="openaq",
                    zone_id=zone.zone_id,
                    city=zone.city,
                    observed_date=now_utc.date(),
                    payload_json=payload_json,
                    ingested_at_utc=now_utc,
                    batch_id=batch_id,
                )
            )

            for loc in locations:
                loc_id = loc.get("id")
                if not loc_id:
                    continue
                sensor_params = {
                    s["id"]: s.get("parameter", {}).get("name")
                    for s in loc.get("sensors", [])
                    if "id" in s
                }
                try:
                    latest_resp = client.get(f"{OPENAQ_BASE_URL}/locations/{loc_id}/latest")
                    latest_resp.raise_for_status()
                    readings = latest_resp.json().get("results", [])
                except Exception as exc:
                    logger.warning("openaq_latest_failed", location_id=loc_id, error=str(exc))
                    continue

                values: dict[str, Any] = {}
                latest_ts: datetime | None = None
                for reading in readings:
                    param_name = sensor_params.get(reading.get("sensorsId"))
                    ts_str = reading.get("datetime", {}).get("utc")
                    if param_name in {"pm25", "pm10", "no2", "o3"} and ts_str:
                        values[param_name] = reading.get("value")
                        ts_raw = ts_str.replace("Z", "+00:00")
                        ts_parsed = datetime.fromisoformat(ts_raw).astimezone(UTC)
                        if latest_ts is None or ts_parsed > latest_ts:
                            latest_ts = ts_parsed

                if latest_ts is None:
                    continue

                station_zone_id = f"{zone.zone_id}-oaq-{loc_id}"
                raw_records.append(
                    {
                        "record_id": compute_record_id("openaq", station_zone_id, latest_ts),
                        "source": "openaq",
                        "zone_id": station_zone_id,
                        "city": zone.city,
                        "district": loc.get("name") or zone.district,
                        "country_code": zone.country_code,
                        "latitude": loc.get("coordinates", {}).get("latitude", zone.latitude),
                        "longitude": loc.get("coordinates", {}).get("longitude", zone.longitude),
                        "observed_at_utc": latest_ts,
                        "observed_date": latest_ts.date(),
                        "pm25": values.get("pm25"),
                        "pm10": values.get("pm10"),
                        "no2": values.get("no2"),
                        "ozone": values.get("o3"),
                        "is_forecast": False,
                        "ingested_at_utc": now_utc,
                        "batch_id": batch_id,
                    }
                )

    return bronze_records, raw_records
