"""Materialize OLTP / Debezium CDC tables into DuckDB `raw_oltp` schema for dbt Product Analytics.

Supports 3 modes cleanly:
  1. Live PostgreSQL (`DATABASE_URL=postgresql://...` — Docker Postgres / Neon / AWS RDS)
  2. Live Local SQLite (`data/oltp/aeropulse_app.db`)
  3. Deterministic CDC Simulation Cohort (only when real OLTP has 0 users AND `seed_demo=True`,
     explicitly tagged `data_mode="cdc_simulation"` for transparent public portfolio demos)
"""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import duckdb
import pyarrow as pa
import structlog

from ingestion.config import MONITORED_ZONES, Settings

logger = structlog.get_logger(__name__)

USERS_SCHEMA = pa.schema(
    [
        pa.field("user_id", pa.int64()),
        pa.field("username", pa.string()),
        pa.field("language_code", pa.string()),
        pa.field("created_at", pa.timestamp("us", tz="UTC")),
        pa.field("updated_at", pa.timestamp("us", tz="UTC")),
    ]
)

SUBSCRIPTIONS_SCHEMA = pa.schema(
    [
        pa.field("subscription_id", pa.int64()),
        pa.field("user_id", pa.int64()),
        pa.field("zone_id", pa.string()),
        pa.field("city", pa.string()),
        pa.field("pm25_threshold", pa.float64()),
        pa.field("daily_digest_hour", pa.int64()),
        pa.field("is_active", pa.bool_()),
        pa.field("created_at", pa.timestamp("us", tz="UTC")),
        pa.field("updated_at", pa.timestamp("us", tz="UTC")),
    ]
)

DELIVERIES_SCHEMA = pa.schema(
    [
        pa.field("delivery_id", pa.int64()),
        pa.field("idempotency_key", pa.string()),
        pa.field("user_id", pa.int64()),
        pa.field("zone_id", pa.string()),
        pa.field("alert_type", pa.string()),
        pa.field("pm25_value", pa.float64()),
        pa.field("us_aqi", pa.int64()),
        pa.field("sent_at", pa.timestamp("us", tz="UTC")),
    ]
)

FEEDBACK_SCHEMA = pa.schema(
    [
        pa.field("feedback_id", pa.int64()),
        pa.field("delivery_id", pa.int64()),
        pa.field("user_id", pa.int64()),
        pa.field("rating", pa.string()),
        pa.field("created_at", pa.timestamp("us", tz="UTC")),
    ]
)

EVENTS_SCHEMA = pa.schema(
    [
        pa.field("event_id", pa.int64()),
        pa.field("user_id", pa.int64()),
        pa.field("event_type", pa.string()),
        pa.field("zone_id", pa.string()),
        pa.field("metadata_json", pa.string()),
        pa.field("created_at", pa.timestamp("us", tz="UTC")),
    ]
)


def _parse_ts(val: Any) -> datetime:
    if isinstance(val, datetime):
        return val.astimezone(UTC) if val.tzinfo else val.replace(tzinfo=UTC)
    return datetime.fromisoformat(str(val).replace("Z", "+00:00")).astimezone(UTC)


def _generate_cdc_simulation_dataset(now_utc: datetime) -> dict[str, list[dict[str, Any]]]:
    """Build deterministic 10-day cohort dataset simulating realistic user funnel & retention."""
    base_day = now_utc.replace(hour=8, minute=0, second=0, microsecond=0)
    users: list[dict[str, Any]] = []
    subs: list[dict[str, Any]] = []
    deliveries: list[dict[str, Any]] = []
    feedbacks: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []

    sub_id = 1
    deliv_id = 1
    fb_id = 1
    ev_id = 1

    # 8 signup cohorts over the past 10 days (48 total simulated users)
    cohort_offsets = [10, 9, 8, 7, 5, 3, 1, 0]
    uid = 50000
    for c_idx, days_ago in enumerate(cohort_offsets):
        signup_ts = base_day - timedelta(days=days_ago)
        cohort_size = 6
        for i in range(cohort_size):
            uid += 1
            zone = MONITORED_ZONES[(uid + c_idx) % len(MONITORED_ZONES)]
            lang = "vi" if zone.country_code == "VN" else "en"
            users.append(
                {
                    "user_id": uid,
                    "username": f"sim_user_{uid}",
                    "language_code": lang,
                    "created_at": signup_ts,
                    "updated_at": signup_ts,
                }
            )

            # Funnel Step 1: bot_started (100%)
            events.append(
                {
                    "event_id": ev_id,
                    "user_id": uid,
                    "event_type": "bot_started",
                    "zone_id": None,
                    "metadata_json": "{}",
                    "created_at": signup_ts,
                }
            )
            ev_id += 1

            # Funnel Step 2: language_selected (~88%)
            if (i + c_idx) % 8 != 7:
                events.append(
                    {
                        "event_id": ev_id,
                        "user_id": uid,
                        "event_type": "language_selected",
                        "zone_id": None,
                        "metadata_json": json.dumps({"language": lang}),
                        "created_at": signup_ts + timedelta(minutes=1),
                    }
                )
                ev_id += 1

            # Funnel Step 3: zone_subscribed (~83%)
            if i < 5:
                is_active = i < 4
                subs.append(
                    {
                        "subscription_id": sub_id,
                        "user_id": uid,
                        "zone_id": zone.zone_id,
                        "city": zone.city,
                        "pm25_threshold": 35.0 if i % 2 == 0 else 55.0,
                        "daily_digest_hour": 6,
                        "is_active": is_active,
                        "created_at": signup_ts + timedelta(minutes=2),
                        "updated_at": signup_ts + timedelta(days=min(days_ago, 2)),
                    }
                )
                sub_id += 1
                events.append(
                    {
                        "event_id": ev_id,
                        "user_id": uid,
                        "event_type": "zone_subscribed",
                        "zone_id": zone.zone_id,
                        "metadata_json": "{}",
                        "created_at": signup_ts + timedelta(minutes=2),
                    }
                )
                ev_id += 1

                # Funnel Step 4: alert_sent + multi-day retention events
                active_days = [0]
                if days_ago >= 1 and i < 4:
                    active_days.append(1)
                if days_ago >= 3 and i < 3:
                    active_days.append(3)
                if days_ago >= 7 and i < 2:
                    active_days.append(7)

                for d_off in active_days:
                    ev_ts = signup_ts + timedelta(days=d_off, hours=1)
                    alert_type = "morning_digest" if d_off % 2 == 0 else "spike_alert"
                    deliveries.append(
                        {
                            "delivery_id": deliv_id,
                            "idempotency_key": f"{alert_type}|{uid}|{zone.zone_id}|{ev_ts.date()}",
                            "user_id": uid,
                            "zone_id": zone.zone_id,
                            "alert_type": alert_type,
                            "pm25_value": 42.5 if alert_type == "spike_alert" else 19.2,
                            "us_aqi": 118 if alert_type == "spike_alert" else 66,
                            "sent_at": ev_ts,
                        }
                    )
                    events.append(
                        {
                            "event_id": ev_id,
                            "user_id": uid,
                            "event_type": "alert_sent",
                            "zone_id": zone.zone_id,
                            "metadata_json": json.dumps({"alert_type": alert_type}),
                            "created_at": ev_ts,
                        }
                    )
                    ev_id += 1

                    # Funnel Step 5: feedback_submitted (~50% of active users respond)
                    if i < 3:
                        rating = (
                            "helpful"
                            if (deliv_id % 7) not in {5, 6}
                            else ("too_late" if deliv_id % 7 == 5 else "inaccurate")
                        )
                        feedbacks.append(
                            {
                                "feedback_id": fb_id,
                                "delivery_id": deliv_id,
                                "user_id": uid,
                                "rating": rating,
                                "created_at": ev_ts + timedelta(minutes=10),
                            }
                        )
                        fb_id += 1
                        events.append(
                            {
                                "event_id": ev_id,
                                "user_id": uid,
                                "event_type": "feedback_submitted",
                                "zone_id": zone.zone_id,
                                "metadata_json": json.dumps({"rating": rating}),
                                "created_at": ev_ts + timedelta(minutes=10),
                            }
                        )
                        ev_id += 1
                    deliv_id += 1

    return {
        "users": users,
        "alert_subscriptions": subs,
        "alert_deliveries": deliveries,
        "user_feedback": feedbacks,
        "user_events": events,
    }


def _read_sqlite_oltp(sqlite_path: Path) -> dict[str, list[dict[str, Any]]]:
    empty: dict[str, list[dict[str, Any]]] = {
        "users": [],
        "alert_subscriptions": [],
        "alert_deliveries": [],
        "user_feedback": [],
        "user_events": [],
    }
    if not sqlite_path.exists():
        return empty

    with sqlite3.connect(str(sqlite_path)) as conn:
        conn.row_factory = sqlite3.Row
        existing = {
            r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        if "users" not in existing:
            return empty

        result = {}
        for tbl in empty:
            if tbl not in existing:
                result[tbl] = []
                continue
            rows = [dict(r) for r in conn.execute(f"SELECT * FROM {tbl}").fetchall()]
            for r in rows:
                for ts_col in ("created_at", "updated_at", "sent_at"):
                    if ts_col in r and r[ts_col] is not None:
                        r[ts_col] = _parse_ts(r[ts_col])
                if "is_active" in r:
                    r["is_active"] = bool(r["is_active"])
            result[tbl] = rows
        return result


def _read_postgres_oltp(database_url: str) -> dict[str, list[dict[str, Any]]]:
    import psycopg

    tables = ["users", "alert_subscriptions", "alert_deliveries", "user_feedback", "user_events"]
    result: dict[str, list[dict[str, Any]]] = {}
    with psycopg.connect(database_url) as conn, conn.cursor() as cur:
        for tbl in tables:
            cur.execute(f"SELECT * FROM app.{tbl}")
            cols = [d[0] for d in cur.description]
            rows = []
            for tup in cur.fetchall():
                rec = dict(zip(cols, tup, strict=True))
                for ts_col in ("created_at", "updated_at", "sent_at"):
                    if ts_col in rec and rec[ts_col] is not None:
                        rec[ts_col] = _parse_ts(rec[ts_col])
                if "pm25_threshold" in rec and rec["pm25_threshold"] is not None:
                    rec["pm25_threshold"] = float(rec["pm25_threshold"])
                if "pm25_value" in rec and rec["pm25_value"] is not None:
                    rec["pm25_value"] = float(rec["pm25_value"])
                rows.append(rec)
            result[tbl] = rows
    return result


def materialize_oltp_to_duckdb(
    settings: Settings,
    duckdb_path: Path,
    seed_demo_if_empty: bool = False,
) -> dict[str, Any]:
    """Load OLTP/CDC tables into DuckDB `raw_oltp` schema for dbt Product Analytics Marts."""
    now_utc = datetime.now(UTC)
    db_url = settings.database_url.strip()

    if db_url.startswith(("postgres://", "postgresql://")):
        data = _read_postgres_oltp(db_url)
        data_mode = "live_postgres_cdc"
    else:
        data = _read_sqlite_oltp(settings.oltp_sqlite_path)
        data_mode = "live_sqlite_oltp"

    if len(data["users"]) == 0 and seed_demo_if_empty:
        data = _generate_cdc_simulation_dataset(now_utc)
        data_mode = "cdc_simulation"
    elif len(data["users"]) == 0:
        data_mode = "empty_oltp"

    schemas = {
        "users": USERS_SCHEMA,
        "alert_subscriptions": SUBSCRIPTIONS_SCHEMA,
        "alert_deliveries": DELIVERIES_SCHEMA,
        "user_feedback": FEEDBACK_SCHEMA,
        "user_events": EVENTS_SCHEMA,
    }

    meta_arrow = pa.Table.from_pylist(
        [
            {
                "data_mode": data_mode,
                "total_users": len(data["users"]),
                "active_subscriptions": sum(
                    1 for s in data["alert_subscriptions"] if s.get("is_active")
                ),
                "synced_at_utc": now_utc,
            }
        ]
    )

    duckdb_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(duckdb_path)) as con:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw_oltp")
        for tbl, schema in schemas.items():
            arrow_tbl = pa.Table.from_pylist(data[tbl], schema=schema)
            con.register(f"oltp_{tbl}_arrow", arrow_tbl)
            con.execute(
                f"CREATE OR REPLACE TABLE raw_oltp.{tbl} AS SELECT * FROM oltp_{tbl}_arrow"
            )
        con.register("oltp_meta_arrow", meta_arrow)
        con.execute(
            "CREATE OR REPLACE TABLE raw_oltp.product_source_meta AS SELECT * FROM oltp_meta_arrow"
        )

    logger.info(
        "oltp_materialized_to_duckdb",
        data_mode=data_mode,
        users=len(data["users"]),
        events=len(data["user_events"]),
        deliveries=len(data["alert_deliveries"]),
    )
    return {
        "data_mode": data_mode,
        "total_users": len(data["users"]),
        "total_events": len(data["user_events"]),
    }
