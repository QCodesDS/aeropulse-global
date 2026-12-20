# ADR-002: dbt Core + DuckDB Gold Layer & 0-Cost Static Serving Architecture

- **Status:** Accepted (Sprint 2A & 2B)
- **Context:** Downstream consumers (Web Dashboard & Telegram Alert Bot) need consistent business metrics (EPA AQI category, 24h rolling PM2.5, best outdoor running windows, and Zone Quality SLA) without duplicating SQL/business logic in frontend or bot code.

---

## 1. Key Decisions & Trade-offs

### A. Single Source of Truth via Kimball Star Schema (`dbt Core`)
- Rather than computing AQI health categories, rolling averages, or running scores inside the Web UI or Telegram Bot, all business logic lives in version-controlled SQL under `transform/models/marts/`:
  - `dim_zone` (backed by `dbt snapshot` **SCD Type 2** `snap_dim_zone` tracking zone reliability tier & SLA transitions over time).
  - `fct_aqi_hourly` (core fact table with SQL Window Functions: 24h rolling PM2.5 average & hour-over-hour delta).
  - `mart_best_running_windows` (actionable consumer mart ranking Top 3 cleanest daytime hours + worst pollution peak per zone).
  - `mart_zone_quality_sla` (observability mart joining Silver clean counts with Quarantine rejection counts).

### B. PyIceberg-to-DuckDB Catalog Bridge
- Instead of pointing DuckDB directly at raw Parquet folders (which risks reading uncommitted files or breaking on Windows path URIs), `lakehouse/build_gold.py` reads the **exact ACID Iceberg snapshot** via PyIceberg's catalog API (`scan().to_arrow()`).
- This guarantees the exact same `dbt` project works identically across `STORAGE_MODE=local`, `minio`, and `aws` (AWS S3 + Glue Catalog).

### C. Zero-Cost Serving (FinOps) via GitHub Pages + Static Marts
- Running a live backend API + analytical warehouse server 24/7 typically costs 15–50 USD/month.
- Since urban air quality refreshes hourly, exporting pre-aggregated Gold Parquet + compact JSON (`<100 KB`) on a scheduled GitHub Actions workflow and hosting on **GitHub Pages** delivers sub-100ms page loads for thousands of concurrent users at **0 USD/month forever**.

---

## 2. Common Interview Questions (Ôn nhanh cho phỏng vấn)

1. **"Vì sao dùng `dbt snapshot` (SCD Type 2) cho `dim_zone`?"**
   - *Trả lời:* Để giữ nguyên lịch sử thay đổi chất lượng/SLA của từng trạm/khu vực theo thời gian (`dbt_valid_from`, `dbt_valid_to`). Nếu tháng trước 1 trạm ở trạng thái `DEGRADED` nhưng tháng này đã sửa thành `EXCELLENT`, đội phân tích vẫn truy vấn chính xác lịch sử độ tin cậy tại đúng thời điểm sự cố xảy ra.
2. **"Tại sao lại tách tầng Gold ra dùng chung cho cả Web Dashboard và Telegram Bot?"**
   - *Trả lời:* Áp dụng nguyên lý *Single Source of Truth* (Semantic Consistency). Mọi logic tính `running_score`, phân loại EPA AQI và `quality_pass_rate_pct` được test tự động qua `dbt test` (unique, not_null, referential integrity, custom SQL invariants) trước khi xuất bản, đảm bảo Web và Bot không bao giờ hiển thị lệch số nhau.
