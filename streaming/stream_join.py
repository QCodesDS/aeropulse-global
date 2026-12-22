"""Stateful Debezium CDC Stream-Table Join Engine.

Maintains a compacted in-memory KTable of active subscriptions from Debezium CDC events
(`aeropulse.app.alert_subscriptions` & `aeropulse.app.users`) and joins incoming live
telemetry events in O(1) time per zone with:
  - Full handling of Debezium ops: `c` (create), `r` (snapshot), `u` (update), `d` (delete)
  - Kafka compaction tombstone (`value=None`) eviction
  - Event-time watermark guard to drop stale/out-of-order telemetry
  - Deterministic idempotency keys preventing duplicate downstream alert emission
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

import structlog
from rich.console import Console
from rich.table import Table

from streaming.cdc_envelope import (
    DebeziumEnvelope,
    SubscriptionRowState,
    TelemetryStreamEvent,
    TriggeredAlertEvent,
)

logger = structlog.get_logger(__name__)
console = Console()


@dataclass
class StreamMetrics:
    cdc_events_processed: int = 0
    cdc_creates_or_reads: int = 0
    cdc_updates: int = 0
    cdc_deletes_or_tombstones: int = 0
    telemetry_events_processed: int = 0
    late_events_dropped: int = 0
    alerts_emitted: int = 0
    duplicate_alerts_suppressed: int = 0


class SubscriptionKTable:
    """In-memory compacted KTable built from Debezium CDC topics."""

    def __init__(self) -> None:
        self._by_sub_id: dict[int, SubscriptionRowState] = {}
        self._by_zone: dict[str, set[int]] = defaultdict(set)
        self._user_lang: dict[int, str] = {}

    @property
    def active_count(self) -> int:
        return len(self._by_sub_id)

    def get_active_for_zone(self, zone_id: str) -> list[SubscriptionRowState]:
        return [
            self._by_sub_id[sid]
            for sid in sorted(self._by_zone.get(zone_id, set()))
            if sid in self._by_sub_id
        ]

    def _evict_subscription(self, sub_id: int) -> None:
        existing = self._by_sub_id.pop(sub_id, None)
        if existing is not None:
            self._by_zone[existing.zone_id].discard(sub_id)

    def apply_user_cdc(
        self,
        key: dict[str, Any] | None,
        value: dict[str, Any] | None,
    ) -> None:
        """Apply Debezium CDC event from `aeropulse.app.users` to keep language state synced."""
        if value is None:
            if key and "user_id" in key:
                self._user_lang.pop(int(key["user_id"]), None)
            return

        env = DebeziumEnvelope.model_validate(value)
        if env.op == "d":
            if env.before and "user_id" in env.before:
                self._user_lang.pop(int(env.before["user_id"]), None)
            return

        if env.after and "user_id" in env.after:
            uid = int(env.after["user_id"])
            lang = str(env.after.get("language_code", "vi"))
            self._user_lang[uid] = lang
            # Propagate updated language into existing subscriptions for this user
            for sub in self._by_sub_id.values():
                if sub.user_id == uid:
                    sub.language_code = lang

    def apply_subscription_cdc(
        self,
        key: dict[str, Any] | None,
        value: dict[str, Any] | None,
        metrics: StreamMetrics | None = None,
    ) -> str:
        """Apply Debezium CDC event or Kafka tombstone from `aeropulse.app.alert_subscriptions`."""
        if metrics:
            metrics.cdc_events_processed += 1

        # 1. Kafka compaction tombstone (value is None)
        if value is None:
            if key and "subscription_id" in key:
                self._evict_subscription(int(key["subscription_id"]))
            if metrics:
                metrics.cdc_deletes_or_tombstones += 1
            return "tombstone_evicted"

        env = DebeziumEnvelope.model_validate(value)

        # 2. Hard DELETE event
        if env.op == "d":
            sub_id = (
                int(env.before["subscription_id"])
                if env.before and "subscription_id" in env.before
                else int(key["subscription_id"])
                if key and "subscription_id" in key
                else None
            )
            if sub_id is not None:
                self._evict_subscription(sub_id)
            if metrics:
                metrics.cdc_deletes_or_tombstones += 1
            return "deleted"

        # 3. CREATE / SNAPSHOT READ / UPDATE
        if not env.after:
            return "ignored_empty_after"

        row = env.after
        sub_id = int(row["subscription_id"])
        is_active = bool(row.get("is_active", True))

        if env.op in {"c", "r"} and metrics:
            metrics.cdc_creates_or_reads += 1
        elif env.op == "u" and metrics:
            metrics.cdc_updates += 1

        # Soft-deactivation (/stop command) removes from active join index immediately
        if not is_active:
            self._evict_subscription(sub_id)
            return "deactivated"

        # If zone_id changed on UPDATE, clean old zone index before inserting new one
        self._evict_subscription(sub_id)
        uid = int(row["user_id"])
        state = SubscriptionRowState(
            subscription_id=sub_id,
            user_id=uid,
            zone_id=str(row["zone_id"]),
            city=str(row["city"]),
            pm25_threshold=float(row["pm25_threshold"]),
            daily_digest_hour=int(row.get("daily_digest_hour", 6)),
            is_active=True,
            language_code=self._user_lang.get(uid, "vi"),
        )
        self._by_sub_id[sub_id] = state
        self._by_zone[state.zone_id].add(sub_id)
        return f"upserted:{env.op}"


class StreamTableJoinProcessor:
    """Joins live telemetry events against Debezium-maintained SubscriptionKTable."""

    def __init__(self, max_lateness_minutes: int = 90) -> None:
        self.ktable = SubscriptionKTable()
        self.metrics = StreamMetrics()
        self.max_lateness = timedelta(minutes=max_lateness_minutes)
        self._watermark_utc: datetime | None = None
        self._emitted_keys: set[str] = set()

    def process_user_cdc(self, key: dict[str, Any] | None, value: dict[str, Any] | None) -> None:
        self.ktable.apply_user_cdc(key, value)

    def process_subscription_cdc(
        self,
        key: dict[str, Any] | None,
        value: dict[str, Any] | None,
    ) -> str:
        return self.ktable.apply_subscription_cdc(key, value, metrics=self.metrics)

    def process_telemetry(self, raw_event: dict[str, Any]) -> list[TriggeredAlertEvent]:
        """Join one live telemetry event against active CDC subscriptions for its zone."""
        event = TelemetryStreamEvent.model_validate(raw_event)
        self.metrics.telemetry_events_processed += 1

        obs_iso = event.observed_at_utc.replace("Z", "+00:00")
        obs_dt = datetime.fromisoformat(obs_iso).astimezone(UTC)

        # Event-time watermark guard: drop out-of-order telemetry older than allowed lateness
        if self._watermark_utc is None or obs_dt > self._watermark_utc:
            self._watermark_utc = obs_dt
        elif obs_dt < (self._watermark_utc - self.max_lateness):
            self.metrics.late_events_dropped += 1
            logger.warning(
                "late_telemetry_dropped",
                zone_id=event.zone_id,
                observed_at_utc=event.observed_at_utc,
                watermark_utc=self._watermark_utc.isoformat(),
            )
            return []

        obs_bucket = obs_dt.strftime("%Y-%m-%dT%H")
        triggered: list[TriggeredAlertEvent] = []

        for sub in self.ktable.get_active_for_zone(event.zone_id):
            if event.pm25 < sub.pm25_threshold:
                continue

            idem_key = f"spike|{sub.user_id}|{sub.zone_id}|{obs_bucket}"
            if idem_key in self._emitted_keys:
                self.metrics.duplicate_alerts_suppressed += 1
                continue

            self._emitted_keys.add(idem_key)
            self.metrics.alerts_emitted += 1
            triggered.append(
                TriggeredAlertEvent(
                    idempotency_key=idem_key,
                    subscription_id=sub.subscription_id,
                    user_id=sub.user_id,
                    zone_id=event.zone_id,
                    city=event.city,
                    district=event.district,
                    pm25_value=event.pm25,
                    user_threshold=sub.pm25_threshold,
                    us_aqi=event.us_aqi,
                    observed_at_utc=event.observed_at_utc,
                    language_code=sub.language_code,
                )
            )

        return triggered


def run_simulation_demo() -> StreamMetrics:
    """Run an interactive end-to-end Debezium CDC + Stream-Table Join demonstration (HCMC)."""
    proc = StreamTableJoinProcessor(max_lateness_minutes=90)

    # 1. CDC CREATE user & subscription (HCMC District 1, threshold 55 µg/m3)
    proc.process_user_cdc(
        {"user_id": 1001},
        {"op": "c", "after": {"user_id": 1001, "language_code": "vi"}},
    )
    proc.process_subscription_cdc(
        {"subscription_id": 1},
        {
            "op": "c",
            "after": {
                "subscription_id": 1,
                "user_id": 1001,
                "zone_id": "hcmc-district-1",
                "city": "Ho Chi Minh City",
                "pm25_threshold": 55.0,
                "is_active": True,
            },
        },
    )

    # 2. Telemetry arrives at PM2.5 = 42.0 (below 55 -> no alert)
    proc.process_telemetry(
        {
            "record_id": "r1",
            "zone_id": "hcmc-district-1",
            "city": "Ho Chi Minh City",
            "district": "District 1",
            "observed_at_utc": "2026-12-22T06:00:00Z",
            "pm25": 42.0,
            "us_aqi": 117,
        }
    )

    # 3. CDC UPDATE: user lowers threshold to 35.0 via /threshold 35
    proc.process_subscription_cdc(
        {"subscription_id": 1},
        {
            "op": "u",
            "before": {"subscription_id": 1, "pm25_threshold": 55.0, "is_active": True},
            "after": {
                "subscription_id": 1,
                "user_id": 1001,
                "zone_id": "hcmc-district-1",
                "city": "Ho Chi Minh City",
                "pm25_threshold": 35.0,
                "is_active": True,
            },
        },
    )

    # 4. Telemetry arrives at PM2.5 = 44.5 (now > 35 -> ALERT EMITTED!)
    proc.process_telemetry(
        {
            "record_id": "r2",
            "zone_id": "hcmc-district-1",
            "city": "Ho Chi Minh City",
            "district": "District 1",
            "observed_at_utc": "2026-12-22T07:00:00Z",
            "pm25": 44.5,
            "us_aqi": 123,
        }
    )

    # 5. Duplicate frame in same hour -> suppressed by idempotency key
    proc.process_telemetry(
        {
            "record_id": "r2-dup",
            "zone_id": "hcmc-district-1",
            "city": "Ho Chi Minh City",
            "district": "District 1",
            "observed_at_utc": "2026-12-22T07:15:00Z",
            "pm25": 46.0,
            "us_aqi": 127,
        }
    )

    # 6. Late out-of-order frame (3 hours old) -> dropped by watermark guard
    proc.process_telemetry(
        {
            "record_id": "r-late",
            "zone_id": "hcmc-district-1",
            "city": "Ho Chi Minh City",
            "district": "District 1",
            "observed_at_utc": "2026-12-22T04:00:00Z",
            "pm25": 88.0,
            "us_aqi": 168,
        }
    )

    # 7. CDC DELETE + Kafka compaction tombstone -> evicted from KTable
    proc.process_subscription_cdc(
        {"subscription_id": 1},
        {"op": "d", "before": {"subscription_id": 1, "zone_id": "hcmc-district-1"}},
    )
    proc.process_subscription_cdc({"subscription_id": 1}, None)

    tbl = Table(title="Debezium CDC Stream-Table Join Simulation Summary")
    tbl.add_column("Metric", style="bold")
    tbl.add_column("Value", justify="right")
    tbl.add_row("CDC Events Processed", str(proc.metrics.cdc_events_processed))
    cdc_cu = f"{proc.metrics.cdc_creates_or_reads} / {proc.metrics.cdc_updates}"
    tbl.add_row("CDC Creates / Updates", cdc_cu)
    tbl.add_row("CDC Deletes / Tombstones", str(proc.metrics.cdc_deletes_or_tombstones))
    tbl.add_row("Active Subscriptions Remaining", str(proc.ktable.active_count))
    tbl.add_row("Telemetry Events Processed", str(proc.metrics.telemetry_events_processed))
    tbl.add_row("Late Out-of-Order Dropped", f"[yellow]{proc.metrics.late_events_dropped}[/yellow]")
    tbl.add_row("Alerts Emitted (Matched)", f"[green]{proc.metrics.alerts_emitted}[/green]")
    tbl.add_row("Duplicate Alerts Suppressed", str(proc.metrics.duplicate_alerts_suppressed))
    console.print(tbl)
    return proc.metrics


def main() -> None:
    parser = argparse.ArgumentParser(description="AeroPulse Debezium CDC Stream-Table Join Engine")
    parser.add_argument(
        "--simulate",
        action="store_true",
        default=True,
        help="Run end-to-end Debezium CDC + Telemetry Stream-Table Join simulation",
    )
    parser.parse_args()
    run_simulation_demo()


if __name__ == "__main__":
    main()
