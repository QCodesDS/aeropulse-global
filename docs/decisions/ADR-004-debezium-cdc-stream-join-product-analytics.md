# ADR-004: Debezium PostgreSQL CDC, Stream-Table Join & Product Analytics Marts

- **Status:** Accepted (Sprint 3)
- **Context:** Product-led tech companies (E-commerce, Ride-hailing, Fintech) expect Data Engineers to master two pillars beyond batch ETL: (1) Real-time OLTP-to-Stream Change Data Capture (**Debezium CDC** + **Stream-Table Joins**) and (2) **Product Analytics Modeling** (Activation Funnels, Retention Cohorts, Feedback Precision/CTR).

---

## 1. Key Architectural Decisions & Trade-offs

### A. PostgreSQL Logical Replication (`pgoutput`) → Debezium → Redpanda
- **Why WAL-based CDC instead of polling Postgres (`SELECT * WHERE updated_at > ...`)?**
  - Polling misses hard `DELETE` operations, adds read load on OLTP primary databases, and struggles with clock skew or missed intermediate `UPDATE` transitions.
  - Debezium reads PostgreSQL's Write-Ahead Log (`wal_level=logical`, `REPLICA IDENTITY FULL`) asynchronously with near-zero OLTP overhead and captures every `c` (create), `u` (update), `d` (delete), `r` (initial snapshot), plus Kafka compaction tombstones (`value=None`).

### B. Stateful KTable Stream-Table Join + Event-Time Watermark
- Joining a live sensor stream against PostgreSQL on every incoming reading creates an N+1 database bottleneck.
- Maintaining a compacted **KTable** (`SubscriptionKTable`) fed by Debezium CDC enables **O(1) in-memory join latency** per zone, immediately reflects threshold edits (`/threshold 25`) and pauses (`/stop`), and guards against stale out-of-order frames via an **event-time watermark** (`max_lateness_minutes=90`).

### C. Product Analytics Marts on Real OLTP Events (`dbt Core`)
- Rather than fabricating fake e-commerce CSVs, we model **3 real Product Analytics Gold Marts** directly from our Telegram Bot's OLTP tables:
  1. `mart_product_funnel` (`LAG()` / `FIRST_VALUE()` SQL window functions computing step-to-step & overall activation conversion).
  2. `mart_user_retention_cohort` (Day-1, Day-3, Day-7 retention cohorts by signup date).
  3. `mart_alert_precision` (Feedback CTR & Helpful Precision % across `morning_digest` vs `spike_alert`).

---

## 2. Common Data Engineer Interview Questions (Ôn nhanh cho phỏng vấn)

1. **"Sự khác biệt giữa Kafka `DELETE` event của Debezium và Tombstone record là gì?"**
   - *Trả lời:* Khi một dòng bị `DELETE` trong Postgres, Debezium bắn ra **2 message**: (1) event có `op: "d"` chứa dữ liệu cũ trong `before` để downstream audit/archive, và (2) một **Tombstone record** có `key = primary_key`, `value = null` để báo **Kafka Log Compaction** xóa hẳn key đó khỏi compacted topic sau thời gian giữ lại, tránh rò rỉ bộ nhớ KTable.
2. **"Khi stream dữ liệu đến trễ (late-arriving / out-of-order events), bạn xử lý thế nào?"**
   - *Trả lời:* Dùng **Event-Time Watermark** (`max_seen_event_time - allowed_lateness`) thay vì processing time. Nếu event nằm trong ngưỡng trễ cho phép thì vẫn xử lý bình thường; nếu vượt quá watermark thì drop/đẩy sang DLQ và ghi nhận vào metric `late_events_dropped` để tránh kích hoạt cảnh báo sai thời điểm.
3. **"Trong SQL, làm sao viết câu query tính Retention Cohort (D1/D7) và Activation Funnel?"**
   - *Trả lời:* Với Funnel: dùng CTE gom `COUNT(DISTINCT user_id)` theo từng stage rồi dùng Window Function `LAG()` và `FIRST_VALUE()` tính conversion theo bước và tổng thể. Với Retention Cohort: gán mỗi user vào `cohort_date = CAST(users.created_at AS DATE)`, tính `day_offset = DATEDIFF('day', cohort_date, event_date)` rồi `COUNT(DISTINCT CASE WHEN day_offset >= 7 THEN user_id END) / cohort_size`.
