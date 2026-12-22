variable "project_name" {
  description = "Project prefix used for naming AWS resources."
  type        = string
  default     = "aeropulse-global"
}

variable "environment" {
  description = "Deployment environment (dev, prod)."
  type        = string
  default     = "prod"
}

variable "aws_region" {
  description = "Primary AWS region (ap-southeast-1 Singapore gives lowest latency for Vietnam)."
  type        = string
  default     = "ap-southeast-1"
}

variable "bucket_suffix" {
  description = "Globally unique suffix appended to S3 bucket names (e.g. your GitHub username)."
  type        = string
  default     = "qcodesds"
}

variable "bronze_retention_days" {
  description = "Days before raw Bronze payloads auto-expire via S3 Lifecycle (FinOps)."
  type        = number
  default     = 90
}

variable "athena_scan_limit_bytes" {
  description = "Hard per-query Athena data scan cutoff in bytes (default: 1 GiB) to prevent bill spikes."
  type        = number
  default     = 1073741824
}

variable "monthly_budget_limit_usd" {
  description = "Monthly AWS Budgets ceiling in USD."
  type        = string
  default     = "5"
}

variable "alert_email" {
  description = "Email address receiving AWS Budgets cost alerts (40% actual & 100% forecasted)."
  type        = string
  default     = "finops-alerts@example.com"
}

variable "enable_lambda_webhook" {
  description = "Provision optional AWS Lambda Graviton2 Function URL for 24/7 Telegram webhook."
  type        = bool
  default     = false
}

variable "telegram_bot_token" {
  description = "Telegram BotFather token (set via TF_VAR_telegram_bot_token, never commit)."
  type        = string
  default     = ""
  sensitive   = true
}

variable "telegram_webhook_secret" {
  description = "Optional shared secret validated against X-Telegram-Bot-Api-Secret-Token header."
  type        = string
  default     = ""
  sensitive   = true
}

variable "database_url" {
  description = "PostgreSQL connection string (Neon Free Tier or RDS) for Lambda OLTP persistence."
  type        = string
  default     = ""
  sensitive   = true
}
