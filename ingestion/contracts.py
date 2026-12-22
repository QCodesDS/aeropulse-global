"""Pydantic Data Contracts, Physical Invariants, and Spatial Anomaly Quarantine."""

from __future__ import annotations

import hashlib
import json
import statistics
from collections import defaultdict
from datetime import UTC, date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator


def compute_record_id(source: str, zone_id: str, observed_at_utc: datetime) -> str:
    """Deterministic natural-key hash for idempotent ingestion and deduplication."""
    normalized_ts = observed_at_utc.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw_key = f"{source}|{zone_id}|{normalized_ts}"
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:32]


class BronzePayloadRecord(BaseModel):
    """Immutable Bronze-layer raw API snapshot for replayability and audit lineage."""

    bronze_id: str
    source: str
    zone_id: str
    city: str
    observed_date: date
    payload_json: str
    ingested_at_utc: datetime
    batch_id: str


class TelemetryRecord(BaseModel):
    """Strict Silver-layer Data Contract for urban air quality & micro-climate telemetry."""

    record_id: str
    source: Literal["open_meteo", "openaq", "waqi"]
    zone_id: str = Field(min_length=3, max_length=64)
    city: str = Field(min_length=2, max_length=64)
    district: str = Field(min_length=1, max_length=64)
    country_code: str = Field(min_length=2, max_length=2)
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    observed_at_utc: datetime
    observed_date: date

    # Air quality measurements with physical upper/lower bounds to block faulty sensors
    pm25: float | None = Field(default=None, ge=0.0, le=1000.0)
    pm10: float | None = Field(default=None, ge=0.0, le=2000.0)
    us_aqi: int | None = Field(default=None, ge=0, le=500)
    eu_aqi: int | None = Field(default=None, ge=0, le=500)
    no2: float | None = Field(default=None, ge=0.0, le=1000.0)
    ozone: float | None = Field(default=None, ge=0.0, le=1000.0)

    # Meteorological context
    temperature_c: float | None = Field(default=None, ge=-60.0, le=60.0)
    relative_humidity_pct: float | None = Field(default=None, ge=0.0, le=100.0)
    wind_speed_kmh: float | None = Field(default=None, ge=0.0, le=250.0)
    precipitation_mm: float | None = Field(default=None, ge=0.0, le=500.0)

    is_forecast: bool = False
    ingested_at_utc: datetime
    batch_id: str

    @field_validator("observed_at_utc", "ingested_at_utc", mode="before")
    @classmethod
    def ensure_utc_timezone(cls, value: Any) -> datetime:
        if isinstance(value, str):
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        elif isinstance(value, datetime):
            parsed = value
        else:
            raise ValueError(f"Expected ISO timestamp or datetime, got {type(value).__name__}")
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=UTC)
        return parsed.astimezone(UTC)

    @field_validator("country_code")
    @classmethod
    def uppercase_country_code(cls, value: str) -> str:
        return value.upper()

    @model_validator(mode="after")
    def validate_physical_invariants(self) -> TelemetryRecord:
        # Invariant 1: Sensor dropout guard (at least one core AQ metric must be present)
        if self.pm25 is None and self.pm10 is None and self.us_aqi is None:
            raise ValueError("sensor_dropout: pm25, pm10, and us_aqi are all null")

        # Invariant 2: Particle physics guard (PM2.5 subset of PM10; allow small optical margin)
        if self.pm25 is not None and self.pm10 is not None:
            allowed_max = (self.pm10 * 1.15) + 5.0
            if self.pm25 > allowed_max:
                raise ValueError(
                    f"pm25_exceeds_pm10_invariant: pm25={self.pm25} > "
                    f"allowed_max={allowed_max:.2f} (pm10={self.pm10})"
                )

        # Invariant 3: Partition key must match observed_at_utc UTC date
        expected_date = self.observed_at_utc.astimezone(UTC).date()
        if self.observed_date != expected_date:
            raise ValueError(
                f"partition_date_mismatch: observed_date={self.observed_date} != {expected_date}"
            )
        return self


class QuarantineRecord(BaseModel):
    """Dead-letter record capturing schema violations, range breaches, or spatial spikes."""

    quarantine_id: str
    source: str
    zone_id: str
    city: str
    observed_date: date
    failure_reason: str
    error_details: str
    raw_payload_json: str
    quarantined_at_utc: datetime
    batch_id: str


def _classify_validation_error(exc: ValidationError) -> str:
    msg = str(exc)
    if "sensor_dropout" in msg:
        return "sensor_dropout_all_null"
    if "pm25_exceeds_pm10_invariant" in msg:
        return "pm25_exceeds_pm10_invariant"
    if "partition_date_mismatch" in msg:
        return "partition_date_mismatch"
    first_err = exc.errors()[0] if exc.errors() else {}
    field = ".".join(str(x) for x in first_err.get("loc", ("unknown",)))
    err_type = first_err.get("type", "validation_error")
    return f"contract_violation:{field}:{err_type}"


def _build_quarantine_record(
    raw: dict[str, Any],
    failure_reason: str,
    error_details: str,
    batch_id: str,
    now_utc: datetime,
) -> QuarantineRecord:
    raw_json = json.dumps(raw, default=str, sort_keys=True)
    qid = hashlib.sha256(f"{batch_id}|{failure_reason}|{raw_json}".encode()).hexdigest()[:32]

    raw_date = raw.get("observed_date")
    if isinstance(raw_date, date) and not isinstance(raw_date, datetime):
        obs_date = raw_date
    elif isinstance(raw_date, str):
        try:
            obs_date = date.fromisoformat(raw_date[:10])
        except ValueError:
            obs_date = now_utc.date()
    else:
        obs_date = now_utc.date()

    return QuarantineRecord(
        quarantine_id=qid,
        source=str(raw.get("source", "unknown")),
        zone_id=str(raw.get("zone_id", "unknown")),
        city=str(raw.get("city", "unknown")),
        observed_date=obs_date,
        failure_reason=failure_reason,
        error_details=error_details[:1000],
        raw_payload_json=raw_json,
        quarantined_at_utc=now_utc,
        batch_id=batch_id,
    )


def validate_and_split_batch(
    raw_records: list[dict[str, Any]],
    batch_id: str,
    spatial_spike_ratio: float = 3.0,
    spatial_spike_abs_delta: float = 100.0,
) -> tuple[list[TelemetryRecord], list[QuarantineRecord]]:
    """Validate raw telemetry against Data Contracts + same-city spatial anomaly cross-check.

    Returns:
        (valid_silver_records, quarantined_records)
    """
    now_utc = datetime.now(UTC)
    contract_passed: list[tuple[TelemetryRecord, dict[str, Any]]] = []
    quarantined: list[QuarantineRecord] = []

    # Stage 1: Hard schema, range, and physical invariant checks
    for raw in raw_records:
        try:
            record = TelemetryRecord.model_validate(raw)
            contract_passed.append((record, raw))
        except ValidationError as exc:
            quarantined.append(
                _build_quarantine_record(
                    raw=raw,
                    failure_reason=_classify_validation_error(exc),
                    error_details=str(exc),
                    batch_id=batch_id,
                    now_utc=now_utc,
                )
            )

    # Stage 2: Same-city spatial cross-check (detect single-station spikes vs real city pollution)
    # Only evaluate groups with >= 3 distinct zones in the same city at the same UTC timestamp.
    grouped: dict[tuple[str, str, datetime], list[tuple[TelemetryRecord, dict[str, Any]]]] = (
        defaultdict(list)
    )
    for item in contract_passed:
        rec = item[0]
        grouped[(rec.source, rec.city, rec.observed_at_utc)].append(item)

    clean_records: list[TelemetryRecord] = []
    for (_source, _city, _ts), items in grouped.items():
        pm25_values = [rec.pm25 for rec, _ in items if rec.pm25 is not None]
        if len(items) >= 3 and len(pm25_values) >= 3:
            city_median = statistics.median(pm25_values)
            baseline = max(city_median, 1.0)
            for rec, raw in items:
                if (
                    rec.pm25 is not None
                    and rec.pm25 > baseline * spatial_spike_ratio
                    and (rec.pm25 - city_median) > spatial_spike_abs_delta
                ):
                    quarantined.append(
                        _build_quarantine_record(
                            raw=raw,
                            failure_reason="spatial_spike_anomaly",
                            error_details=(
                                f"zone={rec.zone_id} pm25={rec.pm25} exceeds "
                                f"{spatial_spike_ratio}x median={city_median:.2f} "
                                f"(delta={rec.pm25 - city_median:.2f})"
                            ),
                            batch_id=batch_id,
                            now_utc=now_utc,
                        )
                    )
                else:
                    clean_records.append(rec)
        else:
            clean_records.extend(rec for rec, _ in items)

    return clean_records, quarantined
