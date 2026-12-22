"""Interactive Bilingual (EN/VN) Telegram Bot (Long-Polling + Serverless Webhook Compatible).

Commands:
  /start            - Onboarding & language selection
  /subscribe        - Choose monitored district / global city
  /now              - Live PM2.5, AQI & Top 3 running windows from dbt Gold Mart
  /threshold <num>  - Set personal PM2.5 alert threshold (e.g. /threshold 35)
  /stop             - Pause active subscriptions
"""

from __future__ import annotations

import argparse
import time
from collections.abc import Callable
from typing import Any

import httpx
import structlog

from bot.gold_reader import get_zone_running_windows, get_zone_snapshot, load_gold_payload
from bot.messages import (
    AREA_NAME_VI,
    area_selection_keyboard,
    format_live_zone_report,
    format_welcome,
    language_keyboard,
    main_menu_keyboard,
    threshold_preset_keyboard,
    zone_selection_keyboard,
)
from bot.repository import OLTPRepository
from ingestion.config import SUB_REGIONS, ZONE_BY_ID, get_settings

logger = structlog.get_logger(__name__)

SendFn = Callable[[int, str, dict[str, Any] | None], None]
CallbackAckFn = Callable[[str, str | None], None]


def handle_update(
    update: dict[str, Any],
    repo: OLTPRepository,
    gold_payload: dict[str, Any],
    send_message: SendFn,
    answer_callback: CallbackAckFn | None = None,
    dashboard_url: str = "https://qcodesds.github.io/aeropulse-global/",
) -> str:
    """Process a single Telegram Webhook or Long-Polling Update dict.

    Returns an action code string for observability & testing.
    """
    # 1. Handle Inline Keyboard Button Callbacks
    if "callback_query" in update:
        cb = update["callback_query"]
        cb_id = str(cb.get("id", ""))
        from_user = cb.get("from", {})
        user_id = int(from_user["id"])
        username = from_user.get("username")
        data = str(cb.get("data", ""))
        user = repo.upsert_user(user_id=user_id, username=username)

        if data.startswith("lang:"):
            lang = data.split(":", 1)[1]
            user = repo.upsert_user(user_id=user_id, username=username, language_code=lang)
            repo.log_event(user_id, "language_selected", metadata={"language": lang})
            if answer_callback:
                answer_callback(cb_id, "Đã chọn Tiếng Việt" if lang == "vi" else "English selected")
            send_message(
                user_id,
                format_welcome(lang, dashboard_url),
                area_selection_keyboard(lang),
            )
            return f"language_set:{lang}"

        if data.startswith("area:"):
            area = data.split(":", 1)[1]
            if area == "back" or area not in SUB_REGIONS:
                if answer_callback:
                    answer_callback(cb_id, None)
                prompt = (
                    "📍 Chọn khu vực trong TP.HCM:"
                    if user.language_code == "vi"
                    else "📍 Choose a Ho Chi Minh City area:"
                )
                send_message(user_id, prompt, area_selection_keyboard(user.language_code))
                return "area_menu"

            if answer_callback:
                answer_callback(cb_id, area)
            area_display = AREA_NAME_VI.get(area, area) if user.language_code == "vi" else area
            prompt = (
                f"📍 Chọn quận/huyện thuộc <b>{area_display}</b>:"
                if user.language_code == "vi"
                else f"📍 Choose a district in <b>{area_display}</b> HCMC:"
            )
            send_message(
                user_id,
                prompt,
                zone_selection_keyboard(user.language_code, sub_region=area),
            )
            return f"area_selected:{area}"

        if data.startswith("act:"):
            act = data.split(":", 1)[1]
            if answer_callback:
                answer_callback(cb_id, None)
            if act == "areas":
                prompt = (
                    "📍 Chọn khu vực bạn đang sống tại TP.HCM:"
                    if user.language_code == "vi"
                    else "📍 Pick your area in Ho Chi Minh City:"
                )
                send_message(user_id, prompt, area_selection_keyboard(user.language_code))
                return "action_areas"
            if act == "threshold":
                prompt = (
                    "🔔 Bạn muốn nhận nhắc nhở bụi mịn ở mức nào?\n"
                    "<i>(Chạm 1 trong 3 mức phù hợp nhất với gia đình bạn)</i>"
                    if user.language_code == "vi"
                    else "🔔 Choose how early you want dust alerts:"
                )
                send_message(user_id, prompt, threshold_preset_keyboard(user.language_code))
                return "action_threshold_menu"
            if act == "stop":
                count = repo.deactivate_user_subscriptions(user_id)
                repo.log_event(user_id, "unsubscribed", metadata={"deactivated": count})
                bye = (
                    "⏸️ Đã tạm tắt nhắc nhở tự động. Khi nào cần bật lại cứ chạm nút bên dưới nhé!"
                    if user.language_code == "vi"
                    else "⏸️ Automatic alerts paused. Tap below anytime to turn them back on!"
                )
                send_message(user_id, bye, main_menu_keyboard(user.language_code))
                return "stopped"
            if act == "now":
                subs = repo.list_active_subscriptions(user_id=user_id)
                if not subs:
                    msg = (
                        "Bạn chưa chọn quận nào — chọn khu vực bên dưới để xem ngay nhé!"
                        if user.language_code == "vi"
                        else "No district selected yet — pick an HCMC area below!"
                    )
                    send_message(user_id, msg, area_selection_keyboard(user.language_code))
                    return "now_no_sub"
                for sub in subs[:3]:
                    snapshot = get_zone_snapshot(gold_payload, sub.zone_id)
                    windows = get_zone_running_windows(gold_payload, sub.zone_id)
                    if snapshot:
                        send_message(
                            user_id,
                            format_live_zone_report(
                                snapshot=snapshot,
                                windows=windows,
                                lang=user.language_code,
                                dashboard_url=dashboard_url,
                            ),
                            main_menu_keyboard(user.language_code),
                        )
                repo.log_event(user_id, "checked_now", zone_id=subs[0].zone_id)
                return "now_sent"

        if data.startswith("thr:"):
            preset_val = float(data.split(":", 1)[1])
            updated = repo.update_user_threshold(user_id, preset_val)
            repo.log_event(
                user_id,
                "threshold_updated",
                metadata={"pm25_threshold": preset_val, "updated_rows": updated},
            )
            preset_name = (
                {25.0: "Trẻ nhỏ / Dễ dị ứng", 35.0: "Chạy bộ / Phổ thông", 55.0: "Chỉ báo bụi nặng"}
                .get(preset_val, f"{preset_val}")
                if user.language_code == "vi"
                else {25.0: "Kids / Sensitive", 35.0: "Everyday / Runners", 55.0: "Heavy Dust Only"}
                .get(preset_val, f"{preset_val}")
            )
            if answer_callback:
                answer_callback(cb_id, f"Đã lưu: {preset_name}")
            if user.language_code == "vi":
                confirm = (
                    f"✅ Đã lưu mức nhắc: <b>{preset_name}</b> "
                    f"(nhắc khi PM2.5 vượt {preset_val:.0f})."
                )
            else:
                confirm = (
                    f"✅ Saved sensitivity: <b>{preset_name}</b> "
                    f"(PM2.5 &gt; {preset_val:.0f})."
                )
            send_message(user_id, confirm, main_menu_keyboard(user.language_code))
            return f"threshold_preset:{int(preset_val)}"

        if data.startswith("sub:"):
            zone_id = data.split(":", 1)[1]
            zone = ZONE_BY_ID.get(zone_id)
            if zone is None:
                if answer_callback:
                    answer_callback(cb_id, "Unknown zone")
                return "unknown_zone"

            repo.upsert_subscription(
                user_id=user_id,
                zone_id=zone.zone_id,
                city=zone.city,
                pm25_threshold=35.0,
                daily_digest_hour=6,
            )
            repo.log_event(user_id, "zone_subscribed", zone_id=zone.zone_id)

            d_label = zone.district_vi if user.language_code == "vi" else zone.district
            ack_msg = (
                f"Đã đăng ký TP.HCM · {d_label}!"
                if user.language_code == "vi"
                else f"Subscribed to HCMC · {d_label}!"
            )
            if answer_callback:
                answer_callback(cb_id, ack_msg)

            snapshot = get_zone_snapshot(gold_payload, zone.zone_id)
            windows = get_zone_running_windows(gold_payload, zone.zone_id)
            if snapshot:
                header = (
                    f"✅ <b>Đã bật nhắc nhở cho {d_label}</b>\n"
                    "<i>(Bản tin sáng 06:00 &amp; báo khi bụi mịn vượt mức phổ thông)</i>"
                    if user.language_code == "vi"
                    else f"✅ <b>Alerts enabled for {d_label}</b>\n"
                    "<i>(06:00 morning digest &amp; fine-dust spike alerts)</i>"
                )
                send_message(
                    user_id,
                    format_live_zone_report(
                        snapshot=snapshot,
                        windows=windows,
                        lang=user.language_code,
                        dashboard_url=dashboard_url,
                        header=header,
                    ),
                    main_menu_keyboard(user.language_code),
                )
            return f"subscribed:{zone.zone_id}"

        if data.startswith("fb:"):
            parts = data.split(":")
            if len(parts) == 3:
                delivery_id = int(parts[1])
                rating = parts[2]
                repo.record_feedback(delivery_id=delivery_id, user_id=user_id, rating=rating)
                repo.log_event(
                    user_id,
                    "feedback_submitted",
                    metadata={"delivery_id": delivery_id, "rating": rating},
                )
                ack = (
                    "Cảm ơn phản hồi của bạn! 🙏"
                    if user.language_code == "vi"
                    else "Thanks for your feedback! 🙏"
                )
                if answer_callback:
                    answer_callback(cb_id, ack)
                return f"feedback:{rating}"

        return "callback_ignored"

    # 2. Handle Text Commands
    message = update.get("message")
    if not message or "text" not in message:
        return "ignored"

    from_user = message.get("from", {})
    user_id = int(from_user["id"])
    username = from_user.get("username")
    tg_lang = "en" if str(from_user.get("language_code", "vi")).startswith("en") else "vi"
    existing = repo.get_user(user_id)
    user = repo.upsert_user(
        user_id=user_id,
        username=username,
        language_code=existing.language_code if existing else tg_lang,
    )

    text = str(message["text"]).strip()
    parts = text.split()
    cmd = parts[0].lower().split("@")[0]

    if cmd == "/start":
        repo.log_event(user_id, "bot_started")
        send_message(
            user_id,
            "🌐 Chọn ngôn ngữ / Choose your language:",
            language_keyboard(),
        )
        return "started"

    if cmd in {"/subscribe", "/zones"}:
        prompt = (
            "📍 Chọn khu vực tại TP.HCM (trọn bộ 22 quận/huyện):"
            if user.language_code == "vi"
            else "📍 Choose a Ho Chi Minh City area (all 22 districts):"
        )
        send_message(user_id, prompt, area_selection_keyboard(user.language_code))
        return "subscribe_menu"

    if cmd == "/now":
        subs = repo.list_active_subscriptions(user_id=user_id)
        if not subs:
            msg = (
                "Bạn chưa đăng ký quận nào. Chọn khu vực TP.HCM bên dưới để xem ngay nhé!"
                if user.language_code == "vi"
                else "No active district yet. Pick an HCMC area below to get live metrics!"
            )
            send_message(user_id, msg, area_selection_keyboard(user.language_code))
            return "now_no_sub"

        for sub in subs[:3]:
            snapshot = get_zone_snapshot(gold_payload, sub.zone_id)
            windows = get_zone_running_windows(gold_payload, sub.zone_id)
            if snapshot:
                send_message(
                    user_id,
                    format_live_zone_report(
                        snapshot=snapshot,
                        windows=windows,
                        lang=user.language_code,
                        dashboard_url=dashboard_url,
                    ),
                    main_menu_keyboard(user.language_code),
                )
        repo.log_event(user_id, "checked_now", zone_id=subs[0].zone_id)
        return "now_sent"

    if cmd == "/threshold":
        if len(parts) < 2:
            hint = (
                "🔔 Chọn nhanh mức nhắc nhở phù hợp với bạn bên dưới:"
                if user.language_code == "vi"
                else "🔔 Choose your alert sensitivity below:"
            )
            send_message(user_id, hint, threshold_preset_keyboard(user.language_code))
            return "threshold_help"
        try:
            new_threshold = float(parts[1])
            if not (5.0 <= new_threshold <= 300.0):
                raise ValueError("out of range")
        except ValueError:
            err = (
                "Ngưỡng không hợp lệ. Nhập số từ 5 đến 300 (ví dụ: <code>/threshold 35</code>)."
                if user.language_code == "vi"
                else "Invalid value. Use 5–300 (e.g. <code>/threshold 35</code>)."
            )
            send_message(user_id, err, None)
            return "threshold_invalid"

        updated = repo.update_user_threshold(user_id, new_threshold)
        repo.log_event(
            user_id,
            "threshold_updated",
            metadata={"pm25_threshold": new_threshold, "updated_rows": updated},
        )
        confirm = (
            f"✅ Đã cập nhật ngưỡng cảnh báo PM2.5 thành <b>{new_threshold} µg/m³</b>."
            if user.language_code == "vi"
            else f"✅ Updated your PM2.5 spike alert threshold to <b>{new_threshold} µg/m³</b>."
        )
        send_message(user_id, confirm, None)
        return "threshold_updated"

    if cmd == "/stop":
        count = repo.deactivate_user_subscriptions(user_id)
        repo.log_event(user_id, "unsubscribed", metadata={"deactivated": count})
        bye = (
            "⏸️ Đã tạm dừng tất cả cảnh báo. Gõ /subscribe bất cứ lúc nào để bật lại!"
            if user.language_code == "vi"
            else "⏸️ All alerts paused. Send /subscribe anytime to resume!"
        )
        send_message(user_id, bye, None)
        return "stopped"

    help_text = (
        "🌬️ Bạn chỉ cần chạm vào các nút bên dưới để xem không khí hoặc đổi cài đặt nhé:"
        if user.language_code == "vi"
        else "🌬️ Tap any button below to check live air quality or update your settings:"
    )
    send_message(user_id, help_text, main_menu_keyboard(user.language_code))
    return "help"


def run_polling(bot_token: str) -> None:
    """Run local long-polling bot loop for zero-infrastructure dev & testing."""
    if not bot_token.strip():
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN is empty. See bot/SETUP_TELEGRAM.md to create a free bot in 1 min."
        )

    settings = get_settings()
    repo = OLTPRepository.from_settings(settings)
    base_url = f"https://api.telegram.org/bot{bot_token.strip()}"
    offset = 0

    def _send(chat_id: int, text: str, reply_markup: dict[str, Any] | None = None) -> None:
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if reply_markup:
            payload["reply_markup"] = reply_markup
        with httpx.Client(timeout=15.0) as client:
            client.post(f"{base_url}/sendMessage", json=payload).raise_for_status()

    def _ack(cb_id: str, text: str | None = None) -> None:
        body: dict[str, Any] = {"callback_query_id": cb_id}
        if text:
            body["text"] = text
        with httpx.Client(timeout=10.0) as client:
            client.post(f"{base_url}/answerCallbackQuery", json=body)

    logger.info("telegram_bot_polling_started")
    with httpx.Client(timeout=35.0) as poll_client:
        while True:
            try:
                resp = poll_client.get(
                    f"{base_url}/getUpdates",
                    params={"offset": offset, "timeout": 25},
                )
                resp.raise_for_status()
                updates = resp.json().get("result", [])
                if updates:
                    gold_payload = load_gold_payload()
                    for upd in updates:
                        offset = int(upd["update_id"]) + 1
                        action = handle_update(
                            update=upd,
                            repo=repo,
                            gold_payload=gold_payload,
                            send_message=_send,
                            answer_callback=_ack,
                            dashboard_url=settings.dashboard_url,
                        )
                        logger.info("telegram_update_handled", action=action)
            except KeyboardInterrupt:
                logger.info("telegram_bot_stopped_by_user")
                break
            except Exception as exc:
                logger.error("telegram_polling_error", error=str(exc))
                time.sleep(3)


def main() -> None:
    parser = argparse.ArgumentParser(description="AeroPulse Global Telegram Bot")
    parser.add_argument(
        "--set-webhook",
        type=str,
        default="",
        help="Register an HTTPS webhook URL (e.g. AWS Lambda Function URL) with Telegram",
    )
    args = parser.parse_args()
    settings = get_settings()

    if args.set_webhook:
        if not settings.telegram_bot_token.strip():
            raise SystemExit("TELEGRAM_BOT_TOKEN is required to set webhook.")
        url = f"https://api.telegram.org/bot{settings.telegram_bot_token.strip()}/setWebhook"
        resp = httpx.post(url, json={"url": args.set_webhook}, timeout=15.0)
        resp.raise_for_status()
        logger.info("telegram_webhook_configured", response=resp.json())
        return

    run_polling(settings.telegram_bot_token)


if __name__ == "__main__":
    main()
