"""Bilingual (EN / VI) Telegram message builders and inline keyboards."""

from __future__ import annotations

from typing import Any

from ingestion.config import MONITORED_ZONES

AQI_EMOJI = {
    "Good": "🟢",
    "Moderate": "🟡",
    "Unhealthy for Sensitive Groups": "🟠",
    "Unhealthy": "🔴",
    "Very Unhealthy": "🟣",
    "Hazardous": "🟤",
}

ADVICE_VI = {
    "Good": "Không khí trong lành — lý tưởng để chạy bộ & ra ngoài.",
    "Moderate": "Chấp nhận được — có thể tập luyện bình thường.",
    "Unhealthy for Sensitive Groups": "Nhóm nhạy cảm & trẻ nhỏ nên chọn khung giờ sạch hơn.",
    "Unhealthy": "Hạn chế vận động mạnh ngoài trời; nên đeo khẩu trang PM2.5.",
    "Very Unhealthy": "Tránh chạy bộ ngoài trời; đóng cửa sổ & bật lọc không khí.",
    "Hazardous": "Cảnh báo nguy hại: ở trong nhà, tránh hoạt động ngoài trời.",
}

ADVICE_EN = {
    "Good": "Clean air — ideal for running and outdoor activities.",
    "Moderate": "Acceptable air quality for most people.",
    "Unhealthy for Sensitive Groups": "Sensitive runners & kids should pick a cleaner window.",
    "Unhealthy": "Limit prolonged outdoor exertion; wear a PM2.5 mask.",
    "Very Unhealthy": "Avoid outdoor workouts; stay indoors with air filtration.",
    "Hazardous": "Health warning: stay indoors and avoid all outdoor exertion.",
}


def language_keyboard() -> dict[str, Any]:
    return {
        "inline_keyboard": [
            [
                {"text": "🇻🇳 Tiếng Việt", "callback_data": "lang:vi"},
                {"text": "🇬🇧 English", "callback_data": "lang:en"},
            ]
        ]
    }


def zone_selection_keyboard(lang: str = "vi") -> dict[str, Any]:
    rows: list[list[dict[str, str]]] = []
    current_row: list[dict[str, str]] = []
    for z in MONITORED_ZONES:
        label = f"{z.city} · {z.district}" if z.country_code == "VN" else f"🌐 {z.city}"
        current_row.append({"text": label, "callback_data": f"sub:{z.zone_id}"})
        if len(current_row) == 2:
            rows.append(current_row)
            current_row = []
    if current_row:
        rows.append(current_row)
    return {"inline_keyboard": rows}


def feedback_keyboard(delivery_id: int, lang: str = "vi") -> dict[str, Any]:
    if lang == "vi":
        return {
            "inline_keyboard": [
                [
                    {"text": "👍 Hữu ích", "callback_data": f"fb:{delivery_id}:helpful"},
                    {"text": "⚠️ Chưa chuẩn", "callback_data": f"fb:{delivery_id}:inaccurate"},
                    {"text": "⏰ Trễ", "callback_data": f"fb:{delivery_id}:too_late"},
                ]
            ]
        }
    return {
        "inline_keyboard": [
            [
                {"text": "👍 Helpful", "callback_data": f"fb:{delivery_id}:helpful"},
                {"text": "⚠️ Inaccurate", "callback_data": f"fb:{delivery_id}:inaccurate"},
                {"text": "⏰ Too late", "callback_data": f"fb:{delivery_id}:too_late"},
            ]
        ]
    }


def format_welcome(lang: str, dashboard_url: str) -> str:
    if lang == "vi":
        return (
            "🌬️ <b>Chào mừng đến với AeroPulse Global!</b>\n"
            "Bot cảnh báo bụi mịn <b>PM2.5</b> theo quận & gợi ý "
            "<b>khung giờ chạy bộ sạch nhất</b> "
            "(Hà Nội, TP.HCM & 4 thành phố quốc tế).\n\n"
            "• Bấm chọn quận bên dưới để đăng ký nhận cảnh báo tự động.\n"
            "• Gõ /now để xem chỉ số live ngay lập tức.\n"
            "• Gõ /threshold 35 để đổi ngưỡng cảnh báo PM2.5.\n"
            f"• Web Dashboard: {dashboard_url}"
        )
    return (
        "🌬️ <b>Welcome to AeroPulse Global!</b>\n"
        "Hyper-local <b>PM2.5</b> spike alerts &amp; <b>cleanest running window</b> advisor "
        "(Hanoi, HCMC &amp; 4 global cities).\n\n"
        "• Tap a zone below to subscribe to automated alerts.\n"
        "• Send /now for live metrics &amp; top outdoor hours.\n"
        "• Send /threshold 35 to customize your PM2.5 alert trigger.\n"
        f"• Live Dashboard: {dashboard_url}"
    )


def format_live_zone_report(
    snapshot: dict[str, Any],
    windows: list[dict[str, Any]],
    lang: str,
    dashboard_url: str,
    header: str | None = None,
) -> str:
    cat = snapshot.get("aqi_category", "Unknown")
    emoji = AQI_EMOJI.get(cat, "⚪")
    city = snapshot.get("city", "")
    district = snapshot.get("district", "")
    pm25 = snapshot.get("pm25", "-")
    us_aqi = snapshot.get("us_aqi", "-")
    rolling = snapshot.get("pm25_rolling_24h_avg", "-")
    temp = snapshot.get("temperature_c", "-")
    hum = snapshot.get("relative_humidity_pct", "-")
    score = snapshot.get("running_score", "-")

    recommended = [w for w in windows if w.get("window_type") == "RECOMMENDED"][:3]
    avoid = next((w for w in windows if w.get("window_type") == "AVOID_PEAK"), None)

    if lang == "vi":
        title = header or f"{emoji} <b>{city} — {district}</b>"
        advice = ADVICE_VI.get(cat, "")
        lines = [
            title,
            f"• PM2.5: <b>{pm25} µg/m³</b> (TB 24h: {rolling}) | US AQI: <b>{us_aqi}</b> ({cat})",
            f"• Thời tiết: {temp}°C · Độ ẩm {hum}% · Điểm chạy bộ: <b>{score}/100</b>",
            f"• Khuyến nghị: {advice}",
        ]
        if recommended:
            lines.append("\n🏃 <b>Khung giờ sạch nhất 24h tới:</b>")
            for idx, w in enumerate(recommended, start=1):
                lines.append(
                    f"  {idx}. <code>{w['local_window_label']}</code> — "
                    f"PM2.5 {w['pm25']} · {w['temperature_c']}°C · "
                    f"Điểm <b>{w['running_score']}/100</b>"
                )
        if avoid:
            lines.append(
                f"\n⚠️ <b>Giờ nên tránh:</b> <code>{avoid['local_window_label']}</code> "
                f"(PM2.5 {avoid['pm25']} µg/m³, AQI {avoid['us_aqi']})"
            )
        lines.append(f"\n📊 Dashboard: {dashboard_url}")
        return "\n".join(lines)

    title = header or f"{emoji} <b>{city} — {district}</b>"
    advice = ADVICE_EN.get(cat, "")
    lines = [
        title,
        f"• PM2.5: <b>{pm25} µg/m³</b> (24h avg: {rolling}) | US AQI: <b>{us_aqi}</b> ({cat})",
        f"• Weather: {temp}°C · Humidity {hum}% · Outdoor Score: <b>{score}/100</b>",
        f"• Advice: {advice}",
    ]
    if recommended:
        lines.append("\n🏃 <b>Cleanest outdoor windows (next 24h):</b>")
        for idx, w in enumerate(recommended, start=1):
            lines.append(
                f"  {idx}. <code>{w['local_window_label']}</code> — "
                f"PM2.5 {w['pm25']} · {w['temperature_c']}°C · "
                f"Score <b>{w['running_score']}/100</b>"
            )
    if avoid:
        lines.append(
            f"\n⚠️ <b>Peak hour to avoid:</b> <code>{avoid['local_window_label']}</code> "
            f"(PM2.5 {avoid['pm25']} µg/m³, AQI {avoid['us_aqi']})"
        )
    lines.append(f"\n📊 Live Dashboard: {dashboard_url}")
    return "\n".join(lines)
