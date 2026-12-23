"""Human-friendly bilingual (VI / EN) Telegram message builders & button-driven keyboards."""

from __future__ import annotations

from typing import Any

from ingestion.config import MONITORED_ZONES, SUB_REGIONS

AQI_EMOJI = {
    "Good": "🟢",
    "Moderate": "🟡",
    "Unhealthy for Sensitive Groups": "🟠",
    "Unhealthy": "🔴",
    "Very Unhealthy": "🟣",
    "Hazardous": "🟤",
}

CATEGORY_VI = {
    "Good": "Trong lành",
    "Moderate": "Trung bình",
    "Unhealthy for Sensitive Groups": "Hơi bụi (nhóm nhạy cảm)",
    "Unhealthy": "Ô nhiễm",
    "Very Unhealthy": "Rất ô nhiễm",
    "Hazardous": "Nguy hại",
    "Unknown": "Đang cập nhật",
}

ADVICE_VI = {
    "Good": "Không khí trong lành — rất lý tưởng để chạy bộ, đi dạo & cho bé ra công viên.",
    "Moderate": "Sinh hoạt bình thường; trẻ nhỏ & người nhạy cảm nên tránh vận động mạnh lâu.",
    "Unhealthy for Sensitive Groups": "Hơi bụi — trẻ nhỏ & người dễ dị ứng nên chọn giờ sạch hơn.",
    "Unhealthy": "Đang ô nhiễm — hạn chế chạy ngoài trời, nên đeo khẩu trang lọc bụi mịn.",
    "Very Unhealthy": "Ô nhiễm cao — nên tập trong nhà, đóng cửa sổ & bật máy lọc không khí.",
    "Hazardous": "Cảnh báo nguy hại: hạn chế tối đa ra ngoài hôm nay.",
}

ADVICE_EN = {
    "Good": "Clean, fresh air — ideal for running and outdoor family time.",
    "Moderate": "Acceptable air quality for most people; pick a clean hour for intense runs.",
    "Unhealthy for Sensitive Groups": "Slightly dusty — kids & sensitive runners should go light.",
    "Unhealthy": "Polluted — limit prolonged outdoor workouts and wear a PM2.5 mask.",
    "Very Unhealthy": "Heavy pollution — exercise indoors with air filtration.",
    "Hazardous": "Health warning: stay indoors and avoid outdoor physical exertion.",
}

AREA_LABELS_VI = {
    "Central": "🏙️ Trung tâm (7)",
    "East": "🌅 Khu Đông · Thủ Đức (1)",
    "South": "🌊 Khu Nam (3)",
    "West": "🌇 Khu Tây (5)",
    "North": "🧭 Khu Bắc (3)",
    "Suburban": "🌿 Ngoại thành (3)",
}

AREA_LABELS_EN = {
    "Central": "🏙️ Central (7)",
    "East": "🌅 East · Thu Duc (1)",
    "South": "🌊 South (3)",
    "West": "🌇 West (5)",
    "North": "🧭 North (3)",
    "Suburban": "🌿 Suburban (3)",
}

AREA_NAME_VI = {
    "Central": "Khu Trung tâm",
    "East": "Khu Đông",
    "South": "Khu Nam",
    "West": "Khu Tây",
    "North": "Khu Bắc",
    "Suburban": "Ngoại thành",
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


def main_menu_keyboard(lang: str = "vi") -> dict[str, Any]:
    """Quick 1-tap buttons so everyday users never need to type slash commands."""
    if lang == "vi":
        return {
            "inline_keyboard": [
                [
                    {"text": "🌬️ Xem không khí ngay", "callback_data": "act:now"},
                    {"text": "📍 Đổi quận/huyện", "callback_data": "act:areas"},
                ],
                [
                    {"text": "🔔 Cài mức nhắc nhở", "callback_data": "act:threshold"},
                    {"text": "⏸️ Tạm tắt nhắc", "callback_data": "act:stop"},
                ],
            ]
        }
    return {
        "inline_keyboard": [
            [
                {"text": "🌬️ Check Air Now", "callback_data": "act:now"},
                {"text": "📍 Change District", "callback_data": "act:areas"},
            ],
            [
                {"text": "🔔 Alert Sensitivity", "callback_data": "act:threshold"},
                {"text": "⏸️ Pause Alerts", "callback_data": "act:stop"},
            ],
        ]
    }


def threshold_preset_keyboard(lang: str = "vi") -> dict[str, Any]:
    """3 plain-language health presets replacing cryptic numeric PM2.5 thresholds."""
    if lang == "vi":
        return {
            "inline_keyboard": [
                [{"text": "👶 Trẻ nhỏ / Dễ dị ứng (nhắc sớm >25)", "callback_data": "thr:25"}],
                [{"text": "🏃 Chạy bộ / Phổ thông (khuyên dùng >35)", "callback_data": "thr:35"}],
                [{"text": "😷 Chỉ nhắc khi ô nhiễm nặng (>55)", "callback_data": "thr:55"}],
            ]
        }
    return {
        "inline_keyboard": [
            [{"text": "👶 Kids / Sensitive (early alert >25)", "callback_data": "thr:25"}],
            [{"text": "🏃 Runners / Everyday (recommended >35)", "callback_data": "thr:35"}],
            [{"text": "😷 Heavy pollution only (>55)", "callback_data": "thr:55"}],
        ]
    }


def area_selection_keyboard(lang: str = "vi") -> dict[str, Any]:
    """Step 1 keyboard: pick one of Ho Chi Minh City's 6 sub-regions."""
    labels = AREA_LABELS_VI if lang == "vi" else AREA_LABELS_EN
    rows: list[list[dict[str, str]]] = []
    current_row: list[dict[str, str]] = []
    for area in SUB_REGIONS:
        current_row.append({"text": labels[area], "callback_data": f"area:{area}"})
        if len(current_row) == 2:
            rows.append(current_row)
            current_row = []
    if current_row:
        rows.append(current_row)
    return {"inline_keyboard": rows}


def zone_selection_keyboard(lang: str = "vi", sub_region: str | None = None) -> dict[str, Any]:
    """Step 2 keyboard: pick a district inside the chosen HCMC sub-region (with Back button)."""
    zones = [z for z in MONITORED_ZONES if sub_region is None or z.sub_region == sub_region]
    rows: list[list[dict[str, str]]] = []
    current_row: list[dict[str, str]] = []
    for z in zones:
        label = z.district_vi if lang == "vi" else z.district
        current_row.append({"text": label, "callback_data": f"sub:{z.zone_id}"})
        if len(current_row) == 2:
            rows.append(current_row)
            current_row = []
    if current_row:
        rows.append(current_row)
    if sub_region is not None:
        back_txt = "⬅️ Chọn khu vực khác" if lang == "vi" else "⬅️ Back to areas"
        rows.append([{"text": back_txt, "callback_data": "area:back"}])
    return {"inline_keyboard": rows}


def feedback_keyboard(delivery_id: int, lang: str = "vi") -> dict[str, Any]:
    if lang == "vi":
        return {
            "inline_keyboard": [
                [
                    {"text": "👍 Rất hữu ích", "callback_data": f"fb:{delivery_id}:helpful"},
                    {
                        "text": "🤔 Chưa sát thực tế",
                        "callback_data": f"fb:{delivery_id}:inaccurate",
                    },
                    {"text": "⏰ Báo hơi trễ", "callback_data": f"fb:{delivery_id}:too_late"},
                ]
            ]
        }
    return {
        "inline_keyboard": [
            [
                {"text": "👍 Helpful", "callback_data": f"fb:{delivery_id}:helpful"},
                {"text": "🤔 Inaccurate", "callback_data": f"fb:{delivery_id}:inaccurate"},
                {"text": "⏰ Too late", "callback_data": f"fb:{delivery_id}:too_late"},
            ]
        ]
    }


def format_welcome(lang: str, dashboard_url: str) -> str:
    if lang == "vi":
        return (
            "🌬️ <b>Chào mừng bạn đến với Không Khí TP.HCM!</b>\n"
            "Mình giúp bạn theo dõi <b>bụi mịn theo từng quận/huyện TP.HCM</b>, gợi ý "
            "<b>giờ đẹp nhất để chạy bộ hoặc cho bé ra ngoài</b>, và nhắc tự động khi bụi tăng.\n\n"
            "👇 Chạm chọn <b>khu vực bạn đang sống</b> bên dưới để bắt đầu nhé!\n"
            f"🌐 Xem biểu đồ chi tiết: {dashboard_url}"
        )
    return (
        "🌬️ <b>Welcome to AeroPulse Ho Chi Minh City!</b>\n"
        "Get instant <b>fine-dust updates for all 22 HCMC districts</b>, top outdoor hours "
        "for running or family time, and automatic spike alerts.\n\n"
        "👇 Tap <b>your area</b> below to get started!\n"
        f"🌐 Live Dashboard: {dashboard_url}"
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
    district = (
        snapshot.get("district_vi") or snapshot.get("district", "")
        if lang == "vi"
        else snapshot.get("district", "")
    )
    pm25 = snapshot.get("pm25", "-")
    us_aqi = snapshot.get("us_aqi", "-")
    temp = snapshot.get("temperature_c", "-")
    rain_mm = float(snapshot.get("precipitation_mm") or 0.0)
    src_type = snapshot.get("data_source_type", "SATELLITE_MODEL")
    src_name = snapshot.get("source_station_name", "Open-Meteo CAMS")
    src_dist = snapshot.get("source_distance_km")
    stations_used = int(snapshot.get("stations_used_count") or 0)

    recommended = [w for w in windows if w.get("window_type") == "RECOMMENDED"][:2]
    avoid = next((w for w in windows if w.get("window_type") == "AVOID_PEAK"), None)

    if lang == "vi":
        cat_vi = CATEGORY_VI.get(cat, cat)
        rain_txt = f"Có mưa ({rain_mm:.1f}mm)" if rain_mm > 0.2 else "Khô ráo"
        if src_type == "GROUND_SENSOR" and stations_used >= 2:
            src_line = (
                f"• Nguồn: 📡 Gộp {stations_used} trạm đo quanh khu vực "
                f"(gần nhất: {src_name}, {src_dist} km)"
            )
        elif src_type == "GROUND_SENSOR":
            src_line = f"• Nguồn: 📡 Trạm đo thực địa ({src_name}, cách {src_dist} km)"
        else:
            src_line = "• Nguồn: 🛰️ Vệ tinh ECMWF CAMS (chưa có trạm mặt đất trong 15 km)"
        title = header or f"{emoji} <b>TP.HCM — {district}</b>"
        advice = ADVICE_VI.get(cat, "")
        lines = [
            title,
            f"• Không khí: <b>{cat_vi}</b> (Bụi mịn PM2.5: <b>{pm25}</b> · AQI {us_aqi})",
            f"• Thời tiết: {temp}°C · {rain_txt}",
            src_line,
            f"👉 <i>{advice}</i>",
        ]
        if recommended:
            lines.append("\n🏃 <b>Giờ đẹp nhất để ra ngoài / chạy bộ (24h tới):</b>")
            for idx, w in enumerate(recommended, start=1):
                w_cat = CATEGORY_VI.get(w.get("aqi_category", ""), "")
                lines.append(
                    f"  {idx}. <b>{w['local_window_label']}</b> — "
                    f"{w_cat} (PM2.5 {w['pm25']}) · {w['temperature_c']}°C"
                )
        if avoid:
            lines.append(
                f"\n⚠️ <b>Bụi cao nhất:</b> {avoid['local_window_label']} "
                f"(PM2.5 {avoid['pm25']}) — Nên hạn chế ra ngoài."
            )
        lines.append(f"\n🌐 Xem đầy đủ 22 quận: {dashboard_url}")
        return "\n".join(lines)

    rain_txt = f"Rain ({rain_mm:.1f}mm)" if rain_mm > 0.2 else "Dry"
    if src_type == "GROUND_SENSOR" and stations_used >= 2:
        src_line = (
            f"• Source: 📡 IDW blend of {stations_used} nearby sensors "
            f"(closest: {src_name}, {src_dist} km)"
        )
    elif src_type == "GROUND_SENSOR":
        src_line = f"• Source: 📡 Ground sensor ({src_name}, {src_dist} km away)"
    else:
        src_line = "• Source: 🛰️ ECMWF CAMS satellite (no ground station within 15 km)"
    title = header or f"{emoji} <b>Ho Chi Minh City — {district}</b>"
    advice = ADVICE_EN.get(cat, "")
    lines = [
        title,
        f"• Air quality: <b>{cat}</b> (PM2.5: <b>{pm25}</b> · AQI {us_aqi})",
        f"• Weather: {temp}°C · {rain_txt}",
        src_line,
        f"👉 <i>{advice}</i>",
    ]
    if recommended:
        lines.append("\n🏃 <b>Cleanest outdoor hours (next 24h):</b>")
        for idx, w in enumerate(recommended, start=1):
            lines.append(
                f"  {idx}. <b>{w['local_window_label']}</b> — "
                f"PM2.5 {w['pm25']} · {w['temperature_c']}°C"
            )
    if avoid:
        lines.append(
            f"\n⚠️ <b>Highest dust:</b> {avoid['local_window_label']} "
            f"(PM2.5 {avoid['pm25']}) — Best to limit outdoor workouts."
        )
    lines.append(f"\n🌐 Full 22-district dashboard: {dashboard_url}")
    return "\n".join(lines)
