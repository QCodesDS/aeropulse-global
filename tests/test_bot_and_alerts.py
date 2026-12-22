"""Tests for Telegram Bot lifecycle, OLTP repository, alert engine, and Lambda webhook."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from bot.alert_engine import dispatch_alerts
from bot.lambda_handler import lambda_handler
from bot.repository import OLTPRepository
from bot.telegram_bot import handle_update


def _sample_gold_payload(pm25_d1: float = 68.5, us_aqi_d1: int = 158) -> dict[str, Any]:
    return {
        "meta": {"generated_at_utc": "2026-12-22T06:00:00+00:00"},
        "latest": [
            {
                "zone_id": "hcmc-district-1",
                "city": "Ho Chi Minh City",
                "district": "District 1",
                "district_vi": "Quận 1",
                "country_code": "VN",
                "region": "Central",
                "observed_at_utc": "2026-12-21T23:00:00+00:00",
                "observed_at_local": "2026-12-22T06:00:00",
                "local_hour": 6,
                "pm25": pm25_d1,
                "pm10": 82.0,
                "us_aqi": us_aqi_d1,
                "temperature_c": 28.5,
                "relative_humidity_pct": 68,
                "wind_speed_kmh": 8.0,
                "aqi_category": "Unhealthy",
                "running_score": 28,
                "pm25_rolling_24h_avg": 52.3,
            }
        ],
        "running_windows_by_zone": {
            "hcmc-district-1": [
                {
                    "local_window_label": "06:00 - 07:00",
                    "pm25": 24.0,
                    "us_aqi": 76,
                    "temperature_c": 26.0,
                    "running_score": 72,
                    "window_type": "RECOMMENDED",
                },
                {
                    "local_window_label": "14:00 - 15:00",
                    "pm25": 79.0,
                    "us_aqi": 163,
                    "aqi_category": "Unhealthy",
                    "temperature_c": 33.0,
                    "running_score": 12,
                    "window_type": "AVOID_PEAK",
                },
            ]
        },
    }


def test_full_telegram_user_lifecycle_and_events(tmp_path: Path) -> None:
    repo = OLTPRepository(sqlite_path=tmp_path / "app.db")
    gold = _sample_gold_payload()
    sent: list[tuple[int, str, dict | None]] = []
    acks: list[tuple[str, str | None]] = []

    def _send(chat_id: int, text: str, markup: dict | None) -> None:
        sent.append((chat_id, text, markup))

    def _ack(cb_id: str, text: str | None) -> None:
        acks.append((cb_id, text))

    # 1. /start
    action = handle_update(
        {"message": {"from": {"id": 101, "username": "runner_hn"}, "text": "/start"}},
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "started"
    assert len(sent) == 1

    # 2. Pick Vietnamese language
    action = handle_update(
        {
            "callback_query": {
                "id": "cb1",
                "from": {"id": 101, "username": "runner_hn"},
                "data": "lang:vi",
            }
        },
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "language_set:vi"
    assert repo.get_user(101).language_code == "vi"

    # 2b. Tap Central area in 2-step HCMC menu
    action = handle_update(
        {
            "callback_query": {
                "id": "cb_area",
                "from": {"id": 101, "username": "runner_hcmc"},
                "data": "area:Central",
            }
        },
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "area_selected:Central"

    # 3. Subscribe to HCMC - District 1
    action = handle_update(
        {
            "callback_query": {
                "id": "cb2",
                "from": {"id": 101, "username": "runner_hcmc"},
                "data": "sub:hcmc-district-1",
            }
        },
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "subscribed:hcmc-district-1"
    subs = repo.list_active_subscriptions(user_id=101)
    assert len(subs) == 1
    assert subs[0].pm25_threshold == 35.0

    # 4. Customize PM2.5 threshold via 1-tap health preset button (Kids / Sensitive = 25)
    action = handle_update(
        {
            "callback_query": {
                "id": "cb_thr",
                "from": {"id": 101, "username": "runner_hcmc"},
                "data": "thr:25",
            }
        },
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "threshold_preset:25"
    assert repo.list_active_subscriptions(user_id=101)[0].pm25_threshold == 25.0

    # 5. Request live report via 1-tap button (natural Vietnamese category & no raw IT jargon)
    action = handle_update(
        {
            "callback_query": {
                "id": "cb_now",
                "from": {"id": 101, "username": "runner_hcmc"},
                "data": "act:now",
            }
        },
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "now_sent"
    assert "68.5" in sent[-1][1]
    assert "Ô nhiễm" in sent[-1][1]
    assert "06:00 - 07:00" in sent[-1][1]

    # 6. Pause alerts via 1-tap button
    action = handle_update(
        {
            "callback_query": {
                "id": "cb_stop",
                "from": {"id": 101, "username": "runner_hcmc"},
                "data": "act:stop",
            }
        },
        repo,
        gold,
        _send,
        _ack,
    )
    assert action == "stopped"
    assert repo.list_active_subscriptions(user_id=101) == []

    counts = repo.get_summary_counts()
    assert counts["users"] == 1
    assert counts["user_events"] >= 6


def test_alert_dispatch_idempotency_cooldown_and_feedback(tmp_path: Path) -> None:
    repo = OLTPRepository(sqlite_path=tmp_path / "alerts.db")
    repo.upsert_user(user_id=202, username="parent_hcmc", language_code="vi")
    # 06:00 HCMC (+7) == 23:00 UTC previous day
    repo.upsert_subscription(
        user_id=202,
        zone_id="hcmc-district-1",
        city="Ho Chi Minh City",
        pm25_threshold=35.0,
        daily_digest_hour=6,
    )

    gold = _sample_gold_payload(pm25_d1=68.5, us_aqi_d1=158)
    delivered: list[tuple[int, str, dict | None]] = []

    def _mock_sender(chat_id: int, text: str, markup: dict | None) -> bool:
        delivered.append((chat_id, text, markup))
        return True

    # Run 1 at 23:00 UTC (= 06:00 HCMC local): triggers 1 morning digest + 1 PM2.5 spike alert
    t0 = datetime(2026, 12, 21, 23, 5, tzinfo=UTC)
    stats1 = dispatch_alerts(repo, gold, _mock_sender, now_utc=t0, spike_cooldown_hours=3)
    assert stats1.morning_digests_sent == 1
    assert stats1.spike_alerts_sent == 1
    assert len(delivered) == 2

    # Run 2 immediately (simulating retry): 0 new sends, both skipped by idempotency / cooldown
    stats2 = dispatch_alerts(repo, gold, _mock_sender, now_utc=t0, spike_cooldown_hours=3)
    assert stats2.morning_digests_sent == 0
    assert stats2.spike_alerts_sent == 0
    assert stats2.skipped_cooldown_or_duplicate == 2

    # Run 3 after 1 hour (still inside 3-hour spike cooldown): still 0 spikes sent
    t1 = t0 + timedelta(hours=1)
    gold_next_hour = _sample_gold_payload(pm25_d1=75.0, us_aqi_d1=161)
    gold_next_hour["latest"][0]["observed_at_utc"] = "2026-12-22T00:00:00+00:00"
    stats3 = dispatch_alerts(
        repo, gold_next_hour, _mock_sender, now_utc=t1, spike_cooldown_hours=3
    )
    assert stats3.spike_alerts_sent == 0
    assert stats3.skipped_cooldown_or_duplicate == 1

    # Run 4 after 4 hours (cooldown expired + new observed bucket): spike alert allowed again!
    t2 = t0 + timedelta(hours=4)
    gold_later = _sample_gold_payload(pm25_d1=82.0, us_aqi_d1=165)
    gold_later["latest"][0]["observed_at_utc"] = "2026-12-22T03:00:00+00:00"
    stats4 = dispatch_alerts(repo, gold_later, _mock_sender, now_utc=t2, spike_cooldown_hours=3)
    assert stats4.spike_alerts_sent == 1

    # User taps inline feedback button on delivery #1
    first_markup = delivered[0][2]
    assert first_markup is not None
    cb_data = first_markup["inline_keyboard"][0][0]["callback_data"]
    assert cb_data.startswith("fb:") and cb_data.endswith(":helpful")

    fb_action = handle_update(
        {
            "callback_query": {
                "id": "cb_fb",
                "from": {"id": 202, "username": "parent_hn"},
                "data": cb_data,
            }
        },
        repo,
        gold,
        lambda *_: None,
        lambda *_: None,
    )
    assert fb_action == "feedback:helpful"
    assert repo.get_summary_counts()["user_feedback"] == 1


def test_lambda_webhook_handler_auth_and_processing(monkeypatch, tmp_path: Path) -> None:
    payload_file = tmp_path / "payload.json"
    payload_file.write_text(json.dumps(_sample_gold_payload()), encoding="utf-8")

    monkeypatch.setenv("LOCAL_OLTP_SQLITE_PATH", str(tmp_path / "lambda.db"))
    monkeypatch.setenv("DATABASE_URL", "")
    monkeypatch.setenv("TELEGRAM_WEBHOOK_SECRET", "super-secret-token")
    monkeypatch.setenv("AEROPULSE_LAMBDA_DRY_RUN", "true")
    monkeypatch.setattr("bot.lambda_handler.load_gold_payload", lambda: _sample_gold_payload())

    # Reject wrong secret header
    bad_resp = lambda_handler(
        {"headers": {"X-Telegram-Bot-Api-Secret-Token": "wrong"}, "body": "{}"},
    )
    assert bad_resp["statusCode"] == 401

    # Accept valid secret header and process /start update
    good_resp = lambda_handler(
        {
            "headers": {"X-Telegram-Bot-Api-Secret-Token": "super-secret-token"},
            "body": json.dumps(
                {"message": {"from": {"id": 303, "username": "global_dev"}, "text": "/start"}}
            ),
        }
    )
    assert good_resp["statusCode"] == 200
    assert json.loads(good_resp["body"])["action"] == "started"
