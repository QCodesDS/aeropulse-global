"""Read dbt Gold Mart serving snapshot (Single Source of Truth shared with Web Dashboard)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
import structlog

logger = structlog.get_logger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL_PAYLOAD = PROJECT_ROOT / "dashboard" / "data" / "dashboard_payload.json"
DEFAULT_REMOTE_PAYLOAD_URL = "https://qcodesds.github.io/aeropulse-global/data/dashboard_payload.json"


def load_gold_payload(
    local_path: Path = DEFAULT_LOCAL_PAYLOAD,
    remote_url: str = DEFAULT_REMOTE_PAYLOAD_URL,
) -> dict[str, Any]:
    """Load Gold serving JSON locally if present, otherwise fetch from live GitHub Pages."""
    if local_path.exists():
        return json.loads(local_path.read_text(encoding="utf-8"))

    logger.info("fetching_remote_gold_payload", url=remote_url)
    with httpx.Client(timeout=15.0) as client:
        resp = client.get(remote_url)
        resp.raise_for_status()
        return resp.json()


def get_zone_snapshot(payload: dict[str, Any], zone_id: str) -> dict[str, Any] | None:
    for item in payload.get("latest", []):
        if item.get("zone_id") == zone_id:
            return item
    return None


def get_zone_running_windows(payload: dict[str, Any], zone_id: str) -> list[dict[str, Any]]:
    return payload.get("running_windows_by_zone", {}).get(zone_id, [])
