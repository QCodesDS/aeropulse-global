"""Tests for Debezium CDC envelopes, Stream-Table Join KTable, watermarks, and Airflow DAG."""

from __future__ import annotations

import json
from pathlib import Path

from orchestration.dags.aeropulse_lakehouse_dag import aeropulse_lakehouse_dag
from streaming.stream_join import StreamTableJoinProcessor, run_simulation_demo


def test_stream_table_join_cdc_lifecycle_and_tombstones() -> None:
    proc = StreamTableJoinProcessor(max_lateness_minutes=60)

    # 1. CDC snapshot read (op='r') of user & subscription
    proc.process_user_cdc(
        {"user_id": 10},
        {"op": "r", "after": {"user_id": 10, "language_code": "en"}},
    )
    res = proc.process_subscription_cdc(
        {"subscription_id": 100},
        {
            "op": "r",
            "after": {
                "subscription_id": 100,
                "user_id": 10,
                "zone_id": "sg-singapore-central",
                "city": "Singapore",
                "pm25_threshold": 30.0,
                "is_active": True,
            },
        },
    )
    assert res == "upserted:r"
    assert proc.ktable.active_count == 1

    # 2. Telemetry breaches threshold -> emits alert in English
    alerts = proc.process_telemetry(
        {
            "record_id": "t1",
            "zone_id": "sg-singapore-central",
            "city": "Singapore",
            "district": "Marina Bay",
            "observed_at_utc": "2026-12-22T06:00:00Z",
            "pm25": 45.0,
            "us_aqi": 124,
        }
    )
    assert len(alerts) == 1
    assert alerts[0].language_code == "en"
    assert alerts[0].user_threshold == 30.0

    # 3. Duplicate frame in same hour -> suppressed idempotently
    dup_alerts = proc.process_telemetry(
        {
            "record_id": "t1-retry",
            "zone_id": "sg-singapore-central",
            "city": "Singapore",
            "district": "Marina Bay",
            "observed_at_utc": "2026-12-22T06:20:00Z",
            "pm25": 48.0,
            "us_aqi": 130,
        }
    )
    assert len(dup_alerts) == 0
    assert proc.metrics.duplicate_alerts_suppressed == 1

    # 4. Out-of-order late event (>60m behind watermark) -> dropped
    late_alerts = proc.process_telemetry(
        {
            "record_id": "t-late",
            "zone_id": "sg-singapore-central",
            "city": "Singapore",
            "district": "Marina Bay",
            "observed_at_utc": "2026-12-22T04:00:00Z",
            "pm25": 95.0,
            "us_aqi": 171,
        }
    )
    assert len(late_alerts) == 0
    assert proc.metrics.late_events_dropped == 1

    # 5. Soft-deactivation via CDC UPDATE (is_active=False) removes subscription immediately
    res_update = proc.process_subscription_cdc(
        {"subscription_id": 100},
        {
            "op": "u",
            "before": {"subscription_id": 100, "is_active": True},
            "after": {
                "subscription_id": 100,
                "user_id": 10,
                "zone_id": "sg-singapore-central",
                "city": "Singapore",
                "pm25_threshold": 30.0,
                "is_active": False,
            },
        },
    )
    assert res_update == "deactivated"
    assert proc.ktable.active_count == 0

    # 6. Kafka compaction tombstone (value=None) handled safely
    res_tomb = proc.process_subscription_cdc({"subscription_id": 100}, None)
    assert res_tomb == "tombstone_evicted"


def test_simulation_demo_and_debezium_config_valid() -> None:
    metrics = run_simulation_demo()
    assert metrics.alerts_emitted == 1
    assert metrics.duplicate_alerts_suppressed == 1
    assert metrics.late_events_dropped == 1

    cfg_path = Path("docker/debezium/register-postgres-cdc.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    assert cfg["plugin.name"] == "pgoutput"
    assert cfg["tombstones.on.delete"] == "true"
    assert "app.alert_subscriptions" in cfg["table.include.list"]


def test_airflow_dag_definition_loads_cleanly() -> None:
    assert callable(aeropulse_lakehouse_dag)
    dag_meta = getattr(aeropulse_lakehouse_dag, "_airflow_dag_config", None)
    if dag_meta is not None:
        assert dag_meta["dag_id"] == "aeropulse_lakehouse_pipeline"
        assert dag_meta["schedule"] == "*/30 * * * *"
