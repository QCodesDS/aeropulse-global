"""Idempotent Alert Evaluation & Dispatch Engine (Morning Clean-Running Digest + PM2.5 Spikes).

Enforces at-most-once delivery via deterministic `idempotency_key` + per-zone cooldown so
GitHub Actions / Lambda retries never spam subscribers.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from zoneinfo import ZoneInfo

import httpx
import structlog
from rich.console import Console
from rich.table import Table

from bot.gold_reader import get_zone_running_windows, get_zone_snapshot, load_gold_payload
from bot.messages import feedback_keyboard, format_live_zone_report
from bot.repository import OLTPRepository, SubscriptionRecord
from ingestion.config import ZONE_BY_ID, get_settings

logger = structlog.get_logger(__name__)
console = Console()

MessageSender = Callable[[int, str, dict[str, Any] | None], bool]


@dataclass
class DispatchStats:
    subscriptions_checked: int = 0
    spike_alerts_sent: int = 0
    morning_digests_sent: int = 0
    skipped_cooldown_or_duplicate: int = 0
    failed_deliveries: int = 0


def build_telegram_sender(bot_token: str, dry_run: bool = False) -> MessageSender:
    """Create a Telegram sendMessage callable (or dry-run console printer)."""
    if dry_run or not bot_token.strip():
        def _dry_send(chat_id: int, text: str, reply_markup: dict[str, Any] | None = None) -> bool:
            logger.info(
                "dry_run_telegram_send",
                chat_id=chat_id,
                preview=text.replace("\n", " ")[:120],
                has_buttons=reply_markup is not None,
            )
            return True

        return _dry_send

    api_url = f"https://api.telegram.org/bot{bot_token.strip()}/sendMessage"

    def _live_send(chat_id: int, text: str, reply_markup: dict[str, Any] | None = None) -> bool:
        body: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if reply_markup:
            body["reply_markup"] = reply_markup
        try:
            with httpx.Client(timeout=15.0) as client:
                resp = client.post(api_url, json=body)
                resp.raise_for_status()
                return True
        except Exception as exc:
            logger.error("telegram_send_failed", chat_id=chat_id, error=str(exc))
            return False

    return _live_send


def _evaluate_subscription(
    sub: SubscriptionRecord,
    gold_payload: dict[str, Any],
    repo: OLTPRepository,
    sender: MessageSender,
    dashboard_url: str,
    now_utc: datetime,
    spike_cooldown_hours: int,
    stats: DispatchStats,
) -> None:
    snapshot = get_zone_snapshot(gold_payload, sub.zone_id)
    if snapshot is None:
        return

    windows = get_zone_running_windows(gold_payload, sub.zone_id)
    zone_meta = ZONE_BY_ID.get(sub.zone_id)
    tz = ZoneInfo(zone_meta.timezone) if zone_meta else UTC
    local_now = now_utc.astimezone(tz)
    local_date_str = local_now.strftime("%Y-%m-%d")

    pm25_val = snapshot.get("pm25")
    us_aqi_val = snapshot.get("us_aqi")

    # 1. Morning Clean-Running Digest (sent once/day when local hour matches user's digest hour)
    if local_now.hour == sub.daily_digest_hour:
        digest_key = f"digest|{sub.user_id}|{sub.zone_id}|{local_date_str}"
        delivery_id = repo.try_record_delivery(
            idempotency_key=digest_key,
            user_id=sub.user_id,
            zone_id=sub.zone_id,
            alert_type="morning_digest",
            pm25_value=pm25_val,
            us_aqi=us_aqi_val,
            sent_at=now_utc,
        )
        if delivery_id is None:
            stats.skipped_cooldown_or_duplicate += 1
        else:
            district_name = (
                snapshot.get("district_vi") or snapshot.get("district")
                if sub.language_code == "vi"
                else snapshot.get("district")
            )
            header = (
                f"☀️ <b>Chào buổi sáng — {district_name} (TP.HCM)</b>"
                if sub.language_code == "vi"
                else f"☀️ <b>Morning Air Digest — {district_name} (HCMC)</b>"
            )
            msg = format_live_zone_report(
                snapshot=snapshot,
                windows=windows,
                lang=sub.language_code,
                dashboard_url=dashboard_url,
                header=header,
            )
            ok = sender(sub.user_id, msg, feedback_keyboard(delivery_id, sub.language_code))
            if ok:
                stats.morning_digests_sent += 1
                repo.log_event(
                    sub.user_id,
                    "alert_sent",
                    zone_id=sub.zone_id,
                    metadata={"alert_type": "morning_digest", "delivery_id": delivery_id},
                    created_at=now_utc,
                )
            else:
                stats.failed_deliveries += 1

    # 2. Real-Time PM2.5 Spike Alert (when live PM2.5 >= personal threshold, with cooldown guard)
    if pm25_val is not None and float(pm25_val) >= sub.pm25_threshold:
        if repo.has_recent_alert(
            user_id=sub.user_id,
            zone_id=sub.zone_id,
            alert_type="spike_alert",
            cooldown_hours=spike_cooldown_hours,
            now_utc=now_utc,
        ):
            stats.skipped_cooldown_or_duplicate += 1
            return

        obs_bucket = str(snapshot.get("observed_at_utc", local_date_str))[:13]
        spike_key = f"spike|{sub.user_id}|{sub.zone_id}|{obs_bucket}"
        delivery_id = repo.try_record_delivery(
            idempotency_key=spike_key,
            user_id=sub.user_id,
            zone_id=sub.zone_id,
            alert_type="spike_alert",
            pm25_value=float(pm25_val),
            us_aqi=us_aqi_val,
            sent_at=now_utc,
        )
        if delivery_id is None:
            stats.skipped_cooldown_or_duplicate += 1
            return

        district_name = (
            snapshot.get("district_vi") or snapshot.get("district")
            if sub.language_code == "vi"
            else snapshot.get("district")
        )
        header = (
            f"🚨 <b>Nhắc nhở: Bụi mịn tại {district_name} đang tăng cao!</b>"
            if sub.language_code == "vi"
            else f"🚨 <b>Alert: Fine dust rising in {district_name} (HCMC)!</b>"
        )
        msg = format_live_zone_report(
            snapshot=snapshot,
            windows=windows,
            lang=sub.language_code,
            dashboard_url=dashboard_url,
            header=header,
        )
        ok = sender(sub.user_id, msg, feedback_keyboard(delivery_id, sub.language_code))
        if ok:
            stats.spike_alerts_sent += 1
            repo.log_event(
                sub.user_id,
                "alert_sent",
                zone_id=sub.zone_id,
                metadata={
                    "alert_type": "spike_alert",
                    "delivery_id": delivery_id,
                    "pm25": float(pm25_val),
                    "threshold": sub.pm25_threshold,
                },
                created_at=now_utc,
            )
        else:
            stats.failed_deliveries += 1


def dispatch_alerts(
    repo: OLTPRepository,
    gold_payload: dict[str, Any],
    sender: MessageSender,
    dashboard_url: str = "https://qcodesds.github.io/aeropulse-global/",
    now_utc: datetime | None = None,
    spike_cooldown_hours: int = 3,
) -> DispatchStats:
    """Evaluate all active subscriptions against Gold Mart data and dispatch idempotent alerts."""
    ts = (now_utc or datetime.now(UTC)).astimezone(UTC)
    subs = repo.list_active_subscriptions()
    stats = DispatchStats(subscriptions_checked=len(subs))

    for sub in subs:
        _evaluate_subscription(
            sub=sub,
            gold_payload=gold_payload,
            repo=repo,
            sender=sender,
            dashboard_url=dashboard_url,
            now_utc=ts,
            spike_cooldown_hours=spike_cooldown_hours,
            stats=stats,
        )

    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="AeroPulse Global Idempotent Alert Dispatcher")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Evaluate alerts and log deliveries without calling live Telegram API",
    )
    parser.add_argument(
        "--seed-demo-user",
        action="store_true",
        help="Seed a sample subscriber in Hanoi (threshold 10 µg/m3) to test end-to-end dispatch",
    )
    args = parser.parse_args()

    settings = get_settings()
    repo = OLTPRepository.from_settings(settings)

    if args.seed_demo_user:
        repo.upsert_user(user_id=9990001, username="demo_runner_hcmc", language_code="vi")
        repo.upsert_subscription(
            user_id=9990001,
            zone_id="hcmc-district-1",
            city="Ho Chi Minh City",
            pm25_threshold=10.0,
            daily_digest_hour=datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).hour,
        )
        repo.log_event(9990001, "zone_subscribed", zone_id="hcmc-district-1")

    gold_payload = load_gold_payload()
    sender = build_telegram_sender(settings.telegram_bot_token, dry_run=args.dry_run)
    stats = dispatch_alerts(
        repo=repo,
        gold_payload=gold_payload,
        sender=sender,
        dashboard_url=settings.dashboard_url,
    )

    tbl = Table(title="AeroPulse Alert Dispatch Summary")
    tbl.add_column("Metric", style="bold")
    tbl.add_column("Count", justify="right")
    tbl.add_row("Active Subscriptions Checked", str(stats.subscriptions_checked))
    tbl.add_row("PM2.5 Spike Alerts Sent", f"[yellow]{stats.spike_alerts_sent}[/yellow]")
    tbl.add_row("Morning Digests Sent", f"[green]{stats.morning_digests_sent}[/green]")
    tbl.add_row("Skipped (Cooldown / Duplicate)", str(stats.skipped_cooldown_or_duplicate))
    tbl.add_row("Failed Deliveries", str(stats.failed_deliveries))
    console.print(tbl)


if __name__ == "__main__":
    main()
