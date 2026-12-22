# ADR-006: Multi-Source Geospatial Fusion (WAQI Ground Sensors + Open-Meteo Forecast)

- **Status:** Accepted
- **Context:** Global atmospheric forecast models (Open-Meteo CAMS Global, ~40–45 km spatial resolution, updated every 12h) guarantee 100% spatial coverage and 24–48h forecasts across all 22 HCMC districts, but smooth out hyper-local urban traffic peaks. Conversely, physical street-level sensors (WAQI / OpenAQ) reflect true street-level air quality hourly, but only cover inner-city pockets and occasionally go offline (`aqi: "-"`).

---

## 1. Key Architectural Decisions & Trade-offs

### A. Geospatial Haversine Fusion in `dbt Core` (`mart_hcmc_fused_now`)
- We ingest both sources into the same ACID Apache Iceberg v2 Silver table (`source='open_meteo'` vs `source='waqi' | 'openaq'`), while keeping `fct_aqi_hourly` strictly keyed to the 22 canonical districts in `dim_zone` (preserving referential integrity).
- `mart_hcmc_fused_now` computes the geodesic **Haversine distance (km)** between each district centroid and every active ground station observed within the last 12 hours:
  - **Distance <= 15 km:** Fuses live `us_aqi` & `pm25` from the nearest active ground station (`data_source_type = 'GROUND_SENSOR'`) while retaining `model_pm25` and `model_us_aqi` side-by-side for bias analysis.
  - **Distance > 15 km (e.g., Can Gio, Cu Chi) or WAQI unavailable:** Gracefully falls back to `Open-Meteo CAMS` (`data_source_type = 'SATELLITE_MODEL'`) with zero downtime.

### B. Full Provenance Transparency for Everyday Users
- Both the Web App and Telegram Bot display the exact measurement provenance (`📡 Trạm đo thực địa` with distance in km vs `🛰️ Mô hình khí quyển`), preventing user confusion and building trust.

### C. Offline Ground-Sensor Quarantine
- WAQI stations reporting `aqi: "-"` are preserved as null-metric payloads into our Pydantic Data Contract so they are systematically captured in `quarantine_telemetry_errors` (`sensor_dropout_all_null`) rather than silently discarded.

---

## 2. Common Data Engineer Interview Questions (Ôn nhanh cho phỏng vấn)

1. **"Làm sao bạn kết hợp hai nguồn dữ liệu khác độ phân giải không gian và tần suất cập nhật (Multi-Source Fusion)?"**
   - *Trả lời:* Tách rõ dữ liệu trạm vật lý (`stg_ground_stations`) và dữ liệu mô hình chuẩn hóa theo quận (`fct_aqi_hourly`) trong dbt, dùng công thức khoảng cách **Haversine** chọn trạm thực địa đang sống gần nhất trong bán kính 15 km, tự động fallback về mô hình cho các huyện ngoại thành, và lưu song song cả `model_us_aqi` để theo dõi sai số (*bias audit*).
2. **"Nếu nguồn API trạm cảm biến bên thứ ba bị lỗi hoặc hết hạn token, hệ thống có bị sập web không?"**
   - *Trả lời:* Không — áp dụng mẫu **Graceful Degradation**: collector bắt lỗi an toàn và trả mảng rỗng, `LEFT JOIN` trong `mart_hcmc_fused_now` tự chuyển toàn bộ 22 quận sang `SATELLITE_MODEL`, đảm bảo 100% SLA cho người dùng cuối.
