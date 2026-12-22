"""WAQI / AQICN Physical Ground-Station Collector for Ho Chi Minh City.

Fetches ALL live ground-based air quality stations inside the HCMC bounding box in a single
HTTP call (`/v2/map/bounds`). Requires a free token from https://aqicn.org/data-platform/token/
(env: `WAQI_API_TOKEN`). Gracefully skips when unset so Open-Meteo keeps running with 0 downtime.
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from typing import Any

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ingestion.contracts import BronzePayloadRecord, compute_record_id

logger = structlog.get_logger(__name__)

WAQI_BOUNDS_URL = "https://api.waqi.info/v2/map/bounds"
# Bounding box covering all 22 HCMC districts (Can Gio south -> Cu Chi north)
HCMC_LATLNG_BOUNDS = "10.35,106.35,11.15,107.05"

# Official US EPA PM2.5 (ug/m3) <-> US AQI piecewise linear breakpoints
_EPA_PM25_BREAKPOINTS: tuple[tuple[int, int, float, float], ...] = (
    (0, 50, 0.0, 9.0),
    (51, 100, 9.1, 35.4),
    (101, 150, 35.5, 55.4),
    (151, 200, 55.5, 125.4),
    (201, 300, 125.5, 225.4),
    (301, 500, 225.5, 325.4),
)


def us_aqi_to_pm25(aqi: int | None) -> float | None:
    """Invert US EPA AQI breakpoints into equivalent PM2.5 concentration (ug/m3)."""
    if aqi is None or aqi < 0:
        return None
    clamped = min(aqi, 500)
    for i_lo, i_hi, c_lo, c_hi in _EPA_PM25_BREAKPOINTS:
        if i_lo <= clamped <= i_hi:
            pm = ((clamped - i_lo) / max(i_hi - i_lo, 1)) * (c_hi - c_lo) + c_lo
            return round(pm, 1)
    return 325.4


def parse_waqi_stations(
    stations_payload: list[dict[str, Any]],
    batch_id: str,
    now_utc: datetime | None = None,
) -> list[dict[str, Any]]:
    """Transform raw WAQI `/v2/map/bounds` station items into TelemetryRecord dicts.

    Offline sensors (e.g. `aqi: "-"`) are emitted with null metrics so Pydantic Data Contracts
    automatically route them to the Iceberg Quarantine table for station SLA observability.
    """
    ts_now = (now_utc or datetime.now(UTC)).astimezone(UTC)
    records: list[dict[str, Any]] = []

    for item in stations_payload:
        uid = item.get("uid")
        lat = item.get("lat")
        lon = item.get("lon")
        if uid is None or lat is None or lon is None:
            continue

        station_info = item.get("station") or {}
        station_name = str(station_info.get("name") or f"WAQI Station {uid}")[:64]
        raw_time = station_info.get("time")

        obs_dt = ts_now
        if raw_time:
            try:
                obs_dt = datetime.fromisoformat(str(raw_time).replace("Z", "+00:00")).astimezone(
                    UTC
                )
            except ValueError:
                obs_dt = ts_now

        raw_aqi = str(item.get("aqi", "")).strip()
        us_aqi: int | None = None
        try:
            parsed = int(raw_aqi)
            if 0 <= parsed <= 500:
                us_aqi = parsed
        except ValueError:
            # Offline station ("-" or empty) -> leave None so Data Contract quarantines it
            us_aqi = None

        zone_id = f"waqi-{uid}"
        records.append(
            {
                "record_id": compute_record_id("waqi", zone_id, obs_dt),
                "source": "waqi",
                "zone_id": zone_id,
                "city": "Ho Chi Minh City",
                "district": station_name,
                "country_code": "VN",
                "latitude": float(lat),
                "longitude": float(lon),
                "observed_at_utc": obs_dt,
                "observed_date": obs_dt.date(),
                "pm25": us_aqi_to_pm25(us_aqi),
                "pm10": None,
                "us_aqi": us_aqi,
                "eu_aqi": None,
                "no2": None,
                "ozone": None,
                "temperature_c": None,
                "relative_humidity_pct": None,
                "wind_speed_kmh": None,
                "precipitation_mm": None,
                "is_forecast": False,
                "ingested_at_utc": ts_now,
                "batch_id": batch_id,
            }
        )

    return records


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
    reraise=True,
)
def _fetch_waqi_bounds(token: str, bounds: str) -> dict[str, Any]:
    with httpx.Client(
        headers={"User-Agent": "AeroPulseHCMC/0.2 (data-engineering-lakehouse)"},
        timeout=20.0,
    ) as client:
        resp = client.get(
            WAQI_BOUNDS_URL,
            params={"latlng": bounds, "networks": "all", "token": token},
        )
        resp.raise_for_status()
        return resp.json()


def collect_waqi(
    batch_id: str,
    api_token: str,
    bounds: str = HCMC_LATLNG_BOUNDS,
) -> tuple[list[BronzePayloadRecord], list[dict[str, Any]]]:
    """Fetch live physical air-quality stations across Ho Chi Minh City in 1 HTTP call."""
    token = api_token.strip()
    if not token:
        logger.info("waqi_skipped", reason="WAQI_API_TOKEN not configured (optional)")
        return [], []

    now_utc = datetime.now(UTC)
    try:
        payload = _fetch_waqi_bounds(token=token, bounds=bounds)
    except Exception as exc:
        logger.error("waqi_bounds_fetch_failed", error=str(exc))
        return [], []

    if payload.get("status") != "ok" or not isinstance(payload.get("data"), list):
        logger.warning("waqi_unexpected_status", status=payload.get("status"))
        return [], []

    stations = payload["data"]
    payload_json = json.dumps(payload, separators=(",", ":"))
    bronze_id = hashlib.sha256(f"waqi|hcmc-bounds|{batch_id}".encode()).hexdigest()[:32]
    bronze = [
        BronzePayloadRecord(
            bronze_id=bronze_id,
            source="waqi",
            zone_id="waqi-hcmc-bounds",
            city="Ho Chi Minh City",
            observed_date=now_utc.date(),
            payload_json=payload_json,
            ingested_at_utc=now_utc,
            batch_id=batch_id,
        )
    ]

    raw_records = parse_waqi_stations(stations, batch_id=batch_id, now_utc=now_utc)
    logger.info(
        "waqi_ground_stations_collected",
        stations_found=len(stations),
        records_emitted=len(raw_records),
    )
    return bronze, raw_records
