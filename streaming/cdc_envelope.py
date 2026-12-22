"""Typed Pydantic parsers for Debezium PostgreSQL CDC envelopes & Kafka tombstones."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class DebeziumSourceMeta(BaseModel):
    db: str = "aeropulse"
    schema_name: str = Field(default="app", alias="schema")
    table: str = "alert_subscriptions"
    lsn: int | None = None
    ts_ms: int = 0


class DebeziumEnvelope(BaseModel):
    """Standard Debezium change event envelope (`op`: c=create, u=update, d=delete, r=snapshot)."""

    op: Literal["c", "u", "d", "r"]
    before: dict[str, Any] | None = None
    after: dict[str, Any] | None = None
    source: DebeziumSourceMeta = Field(default_factory=DebeziumSourceMeta)
    ts_ms: int = 0


class SubscriptionRowState(BaseModel):
    """Materialized KTable state for a row in `app.alert_subscriptions`."""

    subscription_id: int
    user_id: int
    zone_id: str
    city: str
    pm25_threshold: float
    daily_digest_hour: int = 6
    is_active: bool = True
    language_code: str = "vi"


class TelemetryStreamEvent(BaseModel):
    """Real-time telemetry event arriving on topic `aeropulse.telemetry.clean`."""

    record_id: str
    zone_id: str
    city: str
    district: str
    observed_at_utc: str
    pm25: float
    us_aqi: int | None = None


class TriggeredAlertEvent(BaseModel):
    """Output event emitted when live telemetry breaches a subscribed user's live CDC threshold."""

    idempotency_key: str
    subscription_id: int
    user_id: int
    zone_id: str
    city: str
    district: str
    pm25_value: float
    user_threshold: float
    us_aqi: int | None
    observed_at_utc: str
    language_code: str
