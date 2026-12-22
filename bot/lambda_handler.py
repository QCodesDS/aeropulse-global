"""AWS Lambda Webhook Handler for AeroPulse Global Telegram Bot (Always Free Tier — 0 USD).

Compatible with AWS Lambda Function URLs & API Gateway HTTP API (v2).
Validates optional `X-Telegram-Bot-Api-Secret-Token` header before processing updates.
"""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
import structlog

from bot.gold_reader import load_gold_payload
from bot.repository import OLTPRepository
from bot.telegram_bot import handle_update
from ingestion.config import get_settings

logger = structlog.get_logger(__name__)


def lambda_handler(event: dict[str, Any], context: Any = None) -> dict[str, Any]:
    """AWS Lambda entrypoint handling Telegram webhook POST payloads."""
    expected_secret = os.getenv("TELEGRAM_WEBHOOK_SECRET", "").strip()
    if expected_secret:
        headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
        provided = headers.get("x-telegram-bot-api-secret-token", "")
        if provided != expected_secret:
            logger.warning("telegram_webhook_unauthorized")
            return {"statusCode": 401, "body": json.dumps({"error": "unauthorized"})}

    raw_body = event.get("body", "{}")
    try:
        update = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except json.JSONDecodeError:
        return {"statusCode": 400, "body": json.dumps({"error": "invalid_json"})}

    settings = get_settings()
    repo = OLTPRepository.from_settings(settings)
    gold_payload = load_gold_payload()
    token = settings.telegram_bot_token.strip()
    dry_run = os.getenv("AEROPULSE_LAMBDA_DRY_RUN", "false").lower() == "true" or not token

    def _send(chat_id: int, text: str, reply_markup: dict[str, Any] | None = None) -> None:
        if dry_run:
            logger.info("lambda_dry_send", chat_id=chat_id, length=len(text))
            return
        body: dict[str, Any] = {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        if reply_markup:
            body["reply_markup"] = reply_markup
        with httpx.Client(timeout=10.0) as client:
            client.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json=body,
            ).raise_for_status()

    def _ack(cb_id: str, text: str | None = None) -> None:
        if dry_run:
            return
        body: dict[str, Any] = {"callback_query_id": cb_id}
        if text:
            body["text"] = text
        with httpx.Client(timeout=10.0) as client:
            client.post(f"https://api.telegram.org/bot{token}/answerCallbackQuery", json=body)

    action = handle_update(
        update=update,
        repo=repo,
        gold_payload=gold_payload,
        send_message=_send,
        answer_callback=_ack,
        dashboard_url=settings.dashboard_url,
    )
    return {"statusCode": 200, "body": json.dumps({"ok": True, "action": action})}
