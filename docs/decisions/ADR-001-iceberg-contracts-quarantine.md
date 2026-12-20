# ADR-001: Apache Iceberg v2, Pydantic Data Contracts & Quarantine Pattern

- **Status:** Accepted (Sprint 1)
- **Context:** Urban air-quality APIs and ground sensors frequently produce corrupted payloads (negative PM2.5, particle-physics violations where PM2.5 > PM10, sensor dropouts, or single-station spikes) and overlapping hourly windows across retries.

---

## 1. Key Architectural Decisions & Trade-offs

### A. Why Apache Iceberg v2 instead of plain Parquet files?
- **Plain Parquet problem:** Overwriting folders is not ACID-safe (readers can see half-written files), schema evolution breaks downstream queries, and there is no snapshot history for rollback/audit.
- **Iceberg advantage:** Atomic snapshots (ACID), safe schema evolution, hidden partitioning (`observed_date`, `country_code`) with **partition pruning** (we only scan touched dates during idempotent dedup), and zero vendor lock-in (same table works with DuckDB, PySpark, Trino, and AWS Athena).
- **FinOps trade-off:** Small frequent appends create many small Parquet files ("small file problem") → we will schedule periodic **compaction** in Airflow (Sprint 3).

### B. Why Deterministic `record_id` Idempotency instead of blindly appending?
- **Problem:** Network retries or overlapping API windows (`past_days=1`) would duplicate hourly rows in Silver and inflate downstream averages/alerts.
- **Solution:** Compute `record_id = SHA256(source | zone_id | observed_at_utc)[:32]` and check existing `record_id` keys only inside affected `observed_date` partitions before appending. Re-running the pipeline N times always yields **0 duplicate rows**.

### C. Why a Quarantine (Dead-Letter) Table instead of dropping bad rows or crashing the DAG?
- **Crashing the whole pipeline** on 1 faulty sensor blocks clean data for 9 other healthy zones (violating Freshness SLA).
- **Silently dropping bad rows** destroys auditability and hides failing upstream sensors.
- **Quarantine pattern:** Every record failing Pydantic schema/range checks, particle physics invariants (`PM2.5 <= PM10 * 1.15 + 5`), or **same-city spatial cross-checks** (single district spiking > 3x sibling median & > +100 µg/m³) is routed to `aeropulse.quarantine_telemetry_errors` with `failure_reason` and raw JSON for root-cause debugging and Station SLA metrics.

---

## 2. Common Data Engineer Interview Questions (Ôn nhanh cho phỏng vấn)

1. **"Làm sao đảm bảo pipeline của bạn idempotent (chạy lại không bị trùng dữ liệu)?"**
   - *Trả lời từ project:* Dùng natural key `SHA256(source | zone_id | observed_at_utc)` + partition pruning trên bảng Iceberg (`row_filter=In("observed_date", touched_dates)`) để chỉ append các bản ghi chưa tồn tại; hoặc dùng `MERGE INTO` khi chuyển sang Spark/Athena.
2. **"Khi một nguồn API/cảm biến bắn dữ liệu bẩn (ví dụ PM2.5 = -40 hoặc spike 999), bạn xử lý thế nào?"**
   - *Trả lời từ project:* Áp dụng phòng thủ 3 lớp: (1) Lưu nguyên bản vào **Bronze** để có thể replay, (2) Kiểm tra **Data Contract (Pydantic)** + bất biến vật lý (`PM2.5 <= PM10`) + so sánh không gian cùng thành phố (**Spatial Cross-Check**), (3) Đẩy bản ghi lỗi sang bảng **Quarantine** kèm mã lỗi thay vì làm sập toàn bộ pipeline hay để rác trôi xuống tầng Gold/User.
3. **"Tại sao bạn dùng MinIO/Local SQLite Catalog lúc dev nhưng vẫn bảo đạt chuẩn AWS?"**
   - *Trả lời từ project:* Vì PyIceberg tách biệt logic nghiệp vụ với storage catalog qua config (`STORAGE_MODE=local | minio | aws`). Code ingest & bảng Iceberg giữ nguyên 100%, chỉ đổi biến môi trường khi chuyển sang **AWS S3 + AWS Glue Data Catalog** (tư duy *Local-First & FinOps*).
