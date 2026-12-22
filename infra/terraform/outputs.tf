output "lakehouse_bucket_name" {
  description = "Private S3 bucket storing Apache Iceberg Bronze, Silver, and Quarantine layers."
  value       = aws_s3_bucket.lakehouse.bucket
}

output "serving_bucket_name" {
  description = "Private S3 bucket holding Gold Parquet & Dashboard assets fronted by CloudFront OAC."
  value       = aws_s3_bucket.serving.bucket
}

output "cloudfront_dashboard_url" {
  description = "0-egress CloudFront HTTPS URL serving Gold Parquet & Dashboard."
  value       = "https://${aws_cloudfront_distribution.serving_cdn.domain_name}/"
}

output "glue_catalog_database" {
  description = "AWS Glue Data Catalog database name for PyIceberg (STORAGE_MODE=aws)."
  value       = aws_glue_catalog_database.aeropulse.name
}

output "athena_workgroup_name" {
  description = "Cost-guarded AWS Athena workgroup (1 GiB per-query cutoff)."
  value       = aws_athena_workgroup.aeropulse.name
}

output "pipeline_iam_role_arn" {
  description = "Least-privilege IAM role ARN for AeroPulse ingestion & dbt jobs."
  value       = aws_iam_role.pipeline_runner.arn
}

output "telegram_lambda_webhook_url" {
  description = "HTTPS Lambda Function URL for Telegram setWebhook (when enabled)."
  value       = var.enable_lambda_webhook ? aws_lambda_function_url.telegram_bot[0].function_url : "disabled"
}
