# ADR-003: OLTP Schema Design, Idempotent Alert Delivery & Serverless Bot Architecture

- **Status:** Accepted (Sprint 2C)
- **Context:** Serving real daily users via Telegram introduces transactional state (`users`, `alert_subscriptions`, `alert_deliveries`, `user_feedback`, `user_events`) and reliability risks (duplicate alerts on job retries, alert fatigue during prolonged smog episodes, and 24/7 hosting costs).

---

## 1. Key Decisions & Trade-offs

### A. Database-Backed Idempotency Keys (`at-most-once` Alert Delivery)
- **Problem:** GitHub Actions or AWS Lambda retries could evaluate the same hourly PM2.5 spike twice and spam subscribers with duplicate messages.
- **Solution:** `alert_deliveries` enforces a `UNIQUE` constraint on deterministic `idempotency_key`:
  - Morning digest: `digest|{user_id}|{zone_id}|{local_date}`
  - Spike alert: `spike|{user_id}|{zone_id}|{observed_hour_utc}`
- Combined with `INSERT ... ON CONFLICT (idempotency_key) DO NOTHING` (PostgreSQL) / `INSERT OR IGNORE` (SQLite) + a **3-hour per-zone cooldown**, alerts are strictly deduplicated even under concurrent retries.

### B. CDC-Ready OLTP Schema (`wal_level=logical` + `REPLICA IDENTITY FULL`)
- All 5 OLTP tables inside schema `app` are designed from Day 1 for **Sprint 3 Debezium CDC** (`ALTER TABLE ... REPLICA IDENTITY FULL`), ensuring `UPDATE` (threshold edits, language changes, `/stop` churn) and `DELETE` events emit complete before/after payloads into Redpanda/Kafka.
- Adding an append-only `app.user_events` funnel table (`bot_started` → `zone_subscribed` → `alert_sent` → `feedback_submitted`) enables genuine **Product Analytics (DAU/MAU, Activation Funnel, D7/D30 Retention, Alert Precision CTR)** on real users.

### C. Dual-Mode Serverless Serving (0 USD)
- `handle_update()` is decoupled from transport: the exact same business logic powers **local long-polling** (`bot/telegram_bot.py`) and **AWS Lambda Function URL webhooks** (`bot/lambda_handler.py` with `X-Telegram-Bot-Api-Secret-Token` validation).
- Reading the dbt Gold serving JSON (`dashboard_payload.json`) keeps Web Dashboard and Telegram Bot 100% consistent while eliminating cold-start DuckDB/Iceberg overhead inside AWS Lambda.

---

## 2. Common Data Engineer Interview Questions (Ôn nhanh cho phỏng vấn)

1. **"Làm sao chống gửi trùng thông báo (duplicate alerts) nếu cron job hoặc consumer chạy lại?"**
   - *Trả lời:* Dùng `idempotency_key` mang tính xác định (deterministic theo `user_id + zone_id + time_bucket`) kết hợp ràng buộc `UNIQUE` và `ON CONFLICT DO NOTHING` ở tầng database trước khi gọi API gửi tin, cộng thêm cửa sổ cooldown 3 giờ tránh spam người dùng khi ô nhiễm kéo dài nhiều giờ liên tiếp.
2. **"Tại sao phải bật `REPLICA IDENTITY FULL` trên các bảng PostgreSQL OLTP?"**
   - *Trả lời:* Mặc định PostgreSQL chỉ ghi khóa chính vào WAL khi `UPDATE/DELETE`. Bật `REPLICA IDENTITY FULL` giúp **Debezium CDC** phát ra đầy đủ ảnh trước (`before`) và sau (`after`) của toàn bộ cột — cực kỳ cần thiết khi theo dõi thay đổi ngưỡng cảnh báo (`pm25_threshold`) hoặc trạng thái rời bỏ (`is_active: true -> false`).
