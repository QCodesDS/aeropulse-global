# ---------------------------------------------------------------------------
# AWS Glue Data Catalog (Always Free up to 1M objects / 1M requests per month)
# ---------------------------------------------------------------------------

resource "aws_glue_catalog_database" "aeropulse" {
  name        = "aeropulse"
  description = "Apache Iceberg v2 Lakehouse catalog for AeroPulse Global urban telemetry."
}

# ---------------------------------------------------------------------------
# AWS Athena Workgroup with Strict Per-Query Scan Cutoff (FinOps Cost Guardrail)
# ---------------------------------------------------------------------------

resource "aws_athena_workgroup" "aeropulse" {
  name        = "${var.project_name}-${var.environment}"
  description = "Cost-guarded Athena workgroup for querying AeroPulse Apache Iceberg tables."
  state       = "ENABLED"

  configuration {
    enforce_workgroup_configuration    = true
    publish_cloudwatch_metrics_enabled = true
    bytes_scanned_cutoff_per_query     = var.athena_scan_limit_bytes

    engine_version {
      selected_engine_version = "Athena engine version 3"
    }

    result_configuration {
      output_location = "s3://${aws_s3_bucket.lakehouse.bucket}/athena-results/"

      encryption_configuration {
        encryption_option = "SSE_S3"
      }
    }
  }
}
