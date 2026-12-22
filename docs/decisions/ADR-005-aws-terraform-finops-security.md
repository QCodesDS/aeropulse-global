# ADR-005: AWS Terraform IaC, Least-Privilege Security & FinOps Cost Guardrails

- **Status:** Accepted (Sprint 4)
- **Context:** Cloud cost overruns and misconfigured public S3 buckets are the top two operational risks in cloud data engineering (57% of data teams report surging warehouse/compute bills). Our AWS infrastructure must be reproducible via IaC, secure by default, and mathematically bounded under 5 USD/month.

---

## 1. Key Decisions & Trade-offs

### A. CloudFront Origin Access Control (OAC) vs Direct Public S3 Bucket
- **Problem:** Making an S3 bucket public exposes security risks and incurs **0.09 USD/GB** direct internet egress charges.
- **Solution:** Keep `aws_s3_bucket.serving` completely private (`aws_s3_bucket_public_access_block` all `true`) and serve Gold Parquet & Dashboard files exclusively through **CloudFront OAC** (`AWS:SourceArn` bucket policy condition). CloudFront includes **1 TB/month Always Free data transfer out**, cutting serving egress cost to **0 USD**.

### B. Hard FinOps Cost Guardrails in Terraform (Preventing Surprise Bills)
1. **Athena Scan Cutoff (`bytes_scanned_cutoff_per_query = 1 GiB`):** Automatically cancels any accidental `SELECT *` full-table scan before it costs more than fractions of a cent.
2. **S3 Lifecycle Rules:** Auto-expires raw Bronze payloads after `90` days, Athena query outputs after `7` days, and incomplete multipart uploads after `7` days.
3. **Avoids 24/7 EC2 Public IPv4 Charges (~3.65 USD/mo per IPv4):** Uses **AWS Lambda ARM64 (Graviton2)** Function URL (Always Free 1M req/month) + **GitHub Actions** for scheduled runs rather than leaving an idle EC2 instance running 24/7.
4. **AWS Budgets Dual Notifications:** Alerts via email at **40% actual (2 USD)** and **100% forecasted (5 USD)**.

### C. Least-Privilege IAM (Zero Wildcards)
- `aws_iam_policy.pipeline_least_privilege` grants access strictly to the 2 AeroPulse S3 buckets, the `aeropulse` Glue database/tables, and the `aeropulse` Athena workgroup — never `AdministratorAccess` or `s3:*`.

---

## 2. Common AWS Data Engineer Interview Questions (Ôn nhanh cho phỏng vấn)

1. **"Làm thế nào để giảm chi phí băng thông (egress) khi phục vụ file Parquet/Dashboard từ AWS S3?"**
   - *Trả lời:* Không mở public trực tiếp S3 (tốn 0.09 USD/GB egress). Giữ S3 private hoàn toàn và đặt **AWS CloudFront với Origin Access Control (OAC)** phía trước — vừa tận dụng gói *Always Free 1 TB/tháng* của CloudFront, vừa tăng tốc tải toàn cầu qua edge cache và đảm bảo bảo mật bằng điều kiện `AWS:SourceArn`.
2. **"Làm sao ngăn một câu SQL lỗi trên AWS Athena làm cháy ngân sách công ty?"**
   - *Trả lời:* Áp dụng 3 lớp phòng thủ: (1) Partitioning & cột nén Parquet/Apache Iceberg để cắt giảm dữ liệu quét, (2) Cấu hình `bytes_scanned_cutoff_per_query` + `enforce_workgroup_configuration = true` trong **Athena Workgroup** bằng Terraform, và (3) Thiết lập **AWS Budgets** cảnh báo sớm ở ngưỡng 40% thực tế & 100% dự báo.
3. **"Tại sao lại chọn AWS Lambda `arm64` (Graviton2) cho Telegram Webhook thay vì chạy trên EC2?"**
   - *Trả lời:* Bot Telegram có lưu lượng rải rác (event-driven). Chạy EC2 24/7 tốn phí máy + phí ẩn **Public IPv4 (3.65 USD/tháng)** dù không có request nào. Chuyển sang **Lambda ARM64 Function URL** nằm gọn trong gói *Always Free* (1 triệu request/tháng), hiệu năng tốt hơn ~20% trên giá và 0 USD khi nhàn rỗi.
